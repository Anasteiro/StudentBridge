// Phase 2 evaluation page (web/eval.html, served ONLY by tools/eval/serve.py - never by the production app).
//
// It runs the production code on purpose: the same tracking modules the feeder uses (handtrack.js, rtmw*.js,
// wilor.js, avatar.js solveRig) and the same SignAvatar playback. What it adds is recording: every stage's raw
// output is kept, so tools/eval/*.py can tell WHICH stage introduced an error.
//
// Three jobs, chosen by the job file the evaluation server hands out:
//   track    real videos   -> raw detections per frame + the rig frames the feeder would store   (stage A, no truth)
//   rig      library clips -> the avatar's actual joints at every screen frame vs the clip targets (stage B, exact)
//   loop     library clips -> avatar rendered to pictures -> tracked again by the same pipeline    (stage A with a
//            known truth: the rendered avatar's own joints. Synthetic, so it measures the geometry and conversion
//            steps, not how MediaPipe copes with real skin, blur or clothing.)
//
// Nothing here writes to the sign library. Results go to eval_runs/<run>/ through /api/eval/result.
import { FilesetResolver, PoseLandmarker, FaceLandmarker } from "@mediapipe/tasks-vision";
import * as THREE from "three";
import { createHandTracker } from "./handtrack.js";
import { SignAvatar, solveRig, assignHands } from "./avatar.js";
import { Rtmw } from "./rtmw.js";
import { personBox, combine, handHints, assignByLabel } from "./rtmw_core.js";
import { Wilor } from "./wilor.js";

const MODELS = "https://storage.googleapis.com/mediapipe-models";
const $ = (id) => document.getElementById(id);
const status = (m) => { $("status").textContent = m; window.__evalStatus = m; };
const r4 = (v) => Math.round(v * 1e4) / 1e4;
const api = async (url, opts) => {
  const r = await fetch(url, opts);
  if (!r.ok) throw new Error(`${url}: ${r.status} ${await r.text()}`);
  return r.json();
};

// ------------------------------------------------------------------------------------------------------------
// Stage A: tracking. The body of track() below is the feeder's track() (avatar-src/feeder.js) with recording
// added; tools/eval/tests/test_eval_parity.py fails if the feeder's version changes without this one.
// ------------------------------------------------------------------------------------------------------------
let pose, hands, face, rtmw = null, wilor = null, rtmw3d = null;
let mem = { Left: null, Right: null }, stats = null, lastTs = 0;
const work = document.createElement("canvas");
const wctx = work.getContext("2d", { willReadFrequently: true });

async function initModels(cfg) {
  if (pose) return;
  status("Loading tracking models…");
  const files = await FilesetResolver.forVisionTasks("/web/vendor/mediapipe-wasm");
  const mk = async (Cls, path, extra) => {
    const opts = (delegate) => ({ baseOptions: { modelAssetPath: path, delegate }, runningMode: "VIDEO", ...extra });
    try { return await Cls.createFromOptions(files, opts("GPU")); } catch { return await Cls.createFromOptions(files, opts("CPU")); }
  };
  [pose, hands] = await Promise.all([
    mk(PoseLandmarker, `${MODELS}/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task`, { numPoses: 1 }),
    createHandTracker(files, { numHands: 2, batch: true, onStatus: status, mode: cfg.hand_mode || undefined }),
  ]);
  if (cfg.face !== false) {
    try { face = await mk(FaceLandmarker, `${MODELS}/face_landmarker/face_landmarker/float16/latest/face_landmarker.task`, { numFaces: 1 }); }
    catch (e) { face = null; console.warn("face model unavailable", e); }
  }
  if (cfg.rtmw) {
    try { rtmw = await Rtmw.load("/models/rtmw_x.onnx", { onStatus: status }); } catch (e) { rtmw = null; console.warn("RTMW unavailable", e); }
  }
  if (cfg.rtmw3d) {
    // research idea 1: a second whole-body model that also predicts depth; only its depth is recorded (raw.z3d)
    try { rtmw3d = await Rtmw.load("/models/rtmw3d_x.onnx", { onStatus: status, label: "RTMW3D-x" }); }
    catch (e) { rtmw3d = null; console.warn("RTMW3D unavailable", e); }
    if (!rtmw3d) throw new Error("RTMW3D-x was asked for but did not load (server/models/rtmw3d_x.onnx)");
  }
  if (cfg.wilor) {
    try { wilor = await Wilor.connect({ onStatus: status }); } catch (e) { wilor = null; console.warn("WiLoR unavailable", e); }
  }
}

const trackerName = () => `${wilor ? "wilor+" : ""}${rtmw ? "rtmw-x" : "mediapipe"}`;
const lm4 = (arr, vis) => (arr ? arr.map((p) => (vis ? [r4(p.x), r4(p.y), r4(p.z || 0), r4(p.visibility ?? 1)] : [r4(p.x), r4(p.y), r4(p.z || 0)])) : null);

async function track(source, w, h, ts, mirror) {
  const T = { start: performance.now() };
  work.width = w;
  work.height = h;
  wctx.save();
  if (!mirror) {
    wctx.translate(w, 0);
    wctx.scale(-1, 1);
  }
  wctx.drawImage(source, 0, 0, w, h);
  wctx.restore();
  ts = Math.max(lastTs + 1, Math.round(ts));
  lastTs = ts;
  const p = pose.detectForVideo(work, ts);
  T.pose = performance.now();
  const fc = face ? face.detectForVideo(work, ts) : { faceLandmarks: [] };
  T.face = performance.now();
  let poseLm = p.landmarks[0] || null;
  const res = rtmw ? await rtmw.detect(work, personBox(poseLm, w, h)) : null;
  T.rtmw = performance.now();
  const r3 = rtmw3d ? await rtmw3d.detect(work, personBox(poseLm, w, h)) : null;
  T.rtmw3d = performance.now();
  let found = [], source_ = "mediapipe";
  if (wilor && wilor.fails < 5) {
    try {
      found = await wilor.detect(work, res ? handHints(res, w, h) : []);
      wilor.fails = 0;
      if (found.length) { stats.wilor++; source_ = "wilor"; }
    } catch (e) { wilor.fails++; }
  }
  let mpParts = null;
  if (!found.length) {
    const out = await hands.detect(work, ts);
    found = out.landmarks || [];
    mpParts = out.parts || null;
  }
  T.hands = performance.now();
  const before = assignByLabel(found, assignHands(poseLm, found));
  let { leftHand, rightHand } = before;
  const poseRaw = poseLm;
  if (res) {
    ({ leftHand, rightHand, poseLm } = combine({ res, w, h, poseLm, mpHands: found, leftHand, rightHand, mem, stats }));
  } else {
    for (const [side, hand] of [["Right", rightHand], ["Left", leftHand]]) if (hand) mem[side] = { lm: hand, age: 0 };
  }
  const frame = solveRig(
    { pose: poseLm, poseWorld: p.worldLandmarks[0] || null, leftHand, rightHand, face: fc.faceLandmarks[0] || null, mirrored: !mirror },
    { width: w, height: h }
  );
  T.end = performance.now();
  // raw record: everything a later question might need, in the mirrored picture's coordinates
  const idx = (hand) => found.indexOf(hand);
  const raw = {
    pose: lm4(poseRaw, true), poseFused: res ? lm4(poseLm, true) : undefined, poseWorld: lm4(p.worldLandmarks[0], false),
    hands: found.map((hd) => ({ lm: lm4(hd), wilor: !!hd.wilor, right: hd.right })),
    handSource: source_,
    mp: mpParts ? mpParts.map((pt) => ({ mp: lm4(pt.mp), rtm: pt.rtm ? { lm: lm4(pt.rtm.lm), score: r4(pt.rtm.score) } : null })) : null,
    rightIdx: idx(before.rightHand), leftIdx: idx(before.leftHand),
    right: rightHand ? lm4(rightHand) : null, left: leftHand ? lm4(leftHand) : null,
    rtmw: res ? { body: res.pts.slice(0, 17).map(([x, y], i) => [r4(x / w), r4(y / h), r4(res.scores[i])]),
                  lh: res.pts.slice(91, 112).map(([x, y], i) => [r4(x / w), r4(y / h), r4(res.scores[91 + i])]),
                  rh: res.pts.slice(112, 133).map(([x, y], i) => [r4(x / w), r4(y / h), r4(res.scores[112 + i])]) } : undefined,
    z3d: r3 && r3.z ? r3.pts.slice(0, 17).map(([x, y], i) => [r4(x / w), r4(y / h), r4(r3.z[i]), r4(r3.scores[i])]) : undefined,
    face: fc.faceLandmarks[0] ? 1 : 0,
    ms: { rtmw3d: r3 ? r4(T.rtmw3d - T.rtmw) : undefined, pose: r4(T.pose - T.start), face: r4(T.face - T.pose), rtmw: r4(T.rtmw - T.face), hands: r4(T.hands - T.rtmw3d), total: r4(T.end - T.start) },
  };
  return { frame, hasHands: !!(leftHand || rightHand), raw };
}

async function trackVideo(v, cfg) {
  const blob = await (await fetch(`/api/eval/video?id=${encodeURIComponent(v.id)}`)).blob();
  const el = document.createElement("video");
  el.muted = true;
  el.src = URL.createObjectURL(blob);
  try {
    await new Promise((res, rej) => { el.onloadeddata = res; el.onerror = () => rej(new Error("video does not open")); });
    const frames = [], flags = [], raws = [];
    mem = { Left: null, Right: null };
    stats = { rtmw: 0, swaps: 0, filled: 0, wilor: 0 };
    const fps = cfg.fps || 25;
    const maxSec = Math.min(el.duration || 0, cfg.max_sec || 12);
    const t0 = performance.now();
    for (let t = 0; t < maxSec; t += 1 / fps) {
      el.currentTime = t;
      await new Promise((res) => (el.onseeked = res));
      const { frame, hasHands, raw } = await track(el, el.videoWidth, el.videoHeight, lastTs + 1000 / fps, !!cfg.mirror);
      raw.t = r4(el.currentTime);
      if (raws.length % 10 === 0) status(`${v.id}: frame ${raws.length} of ~${Math.ceil(maxSec * fps)}, ${Math.round((performance.now() - t0) / (raws.length + 1))} ms/frame`);
      frames.push(frame);
      flags.push(hasHands);
      raws.push(raw);
    }
    return { frames, flags, raws, stats, tracker: trackerName(), width: el.videoWidth, height: el.videoHeight,
             duration: el.duration, wall_ms: Math.round(performance.now() - t0) };
  } finally {
    URL.revokeObjectURL(el.src);
  }
}

// ------------------------------------------------------------------------------------------------------------
// Stage B: the avatar. Time is simulated (a fixed 60 Hz step) so every run is identical and runs as fast as the
// machine allows; the avatar code itself is unchanged.
// ------------------------------------------------------------------------------------------------------------
let simNow = 0;
const realNow = performance.now.bind(performance);
function useSimClock(on) {
  performance.now = on ? () => simNow : realNow;
}

const SIDES = ["Right", "Left"];
const CHAIN = [
  ["ThumbMetacarpal", 1, 2], ["ThumbProximal", 2, 3], ["ThumbDistal", 3, 4],
  ["IndexProximal", 5, 6], ["IndexIntermediate", 6, 7], ["IndexDistal", 7, 8],
  ["MiddleProximal", 9, 10], ["MiddleIntermediate", 10, 11], ["MiddleDistal", 11, 12],
  ["RingProximal", 13, 14], ["RingIntermediate", 14, 15], ["RingDistal", 15, 16],
  ["LittleProximal", 17, 18], ["LittleIntermediate", 18, 19], ["LittleDistal", 19, 20],
];
let avatar = null, restInfo = null, realRender = null;
const v3 = (v) => [r4(v.x), r4(v.y), r4(v.z)];

async function initAvatar(url, size) {
  if (avatar) return;
  useSimClock(true);
  simNow = 1000;
  const box = $("avatar");
  box.style.width = `${size[0]}px`;
  box.style.height = `${size[1]}px`;
  avatar = new SignAvatar(box, { background: null });
  avatar.renderer.setAnimationLoop(null);          // we step it ourselves
  avatar.renderer.setPixelRatio(1);
  avatar.renderer.setSize(size[0], size[1], false);
  avatar.camera.aspect = size[0] / size[1];
  avatar.camera.updateProjectionMatrix();
  await avatar.load(url);
  // rest directions of every finger bone, so a bone's current direction = its turn applied to its rest direction
  const hum = avatar.vrm.humanoid;
  avatar.vrm.scene.updateMatrixWorld(true);
  restInfo = {};
  for (const side of SIDES) {
    const s0 = side.toLowerCase();
    for (const [b] of CHAIN) {
      const node = hum.getNormalizedBoneNode(`${s0}${b}`);
      const r = avatar.handRest && avatar.handRest[side] && avatar.handRest[side].bones.find((x) => x.name === `${s0}${b}`);
      // q0 must be the pose d0 was measured in (bind pose): the avatar no longer stays in it after load()
      if (node && r) restInfo[`${s0}${b}`] = { node, q0: r.worldRest.clone(), d0: r.dir.clone() };
    }
  }
}

const P = (name) => {
  const n = avatar.vrm.humanoid.getNormalizedBoneNode(name);
  return n ? n.getWorldPosition(new THREE.Vector3()) : null;
};

function snapshot() {
  avatar.vrm.scene.updateMatrixWorld(true);
  const out = {};
  for (const side of SIDES) {
    const s0 = side.toLowerCase();
    const S = P(`${s0}UpperArm`), E = P(`${s0}LowerArm`), W = P(`${s0}Hand`);
    const pts = { 0: W, 1: P(`${s0}ThumbMetacarpal`), 5: P(`${s0}IndexProximal`), 9: P(`${s0}MiddleProximal`), 13: P(`${s0}RingProximal`), 17: P(`${s0}LittleProximal`) };
    const dirs = {};
    for (const [b] of CHAIN) {
      const ri = restInfo[`${s0}${b}`];
      if (!ri) continue;
      const q = ri.node.getWorldQuaternion(new THREE.Quaternion()).multiply(ri.q0.clone().invert());
      dirs[b] = v3(ri.d0.clone().applyQuaternion(q).normalize());
    }
    // world rotations of the arm bones: a forearm can twist a full turn while the palm still points right
    const q = {};
    for (const b of ["UpperArm", "LowerArm", "Hand"]) {
      const n = avatar.vrm.humanoid.getNormalizedBoneNode(`${s0}${b}`);
      if (n) { const w = n.getWorldQuaternion(new THREE.Quaternion()); q[b] = [r4(w.x), r4(w.y), r4(w.z), r4(w.w)]; }
    }
    out[side] = { S: v3(S), E: v3(E), W: v3(W), q, palm: Object.fromEntries(Object.entries(pts).filter(([, v]) => v).map(([k, v]) => [k, v3(v)])), dirs,
      reach: avatar.reach && avatar.reach[side] ? r4(avatar.reach[side]) : null };
  }
  return out;
}

function avatarGeometry() {
  const g = {};
  for (const side of SIDES) {
    const r = avatar.armRest && avatar.armRest[side];
    if (r) g[side] = { L1: r4(r.L1), L2: r4(r.L2), sw: r4(r.sw) };
  }
  return g;
}

/** Play one clip with a simulated clock; record the avatar after every 60 Hz step. */
// stutter: a real browser does not tick evenly. With it on, about one tick in 15 is a stall (90 ms) followed by
// a near-double tick (3 ms) - deterministic, so runs are comparable.
async function rigClip(clip, { instant = false, hz = 60, tail = 0.4, onStep = null, stutter = false } = {}) {
  avatar.easeBase = instant ? 1e-300 : undefined;   // instant: every bone reaches its target in one step
  const look = avatar.lookAhead;
  if (instant) avatar.lookAhead = 0;                 // the reference shows the clip exactly on time
  avatar.stop && avatar.stop();
  avatar.rest();
  // Every clip starts from the same state: at rest, no previous sign to transition from, and no arm-length
  // estimate carried over (in the app that estimate is a running average across the whole session).
  avatar.lastEnd = null;
  avatar.reach = {};
  avatar.blend = null;
  for (let i = 0; i < hz; i++) { simNow += 1000 / hz; avatar.tick(); }
  const steps = [];
  let done = false;
  avatar.play(clip).then(() => { done = true; });
  const fps = clip.fps || 25;
  let guard = 0;
  let after = 0;
  const maxSteps = Math.ceil(((clip.frames.length / fps) + 1.5 + tail) * hz);   // lead-in + clip + tail, never more
  let k = 0;
  while (guard++ < maxSteps) {
    k++;
    simNow += stutter ? (k % 15 === 7 ? 90 : k % 15 === 8 ? 3 : 1000 / hz) : 1000 / hz;
    avatar.tick();
    await Promise.resolve();                       // let play()'s promise settle
    const c = avatar.clip;
    const t = c ? c.t : null;
    if (onStep) await onStep(t, done);
    steps.push({ t: t === null ? null : r4(t), ...snapshot() });
    if (done) { after += 1 / hz; if (after >= tail) break; }
  }
  avatar.lookAhead = look;
  return { steps, fps, geometry: avatarGeometry() };
}

// ------------------------------------------------------------------------------------------------------------
// Loop: render the avatar to pictures and track them again. Truth = the avatar's own joints in each picture.
// ------------------------------------------------------------------------------------------------------------
async function loopClip(clip, cfg) {
  const fps = cfg.fps || 25, hz = 50;              // 50 Hz steps: every 2nd step is a 25 fps video frame
  mem = { Left: null, Right: null };
  stats = { rtmw: 0, swaps: 0, filled: 0, wilor: 0 };
  const frames = [], truth = [], raws = [], flags = [];
  let n = 0;
  const canvas = avatar.renderer.domElement;
  await rigClip(clip, {
    instant: false, hz, tail: 0.3,
    onStep: async (t) => {
      if (n++ % (hz / fps) !== 0 || t === null || t < 0) return;
      avatar.renderer.render(avatar.scene, avatar.camera);
      truth.push({ t: r4(t), ...snapshot() });
      // MediaPipe stamps its own calls with performance.now() and needs it to move forward between calls: the
      // simulated avatar clock stands still during one step, so tracking runs on the real clock.
      useSimClock(false);
      let tracked;
      try { tracked = await track(canvas, canvas.width, canvas.height, lastTs + 1000 / fps, false); } finally { useSimClock(true); }
      const { frame, hasHands, raw } = tracked;
      if (cfg.debug_pictures && raws.length % 10 === 0) raw.picture = work.toDataURL("image/jpeg", 0.8);
      frames.push(frame); flags.push(hasHands); raws.push(raw);
    },
  });
  return { frames, truth, raws, flags, stats, tracker: trackerName(), geometry: avatarGeometry(),
           size: [canvas.width, canvas.height], camera: { pos: v3(avatar.camera.position), fov: avatar.camera.fov } };
}

/** Loop without in-page tracking: render the pictures and the truth; tools/eval/loop.py tracks them in Python. */
async function renderClip(clip, cfg) {
  const fps = cfg.fps || 25, hz = 50;
  const shots = [], truth = [];
  let n = 0;
  const canvas = avatar.renderer.domElement;
  const draw = realRender || (realRender = avatar.renderer.render.bind(avatar.renderer));
  avatar.renderer.render = () => {};             // tick() draws nothing; we draw only the pictures we keep
  await rigClip(clip, {
    instant: false, hz, tail: 0.3,
    onStep: async (t) => {
      if (n++ % (hz / fps) !== 0 || t === null || t < 0) return;
      draw(avatar.scene, avatar.camera);
      truth.push({ t: r4(t), ...snapshot() });
      shots.push(canvas.toDataURL("image/jpeg", 0.95));
    },
  });
  return { shots, truth, geometry: avatarGeometry(), size: [canvas.width, canvas.height],
           camera: { pos: v3(avatar.camera.position), fov: avatar.camera.fov, aspect: avatar.camera.aspect } };
}

// ------------------------------------------------------------------------------------------------------------
async function main() {
  const job = await api("/api/eval/job");
  const cfg = job.config || {};
  window.__evalJob = job;
  let n = 0;
  for (const item of job.items) {
    n++;
    if (item.done) continue;
    status(`${job.kind} ${n}/${job.items.length}: ${item.id}`);
    let result;
    try {
      if (job.kind === "track") {
        await initModels(cfg);
        result = await trackVideo(item, cfg);
      } else if (job.kind === "rig") {
        await initAvatar(cfg.avatar, cfg.size || [480, 640]);
        avatar.renderer.render = () => {};          // positions only: drawing pictures is not needed here
        const clip = await api(`/api/eval/clip?id=${encodeURIComponent(item.id)}`);
        if (cfg.look_ahead != null) avatar.lookAhead = cfg.look_ahead;
        if (cfg.clip_ease != null) avatar.clipEase = cfg.clip_ease;
        if (cfg.hand_ease != null) avatar.handEase = cfg.hand_ease;
        result = { prod: await rigClip(clip, { stutter: !!cfg.stutter }), instant: await rigClip(clip, { instant: true }) };
      } else if (job.kind === "render") {
        await initAvatar(cfg.avatar, cfg.size || [320, 240]);
        avatar.scene.background = new THREE.Color(cfg.background || "#c8642d");
        const clip = await api(`/api/eval/clip?id=${encodeURIComponent(item.id)}`);
        result = await renderClip(clip, cfg);
      } else if (job.kind === "loop") {
        await initAvatar(cfg.avatar, cfg.size || [320, 240]);
        // a plain studio backdrop like the dictionary videos, instead of a transparent (black) one
        avatar.scene.background = new THREE.Color(cfg.background || "#c8642d");
        await initModels(cfg);
        const clip = await api(`/api/eval/clip?id=${encodeURIComponent(item.id)}`);
        result = await loopClip(clip, cfg);
      }
      result.ok = true;
    } catch (e) {
      result = { ok: false, error: String(e && e.stack || e) };
    }
    await api(`/api/eval/result?id=${encodeURIComponent(item.id)}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(result) });
  }
  status(`Done: ${job.items.length} items. You can close this window.`);
  window.__evalDone = true;
}

main().catch((e) => { status(`Error: ${e.message}`); window.__evalDone = true; window.__evalError = String(e); });
