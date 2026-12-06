// SignBridge avatar engine.
// - Renders any VRM character (three.js + @pixiv/three-vrm, MIT).
// - Plays "rig clips": recorded signs stored as bone rotations, so ONE recording
//   works on EVERY character (kid mascot, adult, robot...).
// - solveRig(): turns MediaPipe tracking into a rig frame (Kalidokit, MIT).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { VRMLoaderPlugin, VRMUtils, VRMSpringBoneCollider, VRMSpringBoneColliderShapeCapsule, VRMSpringBoneColliderShapeSphere } from "@pixiv/three-vrm";
import * as Kalidokit from "kalidokit";
import { qVelocity, qExtrapolate, smoothstep, smootherstep, transitionNeed, transitionDuration, transitionWristArc,
  shapeChange, mixQuat, HEAD_MOVES, headAngle, idleMotion, limitJoint, limitFinger, exitSection, profileAt, clampWristDir,
  closestOnSegments, separate } from "./motion.js";
import { frameChannels, grammarChannels, composeFace, easeChannels, faceRig, faceOutput } from "./face.js";

// Co-articulation can be switched off from the console - localStorage.sb_coart = "off" - so the
// old behaviour can be compared side by side. Measuring is the only way to know we improved it.
const coarticulation = () => { try { return localStorage.getItem("sb_coart") !== "off"; } catch { return true; } };

// Kalidokit bone names -> VRM 1.0 humanoid bone names.
const THUMB = { ThumbProximal: "ThumbMetacarpal", ThumbIntermediate: "ThumbProximal", ThumbDistal: "ThumbDistal" };
const FINGERS = ["Ring", "Index", "Middle", "Little"].flatMap((f) =>
  ["Proximal", "Intermediate", "Distal"].map((j) => f + j)
).concat(Object.keys(THUMB));
const toVrm = (name) => {
  for (const [k, v] of Object.entries(THUMB)) if (name.endsWith(k)) name = name.replace(k, v);
  return name[0].toLowerCase() + name.slice(1);
};

// Recorded clips are 25 pictures per second; the screen draws 60. Glide between two recorded frames (arm targets and
// 3D hand points) instead of stepping, so fast finger movements stay sharp without stutter.
const mix = (a, b, w) => a.map((v, i) => v + (b[i] - v) * w);
// Playback of a recorded clip (Phase 3, Workstream E). CLIP_EASE: fraction of the gap to the target left after
// one second; LOOK_AHEAD: seconds a clip is sampled ahead of the clock. Was 0.00005 (time constant 0.1 s) with no
// look-ahead: the avatar trailed every recorded sign by 67 ms and kept 75 % of its amplitude, on clips the server
// had already smoothed. Tuned on 30 library signs, confirmed on 38 separate lifted CERTH clips:
// wrist error 0.222 -> 0.061 shoulder widths, lag 67 -> 0 ms, palm 18.6 -> 8.3 deg, still smoother than the clip.
const CLIP_EASE = 5e-9, LOOK_AHEAD = 0.035;     // time constant ~0.05 s
// Fingers follow a clip faster than the arms (time constant ~0.03 s): with the hand points smoothed first
// (clipprep.smooth_hands) this cut hand-shape error 20.6 -> 19.0 deg on STS signs without more finger jitter.
const HAND_EASE = 1e-16;

const blendFrames = (A, B, w) => {
  if (!B || !(w > 0) || A === B) return A;
  const out = { ...A };
  if (A.a && B.a) {
    out.a = {};
    for (const [side, a] of Object.entries(A.a)) {
      const b = B.a[side];
      out.a[side] = b && a.t && b.t ? { ...a, t: mix(a.t, b.t, w), ...(a.e && b.e ? { e: mix(a.e, b.e, w) } : {}) } : a;
    }
  }
  if (A.q && B.q) {
    out.q = {};
    for (const [bone, a] of Object.entries(A.q)) {
      const b = B.q[bone];
      out.q[bone] = b ? mixQuat(a, b, w) : a;
    }
  }
  if (A.h && B.h) {
    out.h = {};
    for (const [side, h] of Object.entries(A.h)) {
      const g = B.h[side];
      out.h[side] = h && g && h.length === 63 && g.length === 63 ? mix(h, g, w) : h;
    }
  }
  return out;
};

// Orthonormal frame from a finger direction and a palm-facing direction.
const dirBasis = (f, p) => {
  const F = new THREE.Vector3(...f).normalize();
  const Pn = new THREE.Vector3(...p); Pn.addScaledVector(F, -Pn.dot(F)).normalize();
  return new THREE.Matrix4().makeBasis(F, Pn, new THREE.Vector3().crossVectors(F, Pn));
};

// Half a turn about Y, for putting a VRM 0 rig (which faces away) into VRM 1 terms.
const YFLIP = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI);

// Resting pose: arms relaxed at the sides with soft elbows and relaxed thumbs (values in VRM 1.0 space).
const REST = {
  leftUpperArm: [0.06, 0, -1.34], rightUpperArm: [0.06, 0, 1.34],
  // Forearms angled gently forward/inward so the stance is relaxed while keeping hands clear of the waist.
  leftLowerArm: [0.10, 0.22, -0.08], rightLowerArm: [0.10, -0.22, 0.08],
  leftThumbMetacarpal: [0.08, 0.14, -0.10], rightThumbMetacarpal: [0.08, -0.14, 0.10],
  leftThumbProximal: [0, 0.12, -0.08], rightThumbProximal: [0, -0.12, 0.08],
};
// Relaxed hands: fingers loosely curled (sign differs per side, same as tracked hands).
for (const [side, sg] of [["right", 1], ["left", -1]]) {
  for (const f of ["Index", "Middle", "Ring", "Little"]) {
    REST[`${side}${f}Proximal`] = [0, 0, 0.22 * sg];
    REST[`${side}${f}Intermediate`] = [0, 0, 0.3 * sg];
    REST[`${side}${f}Distal`] = [0, 0, 0.15 * sg];
  }
}
const TORSO = ["spine", "chest", "upperChest", "neck", "head"];
// VRM expression presets the face can use when the character has no morph targets of its own (face.js toPresets)
const FACE_PRESETS = ["blink", "blinkLeft", "blinkRight", "aa", "ih", "ee", "oh", "ou", "surprised", "happy", "angry", "sad"];

const r3 = (v) => Math.round(v * 1000) / 1000;
const clamp = (v, m) => Math.max(-m, Math.min(m, v));

/**
 * 21 hand landmarks -> 3D points in the avatar's world directions (x = avatar's left, y = up, z = toward the viewer),
 * relative to the wrist and scaled so wrist->middle knuckle = 1. The image is mirrored for tracking, so x is
 * flipped back: this keeps a real right hand a geometric right hand (no mirror image of the palm).
 */
/**
 * Arm targets for the avatar's two-bone IK: where the wrist (and elbow, if seen) is relative to the SAME-side
 * shoulder, measured in shoulder widths, in avatar world directions. x/y come from the image (reliable);
 * depth comes from MediaPipe's 3D guess but is damped, because that is the least reliable part.
 * rig Right <- MediaPipe 11/13/15 (the person's real right arm in the mirrored image), rig Left <- 12/14/16.
 */
export function armTargets(results, { width = 1, height = 1 } = {}) {
  const P = results.pose, Wd = results.poseWorld;
  if (!P || !Wd) return null;
  const mir = results.mirrored !== false;
  const vis = (i) => (P[i] && P[i].visibility !== undefined ? P[i].visibility : 1);
  if (vis(11) < 0.5 || vis(12) < 0.5) return null;
  const img = (p) => [(mir ? 1 - p.x : p.x) * width, -p.y * height];
  const swImg = Math.hypot(img(P[11])[0] - img(P[12])[0], img(P[11])[1] - img(P[12])[1]);
  const swW = Math.hypot(Wd[11].x - Wd[12].x, Wd[11].y - Wd[12].y) || 1e-6;
  if (swImg < 1e-3) return null;
  const DEPTH = 0.6;
  const rel = (sh, shW, q, qW) => {
    const a = img(sh), b = img(q);
    const z = clamp((-(qW.z - shW.z) / swW) * DEPTH, 1.6) ; // toward the camera = +z
    return [r3((b[0] - a[0]) / swImg), r3((b[1] - a[1]) / swImg), r3(Math.max(-0.4, z))];
  };
  const out = {};
  const sides = { Right: [11, 13, 15, results.rightHand], Left: [12, 14, 16, results.leftHand] };
  for (const [side, [sh, el, wr, hand]] of Object.entries(sides)) {
    // the hand model's wrist is more precise than the body model's; use it when this hand is tracked
    let wImg = null;
    if (hand && hand[0]) wImg = { x: hand[0].x, y: hand[0].y };
    else if (vis(wr) > 0.5) wImg = P[wr];
    if (!wImg) continue;
    const t = rel(P[sh], Wd[sh], wImg, Wd[wr]);
    const e = vis(el) > 0.5 ? rel(P[sh], Wd[sh], P[el], Wd[el]) : null;
    out[side] = e ? { t, e } : { t };
    // this person's arm length in shoulder widths (when the whole arm is seen), so a long or short arm maps right
    if (vis(el) > 0.5 && vis(wr) > 0.5) {
      const d3 = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
      const l = (d3(Wd[sh], Wd[el]) + d3(Wd[el], Wd[wr])) / swW;
      if (l > 0.8 && l < 3.5) out[side].l = r3(l);
    }
  }
  return Object.keys(out).length ? out : null;
}

export function handPoints(lm, { width = 1, height = 1 } = {}, mirrored = true) {
  const P = lm.map((p) => [(mirrored ? 1 - p.x : p.x) * width, -p.y * height, -(p.z || 0) * width]);
  const w = P[0];
  const s = Math.hypot(P[9][0] - w[0], P[9][1] - w[1], P[9][2] - w[2]) || 1;
  return P.flatMap((p) => [r3((p[0] - w[0]) / s), r3((p[1] - w[1]) / s), r3((p[2] - w[2]) / s)]);
}
const pack = (rot) => [r3(rot.x), r3(rot.y), r3(rot.z)];

/**
 * Convert one frame of MediaPipe Holistic-style results to a rig frame.
 * results: { pose, poseWorld, leftHand, rightHand, face } (landmark arrays or null)
 * The frame stores Kalidokit's rotations; SignAvatar converts them per character.
 */
export function solveRig(results, imageSize) {
  const frame = { b: {}, e: {} };
  const opts = { runtime: "mediapipe", imageSize };
  let pose = null;
  if (results.pose && results.poseWorld) {
    pose = Kalidokit.Pose.solve(results.poseWorld, results.pose, { ...opts, enableLegs: false });
    if (pose) {
      const vis = (i) => (results.pose[i] && results.pose[i].visibility !== undefined ? results.pose[i].visibility : 1);
      // Torso only when the hips are really in the picture; a half-visible body made the character spin round.
      if (vis(23) > 0.5 && vis(24) > 0.5) {
        frame.b.Hips = pack({ x: clamp(pose.Hips.rotation.x * 0.3, 0.15), y: clamp(pose.Hips.rotation.y * 0.5, 0.35), z: clamp(pose.Hips.rotation.z * 0.3, 0.15) });
        frame.b.Spine = pack({ x: clamp(pose.Spine.x * 0.45, 0.3), y: clamp(pose.Spine.y * 0.45, 0.3), z: clamp(pose.Spine.z * 0.45, 0.3) });
        frame.b.Chest = pack({ x: clamp(pose.Spine.x * 0.25, 0.2), y: clamp(pose.Spine.y * 0.25, 0.2), z: clamp(pose.Spine.z * 0.25, 0.2) });
      }
      // Each arm only when its shoulder and elbow are visible (rig Right <- MediaPipe 11/13, rig Left <- 12/14).
      if (vis(11) > 0.5 && vis(13) > 0.4) for (const n of ["RightUpperArm", "RightLowerArm"]) frame.b[n] = pack(pose[n]);
      if (vis(12) > 0.5 && vis(14) > 0.4) for (const n of ["LeftUpperArm", "LeftLowerArm"]) frame.b[n] = pack(pose[n]);
    }
  }
  const arms = armTargets(results, imageSize);
  if (arms) frame.a = arms;
  for (const side of ["Left", "Right"]) {
    const lm = side === "Left" ? results.leftHand : results.rightHand;
    if (!lm) continue;
    const hand = Kalidokit.Hand.solve(lm, side);
    if (!hand) continue;
    const wrist = hand[`${side}Wrist`];
    frame.b[`${side}Hand`] = pack({ x: wrist.x, y: wrist.y, z: pose ? pose[`${side}Hand`].z : 0 });
    for (const f of FINGERS) frame.b[side + f] = pack(hand[side + f]);
    // 3D hand shape for the direct retargeting in SignAvatar (palm direction + every finger joint).
    (frame.h = frame.h || {})[side] = handPoints(lm, imageSize, results.mirrored !== false);
  }
  if (results.face) {
    const face = Kalidokit.Face.solve(results.face, opts);
    if (face) {
      frame.b.Neck = pack({ x: face.head.x * 0.7, y: face.head.y * 0.7, z: face.head.z * 0.7 });
      const s = face.mouth.shape;
      Object.assign(frame.e, {
        blink: r3(Math.min(1, Math.max(0, 1 - (face.eye.l + face.eye.r) / 2))),
        aa: r3(s.A), ih: r3(s.I), ee: r3(s.E), oh: r3(s.O), ou: r3(s.U),
        surprised: r3(Math.max(0, (face.brow - 0.5) * 1.4)), // raised eyebrows (questions in GSL)
      });
    }
  }
  return frame;
}

/**
 * Splits detected hands into the rig's left/right using the pose wrists.
 * Input frames are mirrored before detection (see recorder), which makes the
 * avatar use the SAME hand as the signer instead of acting like a mirror.
 */
/**
 * Finger rotations for a static handshape given 21 hand landmarks
 * (image-style coordinates: x right, y DOWN). Used for fingerspelling letters.
 */
export function handShape(landmarks, side = "Right") {
  const lm = landmarks.map(([x, y, z]) => ({ x, y, z }));
  const hand = Kalidokit.Hand.solve(lm, side);
  const b = {};
  for (const f of FINGERS) b[side + f] = pack(hand[side + f]);
  return b;
}

export function assignHands(pose, hands) {
  const out = { leftHand: null, rightHand: null };
  if (!hands.length) return out;
  if (!pose) {
    // No body in the picture (too close / sitting low): use image side. Frames are mirrored, so the person's
    // right hand is the one further right. One hand alone is taken as the right (dominant) hand.
    const mx = (h) => h.reduce((a, p) => a + p.x, 0) / h.length;
    const sorted = [...hands].sort((a, b) => mx(b) - mx(a));
    out.rightHand = sorted[0];
    if (sorted[1]) out.leftHand = sorted[1];
    return out;
  }
  const d = (h, i) => Math.hypot(h[0].x - pose[i].x, h[0].y - pose[i].y);
  for (const h of hands) {
    const nearLeftWrist = d(h, 15) < d(h, 16); // pose 15 = left wrist, 16 = right wrist
    // Same convention as Kalidokit's reference demo: rig "Right" <- hand at pose's left wrist.
    if (nearLeftWrist && !out.rightHand) out.rightHand = h;
    else if (!out.leftHand) out.leftHand = h;
  }
  return out;
}

// Direct hand retargeting: VRM bone -> [landmark at the bone, landmark at its child].
const CHAINS = [
  ["ThumbMetacarpal", 1, 2], ["ThumbProximal", 2, 3], ["ThumbDistal", 3, 4],
  ["IndexProximal", 5, 6], ["IndexIntermediate", 6, 7], ["IndexDistal", 7, 8],
  ["MiddleProximal", 9, 10], ["MiddleIntermediate", 10, 11], ["MiddleDistal", 11, 12],
  ["RingProximal", 13, 14], ["RingIntermediate", 14, 15], ["RingDistal", 15, 16],
  ["LittleProximal", 17, 18], ["LittleIntermediate", 18, 19], ["LittleDistal", 19, 20],
];
const V = (a) => new THREE.Vector3(a[0], a[1], a[2]);
const pt = (h, i) => new THREE.Vector3(h[i * 3], h[i * 3 + 1], h[i * 3 + 2]);

// Orthonormal hand frame: f = toward the middle knuckle, n = palm normal, s = f x n. Same recipe for the
// tracked hand and the character's hand, so left/right handedness cancels out.
function handBasis(wrist, index, middle, little) {
  const f = middle.clone().sub(wrist).normalize();
  const n = index.clone().sub(wrist).cross(little.clone().sub(wrist)).normalize();
  n.sub(f.clone().multiplyScalar(n.dot(f))).normalize();
  const sd = f.clone().cross(n);
  return new THREE.Matrix4().makeBasis(f, n, sd);
}

export class SignAvatar {
  constructor(container, { background = null } = {}) {
    this.container = container;
    this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    this.renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    container.append(this.renderer.domElement);
    Object.assign(this.renderer.domElement.style, { width: "100%", height: "100%", display: "block" });

    this.scene = new THREE.Scene();
    if (background) this.scene.background = new THREE.Color(background);
    this.camera = new THREE.PerspectiveCamera(28, 1, 0.1, 20);
    this.framing = { y: 1.2, dist: 1.9 };
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0x445566, 1.6));
    const key = new THREE.DirectionalLight(0xffffff, 1.6);
    key.position.set(0.6, 1.6, 2);
    this.scene.add(key);

    this.vrm = null;
    if (typeof window !== "undefined") (window.sbAvatars = window.sbAvatars || []).push(this);   // tools (render_sign.mjs) and console
    this.handPts = {}; // side -> { pts: 63 numbers, at }
    this.armTgt = {}; // side -> { t: wrist, e: elbow|undefined, at }
    this.armRest = null;
    this.handRest = null;
    this.flip = 1; // -1 for old VRM 0 characters (set in load)
    this.target = {}; // bone -> quaternion we are easing toward
    this.expr = {};
    this.clip = null;
    this.bones = [];        // every humanoid bone we ever drive (for the transition post-process)
    this.prevQ = new Map(); // last frame's rotations, so we can measure where a bone was heading
    this.blend = null;      // an inertialized transition in progress
    this.lastEnd = null;    // arm targets of the last pose we finished on
    this.nm = null;         // non-manual markers currently being held (brow / head)
    this.nmT = 0;
    this.last = performance.now();
    this.idleT = 0;
    new ResizeObserver(() => this.resize()).observe(container);
    this.resize();
    this.renderer.setAnimationLoop(() => this.tick());
  }

  /**
   * Spelling a word out letter by letter. Two things change while it lasts:
   *  - the camera moves in on the hand: a letter is a small, detailed shape, and at the normal framing
   *    the hand is a few dozen pixels across, where every fist looks alike;
   *  - the arm stays up between letters. Otherwise it begins sinking towards rest in the gap after each
   *    letter and the next letter yanks it back up - the jolt between Α and Π.
   */
  spellMode(on) {
    this.focus = on ? 1 : 0;
    this.spelling = !!on;
    if (on) this.restAt = 0;
  }

  updateView(dt) {
    if (!this.framing || !this.vrm) return;
    const f = this.framing;
    let want = { y: f.y, dist: f.dist, x: 0 };
    if (this.focus) {
      const h = this.vrm.humanoid.getNormalizedBoneNode("rightHand");
      const head = this.vrm.humanoid.getNormalizedBoneNode("head");
      if (h && head) {
        const p = h.getWorldPosition(new THREE.Vector3()), q = head.getWorldPosition(new THREE.Vector3());
        want = { y: (p.y + q.y) / 2, x: (p.x + q.x) / 2, dist: f.dist * 0.62 };  // hand and face together
      }
    }
    const k = 1 - Math.exp(-dt / 0.22);
    const v = this.view;
    v.y += (want.y - v.y) * k;
    v.x += (want.x - v.x) * k;
    v.dist += (want.dist - v.dist) * k;
    this.camera.position.set(v.x, v.y, v.dist);
    this.camera.lookAt(v.x, v.y, 0);
  }

  resize() {
    const w = this.container.clientWidth || 300, h = this.container.clientHeight || 300;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    // setSize clears the canvas; draw again now, or the page shows one empty frame (seen in renders on a resize)
    if (this.scene && this.camera) this.renderer.render(this.scene, this.camera);
  }

  async load(url) {
    const loader = new GLTFLoader();
    loader.register((p) => new VRMLoaderPlugin(p));
    const gltf = await loader.loadAsync(url);
    const vrm = gltf.userData.vrm;
    if (!vrm) throw new Error("This file is not a VRM character.");
    VRMUtils.removeUnnecessaryVertices(gltf.scene);
    VRMUtils.combineSkeletons?.(gltf.scene);
    if (vrm.meta && vrm.meta.metaVersion === "0") VRMUtils.rotateVRM0(vrm); // old VRM 0.x models
    vrm.scene.traverse((o) => (o.frustumCulled = false));
    if (this.vrm) {
      this.scene.remove(this.vrm.scene);
      VRMUtils.deepDispose(this.vrm.scene);
    }
    this.vrm = vrm;
    this.flip = vrm.meta && vrm.meta.metaVersion === "0" ? -1 : 1;
    this.scene.add(vrm.scene);
    // Frame the upper body: camera at chest height, based on the head position.
    vrm.scene.updateMatrixWorld(true);
    const head = vrm.humanoid.getNormalizedBoneNode("head");
    const hips = vrm.humanoid.getNormalizedBoneNode("hips");
    const hy = head ? head.getWorldPosition(new THREE.Vector3()).y : 1.4;
    const py = hips ? hips.getWorldPosition(new THREE.Vector3()).y : 0.9;
    this.framing = { y: (hy + py) / 2 + 0.12, dist: (hy - py) * 4.3 };
    this.view = { y: this.framing.y, dist: this.framing.dist, x: 0 };
    this.camera.position.set(0, this.framing.y, this.framing.dist);
    this.camera.lookAt(0, this.framing.y, 0);
    this.focus = 0;         // 0 = whole upper body, 1 = close on the signing hand
    this.bones = [];
    for (const name of Object.keys(vrm.humanoid.normalizedHumanBones || {})) {
      const node = vrm.humanoid.getNormalizedBoneNode(name);
      if (node) this.bones.push(node);
    }
    this.prevQ = new Map();
    this.blend = null;
    this.lastEnd = null;
    this.handRest = this.measureHands();
    this.armRest = this.measureArms();
    this.body = this.measureBody();
    this.shape = this.measureShape();
    this.hang = this.measureHang();
    this.retreat = null;
    // console switch for comparisons: localStorage.sb_contacts = "off"
    try { this.contacts = localStorage.getItem("sb_contacts") !== "off"; } catch { this.contacts = true; }
    this.addArmColliders();
    this.buildFace(vrm);
    this.rest();
    // Start AT rest: a model loads in its bind pose (arms straight out), and easing from there showed a T-pose
    // swinging its arms down for a quarter of a second whenever the page opened (seen in renders).
    for (const [bone, q] of Object.entries(this.target)) {
      const node = vrm.humanoid.getNormalizedBoneNode(bone);
      if (node) node.quaternion.copy(q);
    }
    return vrm;
  }

  /**
   * Which face this character can show (face.js faceRig): its own ARKit morph targets, VRoid's separate brow / eye /
   * mouth targets, or only the VRM expression presets. Remembers where each morph target lives.
   */
  buildFace(vrm) {
    const targets = new Map(), names = [];
    vrm.scene.traverse((o) => {
      if (!o.isMesh || !o.morphTargetDictionary || !o.morphTargetInfluences) return;
      for (const [name, index] of Object.entries(o.morphTargetDictionary)) {
        const bare = name.includes(".") ? name.slice(name.lastIndexOf(".") + 1) : name;
        const key = bare.toLowerCase();
        if (!targets.has(key)) { targets.set(key, []); names.push(bare); }
        targets.get(key).push({ mesh: o, index });
      }
    });
    this.faceRig = faceRig(names);
    this.faceTargets = targets;
    this.faceCur = {};
    this.faceRec = null;
    try { if (localStorage.getItem("sb_face") === "presets") this.faceRig = { mode: "presets", resolve: () => null }; } catch { /* no storage */ }
  }

  // Kalidokit rotations were designed for VRM 0 facing away; VRM 1 faces the camera,
  // which is a 180° turn around Y: flip X and Z.
  setBone(name, [x, y, z]) {
    const f = this.flip; // VRM 1 faces the camera (flip X and Z); a VRM 0 rig is already the way Kalidokit expects
    this.target[toVrm(name)] = new THREE.Quaternion().setFromEuler(new THREE.Euler(-x * f, y, -z * f, "XYZ"));
  }

  rest() {
    const old = Object.keys(this.target || {});
    this.target = {};
    this.handPts = {};
    this.armTgt = {};
    this.retreat = null;
    // every bone that was being driven (spine, neck, fingers...) glides back to neutral instead of freezing mid-pose
    for (const bn of old) if (!REST[bn]) this.target[bn] = new THREE.Quaternion();
    for (const [b, [x, y, z]] of Object.entries(REST)) this.target[b] = new THREE.Quaternion().setFromEuler(new THREE.Euler(x * this.flip, y, z * this.flip));
    // The torso and head always have a neutral to return to, even when nothing ever drove them (fingerspelling
    // clips carry hands only). Without a target nothing pulled them back, so every small push they got - the
    // transition after each word extrapolates ALL bones - stayed for good and added up over a long sentence
    // until the whole character leant over and the camera, which follows the head, ended up looking up at it.
    for (const b of TORSO) if (!this.target[b]) this.target[b] = new THREE.Quaternion();
    this.expr = {};
    this.faceRec = null;
  }

  /**
   * Go back to the neutral pose the way a person does: the arms keep the momentum they had,
   * then ease in and ease out over most of a second. rest() alone made the bones chase the
   * neutral pose exponentially - fastest in the very first frame - which read as a pop.
   */
  relax(dur = 0.7) {
    // An arm that is being placed by its wrist (most signs) is lowered the same way: the WRIST travels down
    // to where it hangs, close to the body, and the elbow follows. Turning the joints straight back to their
    // rest angles instead swings the hand out sideways on its way down.
    const keep = {};
    if (coarticulation()) {
      for (const [side, tg] of Object.entries(this.armTgt || {})) if (this.canLower(side)) keep[side] = tg;
    }
    this.rest();                       // everything else (head, spine, fingers, face) heads for neutral now
    for (const [side, tg] of Object.entries(keep)) {
      this.armTgt[side] = tg;
      this.lowerArm(side, dur);
    }
    this.beginBlend(Object.keys(keep).length ? Math.min(0.3, dur) : dur);
  }

  canLower(side) {
    const tg = this.armTgt && this.armTgt[side];
    return !!(tg && tg.t && !tg.o && this.hang && this.hang[side] && this.armRest && this.armRest[side]);
  }

  // Start lowering one arm to its side by moving its wrist target there (see relax and stepRetreat).
  lowerArm(side, dur = 0.7) {
    if (!this.canLower(side)) return false;
    const tg = this.armTgt[side], s0 = side.toLowerCase();
    const l = (this.reach && this.reach[side]) || tg.l || 1.6;
    const hang = this.hang[side];
    this.retreat = this.retreat || {};
    this.retreat[side] = { t: 0, dur, a: tg.t.slice(), b: hang.t.map((v) => v * l), ea: tg.e ? tg.e.slice() : hang.e.slice(), eb: hang.e };
    this.armTgt[side] = { t: tg.t.slice(), e: tg.e, at: performance.now() };
    delete this.target[`${s0}UpperArm`];
    delete this.target[`${s0}LowerArm`];
    delete this.handPts[side];
    this.target[`${s0}Hand`] = this.restBone(`${s0}Hand`);
    for (const [b] of CHAINS) this.target[`${s0}${b}`] = this.restBone(`${s0}${b}`);
    return true;
  }

  // One step of lowering arms. Each side runs on its own, also while the other arm is signing.
  stepRetreat(dt) {
    if (!this.retreat) return;
    for (const [side, r] of Object.entries(this.retreat)) {
      if (!this.armTgt[side]) { delete this.retreat[side]; continue; }
      r.t += dt;
      const w = smootherstep(r.t / r.dur);
      const mixv = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
      // The hand comes down in a shallow arc IN FRONT of the body, and the elbow drops first: a straight line
      // from beside the head to the hip passes so close to the shoulder that the elbow has to stick out sideways.
      const M = [0.25 * (r.a[0] + r.b[0]), 0.5 * (r.a[1] + r.b[1]), Math.max(r.a[2], r.b[2]) + 0.35]; // in front of the chest
      const t = [0, 1, 2].map((i) => (1 - w) * (1 - w) * r.a[i] + 2 * w * (1 - w) * M[i] + w * w * r.b[i]);
      const we = smootherstep(Math.min(1, (r.t / r.dur) * 2.4));
      this.armTgt[side] = { t, e: mixv(r.ea, r.eb, we), free: w, at: performance.now() };
      if (r.t >= r.dur + 0.45) {       // arrived AND settled (the arm trails its target a little): hand over to the rest pose
        delete this.retreat[side];
        const s0 = side.toLowerCase();
        delete this.armTgt[side];
        if (this.twist) delete this.twist[side];
        for (const b of [`${s0}UpperArm`, `${s0}LowerArm`]) this.target[b] = this.restBone(b);
      }
    }
  }

  // Where each wrist and elbow are, relative to the shoulder, when the arm hangs in the rest pose - read off
  // the character itself, so "lower the arm" ends exactly on this character's own rest pose.
  measureHang() {
    const out = {};
    if (!this.armRest) return out;
    const h = this.vrm.humanoid;
    const names = ["leftUpperArm", "rightUpperArm", "leftLowerArm", "rightLowerArm"];
    const saved = names.map((n) => { const b = h.getNormalizedBoneNode(n); return b ? b.quaternion.clone() : null; });
    names.forEach((n) => { const b = h.getNormalizedBoneNode(n); if (b) b.quaternion.copy(this.restBone(n)); });
    this.vrm.scene.updateMatrixWorld(true);
    for (const [side, r] of Object.entries(this.armRest)) {
      const hand = h.getNormalizedBoneNode(`${side.toLowerCase()}Hand`);
      if (!hand) continue;
      const S = r.up.getWorldPosition(new THREE.Vector3());
      const E = r.lo.getWorldPosition(new THREE.Vector3()).sub(S), H = hand.getWorldPosition(new THREE.Vector3()).sub(S);
      const reach = r.L1 + r.L2;
      out[side] = { t: [H.x / reach, H.y / reach, H.z / reach], e: [E.x, E.y, E.z] }; // t per unit of arm length
    }
    names.forEach((n, i) => { const b = h.getNormalizedBoneNode(n); if (b && saved[i]) b.quaternion.copy(saved[i]); });
    this.vrm.scene.updateMatrixWorld(true);
    return out;
  }

  restBone(name) {
    const r = REST[name];
    return r ? new THREE.Quaternion().setFromEuler(new THREE.Euler(r[0] * this.flip, r[1], r[2] * this.flip))
             : new THREE.Quaternion();
  }

  // One arm goes back to hanging at the side (a one-handed sign after a two-handed one).
  releaseArm(side) {
    if (coarticulation() && this.lowerArm(side, 0.6)) return;
    if (this.retreat) delete this.retreat[side];
    const s0 = side.toLowerCase();
    delete this.armTgt[side];
    delete this.handPts[side];
    if (this.twist) delete this.twist[side];
    for (const b of [`${s0}UpperArm`, `${s0}LowerArm`, `${s0}Hand`]) this.target[b] = this.restBone(b);
    for (const [b] of CHAINS) this.target[`${s0}${b}`] = this.restBone(`${s0}${b}`);
  }

  // Fingerspelling: let the fingers open for a moment so a repeated letter (ΛΛ, ΝΝ) is visibly typed twice.
  relaxFingers() {
    for (const side of ["right", "left"]) {
      delete this.handPts[side[0].toUpperCase() + side.slice(1)];
      this.target[`${side}Hand`] = this.restBone(`${side}Hand`);
      for (const [b] of CHAINS) this.target[`${side}${b}`] = this.restBone(`${side}${b}`);
    }
  }

  applyFrame(frame) {
    const hang = {};
    for (const [side, arm] of Object.entries(frame.a || {})) hang[side] = !!(arm && arm.t && arm.t[1] < -1.0);   // below the hips: relax (was -1.3: clawed hands at the hips)
    const isHangBone = (name) => {
      const m = /^(left|right)(Hand|Thumb|Index|Middle|Ring|Little)/i.exec(toVrm(name));
      return !!m && hang[m[1][0].toUpperCase() + m[1].slice(1).toLowerCase()];
    };
    // The torso and head from video tracking wobble from frame to frame, and a wobbling torso drags the whole
    // character with it. A signer's body is nearly still: the hips are not driven at all, the spine and chest
    // follow only a part of what was tracked, and both (and the head) are smoothed over about a fifth of a second.
    this.calm = this.calm || {};
    for (const [name, rot] of Object.entries(frame.b || {})) {
      if (isHangBone(name)) continue;
      if (name === "Hips") continue;
      const gain = name === "Spine" || name === "Chest" ? 0.4 : name === "Neck" ? 0.8 : 0;
      if (!gain) { this.setBone(name, rot); continue; }
      const c = (this.calm[name] = this.calm[name] || [0, 0, 0]);
      for (let i = 0; i < 3; i++) c[i] += (rot[i] * gain - c[i]) * 0.08;
      this.setBone(name, c);
    }
    // Rotation channel: joint angles given directly, as SMPL-X motion provides them. No axis
    // flip here - SMPL-X and VRM 1.0 agree on Y up, X to the model's left, Z out of the chest,
    // and both rest in a T-pose, so a local joint rotation already means the same thing. A
    // VRM 0 rig faces the other way, so it is turned half a circle about Y.
    for (const [bone, r] of Object.entries(frame.q || {})) {
      const q = limitJoint(new THREE.Quaternion(r[0], r[1], r[2], r[3]), bone); // human ranges (fingers, collar bones)
      this.target[bone] = this.flip === -1 ? YFLIP.clone().multiply(q).multiply(YFLIP) : q;
    }
    // A clip that states the arm rotations outright must not also be pulled by old IK targets.
    for (const side of ["Right", "Left"]) {
      if ((frame.q && frame.q[`${side.toLowerCase()}UpperArm`]) || (frame.b && frame.b[`${side}UpperArm`])) {
        delete this.armTgt[side];
      }
    }
    for (const [side, arm] of Object.entries(frame.a || {})) {
      if (!this.armRest || !this.armRest[side]) continue;
      this.armTgt[side] = { ...arm, at: performance.now() };
      if (this.retreat) delete this.retreat[side];
      const s0 = side.toLowerCase();
      delete this.target[`${s0}UpperArm`];
      delete this.target[`${s0}LowerArm`];
    }
    for (const side of Object.keys(hang)) {
      if (!hang[side]) continue;
      const s0 = side.toLowerCase();
      delete this.handPts[side];
      this.target[`${s0}Hand`] = this.restBone(`${s0}Hand`);
      for (const [b] of CHAINS) this.target[`${s0}${b}`] = this.restBone(`${s0}${b}`);
    }
    for (const [side, pts] of Object.entries(frame.h || {})) {
      if (hang[side]) continue;
      if (!this.handRest || !this.handRest[side] || !pts || pts.length !== 63) continue;
      this.handPts[side] = { pts, at: performance.now() };
      // the direct solver drives this hand: drop the rougher Kalidokit targets for it
      const s0 = side.toLowerCase();
      delete this.target[`${s0}Hand`];
      for (const [b] of CHAINS) delete this.target[`${s0}${b}`];
    }
    // "v": rotations already in VRM 1.0 space (hand-authored poses, e.g. fingerspelling arm)
    for (const [b, [x, y, z]] of Object.entries(frame.v || {})) {
      const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, "XYZ"));
      // VRM 0 characters are turned 180 degrees about the vertical axis: express the same rotation in their frame
      if (this.flip === -1) { q.x = -q.x; q.z = -q.z; }
      this.target[b] = q;
    }
    this.expr = { ...(frame.e || {}) };
    // the sign's own face (recorded "f" in clip.face_keys order, or the older "e" values) as ARKit channels
    this.faceRec = frameChannels(frame, this.clip && this.clip.data && this.clip.data.face_keys);
  }

  // Read the character's own hand geometry in its rest pose (before any animation), per side.
  measureHands() {
    const h = this.vrm.humanoid, out = {};
    this.vrm.scene.updateMatrixWorld(true);
    const pos = (n) => n.getWorldPosition(new THREE.Vector3());
    for (const side of ["Right", "Left"]) {
      const s0 = side.toLowerCase();
      const hand = h.getNormalizedBoneNode(`${s0}Hand`);
      const idx = h.getNormalizedBoneNode(`${s0}IndexProximal`), mid = h.getNormalizedBoneNode(`${s0}MiddleProximal`);
      const lit = h.getNormalizedBoneNode(`${s0}LittleProximal`);
      if (!hand || !idx || !mid || !lit || !hand.parent) continue;
      const bones = [];
      for (const [b] of CHAINS) {
        const node = h.getNormalizedBoneNode(`${s0}${b}`);
        if (!node || !node.parent) continue;
        const child = node.children.find((c) => Object.values(h.normalizedHumanBones || {}).some((x) => x.node === c)) || node.children[0];
        let dir;
        if (child) dir = pos(child).sub(pos(node));
        else dir = pos(node).sub(pos(node.parent)); // fingertip bone: keep the direction of the segment before it
        if (dir.lengthSq() < 1e-10) continue;
        bones.push({ name: `${s0}${b}`, node, restQ: node.quaternion.clone(), dir: dir.normalize(), parentRest: node.parent.getWorldQuaternion(new THREE.Quaternion()),
                     worldRest: node.getWorldQuaternion(new THREE.Quaternion()) });   // bind pose, for measurements
      }
      out[side] = {
        hand, restQ: hand.quaternion.clone(), basis: handBasis(pos(hand), pos(idx), pos(mid), pos(lit)),
        handRest: hand.getWorldQuaternion(new THREE.Quaternion()),
        armRest: hand.parent.getWorldQuaternion(new THREE.Quaternion()),
        bones, chain: CHAINS.map(([b, a, c]) => ({ name: `${s0}${b}`, a, c })),
      };
    }
    return out;
  }

  measureArms() {
    const h = this.vrm.humanoid, out = {};
    this.vrm.scene.updateMatrixWorld(true);
    const node = (n) => h.getNormalizedBoneNode(n);
    const pos = (n) => n.getWorldPosition(new THREE.Vector3());
    const lU = node("leftUpperArm"), rU = node("rightUpperArm");
    if (!lU || !rU) return out;
    const sw = pos(lU).distanceTo(pos(rU));
    for (const side of ["Right", "Left"]) {
      const s0 = side.toLowerCase();
      const up = node(`${s0}UpperArm`), lo = node(`${s0}LowerArm`), hand = node(`${s0}Hand`);
      if (!up || !lo || !hand) continue;
      const S = pos(up), E = pos(lo), H = pos(hand);
      out[side] = {
        up, lo, sw, L1: S.distanceTo(E), L2: E.distanceTo(H),
        upDir: E.clone().sub(S).normalize(), loDir: H.clone().sub(E).normalize(),
        upParentRest: up.parent.getWorldQuaternion(new THREE.Quaternion()),
        loParentRest: lo.parent.getWorldQuaternion(new THREE.Quaternion()),
        outward: side === "Right" ? -1 : 1, // avatar's right arm is on world -x
      };
    }
    return out;
  }

  // Chest/belly volume, measured in the character's own space with its own forward direction
  // (old VRM 0 files face the other way inside, so nothing here assumes a fixed axis).
  measureBody() {
    const h = this.vrm.humanoid, root = this.vrm.scene;
    const p = (n) => { const b = h.getNormalizedBoneNode(n); return b ? root.worldToLocal(b.getWorldPosition(new THREE.Vector3())) : null; };
    const lU = p("leftUpperArm"), rU = p("rightUpperArm"), hips = p("hips"), neck = p("neck") || p("head");
    const chest = p("upperChest") || p("chest") || p("spine");
    if (!lU || !rU || !hips || !neck || !chest) return null;
    const side = lU.clone().sub(rU), sw = side.length();
    side.normalize();
    const up = neck.clone().sub(hips).normalize();
    const fwd = side.clone().cross(up).normalize();
    const mid = lU.clone().add(rU).multiplyScalar(0.5);
    const c = mid.clone().add(fwd.clone().multiplyScalar(chest.clone().sub(mid).dot(fwd))); // on the spine line at chest depth
    return { c, side, up, fwd, y0: hips.clone().sub(c).dot(up) - 0.15 * sw, y1: neck.clone().sub(c).dot(up), half: 0.62 * sw, front: 0.8 * sw };
  }

  // The character's real outline, read off its own mesh while it stands in its rest pose:
  // how far the chest/belly (clothes included) reach forwards, backwards and sideways at each
  // height, and how big the head is. Only surfaces skinned to the torso (or head) count, so
  // long hair hanging in front of the chest does not make the body look fatter than it is.
  // Every character is different - an anime girl in a hoodie and a slim robot need different
  // limits - which is why this is measured rather than guessed.
  measureShape() {
    const b = this.body;
    const vrm = this.vrm, h = vrm.humanoid;
    if (!b) return null;
    vrm.scene.updateMatrixWorld(true);
    const sw = b.half / 0.62;
    const rawSet = (names) => new Set(names.map((n) => h.getRawBoneNode(n)).filter(Boolean));
    const torsoBones = rawSet(["hips", "spine", "chest", "upperChest", "neck", "leftShoulder", "rightShoulder"]);
    const headBones = rawSet(["head", "neck", "jaw"]);
    // Plain (non-skinned) stand-ins: in the rest pose the bind positions ARE the pose, and a
    // plain mesh is far faster to ray-test than a skinned one.
    const proxies = [];
    vrm.scene.traverse((o) => {
      if (!o.isMesh || !o.geometry || !o.geometry.attributes.position) return;
      const m = new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
      m.matrixWorld.copy(o.matrixWorld);
      if (o.isSkinnedMesh && o.bindMatrix) m.matrixWorld.multiply(o.bindMatrix);
      m.matrixAutoUpdate = false;
      m.userData.src = o;
      proxies.push(m);
    });
    if (!proxies.length) return null;
    const boneOf = (src, vi) => {
      const g = src.geometry, si = g.attributes.skinIndex, wt = g.attributes.skinWeight;
      if (!src.isSkinnedMesh || !si || !wt || !src.skeleton) return null;
      let best = -1, bw = -1;
      for (let k = 0; k < 4; k++) { const w = wt.getComponent(vi, k); if (w > bw) { bw = w; best = si.getComponent(vi, k); } }
      return src.skeleton.bones[best] || null;
    };
    const rc = new THREE.Raycaster();
    const W2L = (v) => vrm.scene.localToWorld(v.clone());
    const dirW = (v) => v.clone().transformDirection(vrm.scene.matrixWorld);
    // distance from `from` along `dir` (both body-local) to the first surface owned by `owners`
    const hit = (from, dir, owners, far) => {
      rc.set(W2L(from), dirW(dir));
      rc.far = far;
      for (const it of rc.intersectObjects(proxies, false)) {
        const src = it.object.userData.src;
        const bone = it.face ? boneOf(src, it.face.a) : null;
        if (!bone || owners.has(bone)) return it.distance; // unskinned props count as body
      }
      return null;
    };
    const far = 3 * sw;
    // shoulder height (arms stick out sideways there in the T-pose; side rays stop below it)
    const armY = h.getRawBoneNode("leftUpperArm")
      ? vrm.scene.worldToLocal(h.getRawBoneNode("leftUpperArm").getWorldPosition(new THREE.Vector3())).sub(b.c).dot(b.up)
      : b.y1;
    const prof = [];
    const N = 10;
    let lastW = 0.55 * sw;
    for (let i = 0; i <= N; i++) {
      const y = b.y0 + (b.y1 - b.y0) * (i / N);
      const at = b.c.clone().addScaledVector(b.up, y);
      const f = hit(at.clone().addScaledVector(b.fwd, far), b.fwd.clone().negate(), torsoBones, 2 * far);
      const k = hit(at.clone().addScaledVector(b.fwd, -far), b.fwd, torsoBones, 2 * far);
      let W = null;
      if (y < armY - 0.25 * sw) {
        const l = hit(at.clone().addScaledVector(b.side, far), b.side.clone().negate(), torsoBones, 2 * far);
        const r = hit(at.clone().addScaledVector(b.side, -far), b.side, torsoBones, 2 * far);
        if (l !== null && r !== null) W = Math.max(far - l, far - r);
      }
      if (W !== null && W > 0.1 * sw && W < 1.2 * sw) lastW = W;
      const F = f !== null ? far - f : null, B = k !== null ? far - k : null;
      if (F === null || B === null || F <= 0 || B <= 0) continue;
      prof.push({ y, W: lastW, F: Math.min(F, 1.0 * sw), B: Math.min(B, 1.0 * sw) });
    }
    // above the armpit the chest keeps the width it had just below it; narrow to the neck
    for (const p of prof) if (p.y > armY) p.W = Math.min(p.W, 0.35 * sw + (lastW - 0.35 * sw) * Math.max(0, (b.y1 - p.y) / Math.max(1e-6, b.y1 - armY)));
    // the head: an ellipsoid around the face, sized by rays from the front, the side and above
    let head = null;
    const hn = h.getRawBoneNode("head");
    if (hn) {
      const hp = vrm.scene.worldToLocal(hn.getWorldPosition(new THREE.Vector3()));
      const top = hit(hp.clone().addScaledVector(b.up, far), b.up.clone().negate(), headBones, far);
      const H = top !== null ? far - top : 0.45 * sw; // head bone -> top of the head
      const c = hp.clone().addScaledVector(b.up, 0.45 * H);
      let F = Infinity, S = Infinity;
      for (const dy of [-0.1, 0.1, 0.25]) { // face height, take the closest surface (hair only adds)
        const at = c.clone().addScaledVector(b.up, dy * H);
        const f = hit(at.clone().addScaledVector(b.fwd, far), b.fwd.clone().negate(), headBones, far);
        const sd = hit(at.clone().addScaledVector(b.side, far), b.side.clone().negate(), headBones, far);
        if (f !== null) F = Math.min(F, far - at.clone().sub(c).dot(b.fwd) - f);
        if (sd !== null) S = Math.min(S, far - sd);
      }
      if (!isFinite(F) || F <= 0) F = 0.3 * sw;
      if (!isFinite(S) || S <= 0) S = 0.3 * sw;
      head = { c, F: Math.min(F, 0.8 * sw), S: Math.min(S, 0.8 * sw), U: 0.55 * H };
    }
    for (const m of proxies) m.material.dispose();
    if (prof.length < 3) {
      // measuring failed (unusual model): fall back to proportions of the shoulder width
      prof.length = 0;
      for (let i = 0; i <= 4; i++) prof.push({ y: b.y0 + (b.y1 - b.y0) * (i / 4), W: 0.55 * sw, F: 0.42 * sw, B: 0.38 * sw });
    }
    return { prof, head, sw };
  }

  // Points along one arm that must never end up inside the body: forearm, wrist, palm and the
  // five fingertips (world space).
  armPoints(side) {
    const h = this.vrm.humanoid, s0 = side.toLowerCase();
    const P = (n) => { const b = h.getNormalizedBoneNode(`${s0}${n}`); return b ? b.getWorldPosition(new THREE.Vector3()) : null; };
    const pts = [];
    const lo = P("LowerArm"), hand = P("Hand"), mid = P("MiddleProximal");
    if (lo && hand) pts.push({ p: lo.clone().lerp(hand, 0.6), kind: "arm" });
    if (hand) pts.push({ p: hand, kind: "hand" });
    if (hand && mid) pts.push({ p: hand.clone().lerp(mid, 0.6), kind: "palm" });
    for (const f of ["Thumb", "Index", "Middle", "Ring", "Little"]) {
      const d = P(`${f}Distal`), i = P(f === "Thumb" ? "ThumbProximal" : `${f}Intermediate`);
      if (d && i) pts.push({ p: d.clone().add(d.clone().sub(i).multiplyScalar(0.8)), kind: "tip" }); // fingertip, past the last joint
    }
    return pts;
  }

  // Where point p (world) has to go to be outside the torso and the head; null if it is fine.
  pushOut(p, kind) {
    const sh = this.shape, b = this.body;
    if (!sh || !b) return null;
    const root = this.vrm.scene;
    const L = root.worldToLocal(p.clone());
    const rel = L.clone().sub(b.c);
    const y = rel.dot(b.up), x = rel.dot(b.side), z = rel.dot(b.fwd);
    const m = 0.02 * sh.sw; // a few millimetres of air: touching the shirt is fine, entering it is not
    let out = null;
    const pr = sh.prof;
    if (y >= pr[0].y && y <= pr[pr.length - 1].y) {
      const sec = profileAt(pr, y);
      const q = exitSection(x, z, sec.W, sec.F, sec.B, m);
      if (q) out = b.c.clone().addScaledVector(b.up, y).addScaledVector(b.side, q[0]).addScaledVector(b.fwd, q[1]);
    }
    if (!out && sh.head && kind !== "arm") {
      const hd = sh.head;
      // squash space so the head ellipsoid becomes a unit ball, push out, unsquash
      const r = L.clone().sub(hd.c);
      const hx = r.dot(b.side) / hd.S, hy = r.dot(b.up) / hd.U, hz = r.dot(b.fwd) / hd.F;
      const k = Math.hypot(hx, hy, hz);
      if (k < 1 && k > 1e-6 && hz > -0.2) {
        const s = (1 + m / hd.F) / k;
        out = hd.c.clone().addScaledVector(b.side, hx * s * hd.S).addScaledVector(b.up, hy * s * hd.U).addScaledVector(b.fwd, hz * s * hd.F);
      }
    }
    return out ? root.localToWorld(out) : null;
  }

  // Turn the whole arm about the shoulder so that point `from` moves towards `to` (world).
  swingArm(side, from, to, amount = 1) {
    const r = this.armRest && this.armRest[side];
    if (!r) return;
    const S = r.up.getWorldPosition(new THREE.Vector3());
    const a = from.clone().sub(S), c = to.clone().sub(S);
    if (a.lengthSq() < 1e-10 || c.lengthSq() < 1e-10) return;
    let d = new THREE.Quaternion().setFromUnitVectors(a.normalize(), c.normalize());
    if (amount < 1) d = new THREE.Quaternion().slerp(d, amount);
    const P = r.up.parent.getWorldQuaternion(new THREE.Quaternion());
    // world-space turn d applied on top of the bone: local' = P^-1 d P local
    r.up.quaternion.premultiply(P.clone().invert().multiply(d).multiply(P));
    r.up.updateMatrixWorld(true);
  }

  // The other arm is an obstacle too. Signs where a hand rests on the opposite forearm
  // (ΥΠΟΛΟΓΙΣΤΗΣ, ΒΟΗΘΑΩ, ΜΑΘΑΙΝΩ ...) came out with the fingers buried in the arm: the tracked
  // signer's proportions are not the character's, and nothing checked arm against arm - only arm
  // against body. Only the PENETRATION is undone, so the hands still touch: in sign language the
  // contact carries meaning, and pushing the hands apart would be a different sign.
  // The deepest single penetration is resolved, half by each arm, exactly like the body rules.
  handArmPush(want) {
    const h = this.vrm.humanoid;
    const seg = {};
    for (const side of ["Right", "Left"]) {
      const s0 = side.toLowerCase();
      const lo = h.getNormalizedBoneNode(`${s0}LowerArm`), hand = h.getNormalizedBoneNode(`${s0}Hand`);
      const mid = h.getNormalizedBoneNode(`${s0}MiddleProximal`);
      if (!lo || !hand || !mid || !want[side]) return;
      const a = lo.getWorldPosition(new THREE.Vector3()), b = hand.getWorldPosition(new THREE.Vector3());
      // The limb measures itself: an arm is about 0.15 of its own length across, and a palm about a
      // quarter of its length thick. Shoulder width is no yardstick here - this character has narrow
      // shoulders and long arms, and radii taken from it came out half the size they should be.
      seg[side] = { a, b, r: 0.15 * a.distanceTo(b), palm: 0.25 * b.distanceTo(mid.getWorldPosition(new THREE.Vector3())) };
    }
    const half = { Right: new THREE.Vector3(), Left: new THREE.Vector3() };
    let worst = 0;
    const take = (side, push) => {
      const d = push.length();
      if (d <= worst) return;
      worst = d;
      const other = side === "Right" ? "Left" : "Right";
      half[side].copy(push).multiplyScalar(0.5);
      half[other].copy(push).multiplyScalar(-0.5);
    };
    for (const side of ["Right", "Left"]) {
      const other = side === "Right" ? "Left" : "Right";
      for (const pt of this.armPoints(side)) {
        if (pt.kind === "arm") continue;                       // the forearms are compared as a pair below
        const push = separate(pt.p, seg[other].a, seg[other].b,
                              pt.kind === "tip" ? seg[other].r : seg[other].r + seg[side].palm);
        if (push) take(side, push);
      }
    }
    const c = closestOnSegments(seg.Right.a, seg.Right.b, seg.Left.a, seg.Left.b);
    const both = seg.Right.r + seg.Left.r;
    if (c.d > 1e-6 && c.d < both) take("Right", c.p.clone().sub(c.q).setLength(both - c.d));
    want.Right.add(half.Right);
    want.Left.add(half.Left);
  }

  // Final clean-up of every frame, after all other motion: hands and arms out of the body, out of the
  // face, and the two palms not through each other.
  //
  // How: for each arm, find the point that is deepest inside and the shortest way out for it - forwards or
  // sideways, never backwards. That "push" is then SMOOTHED over time and applied as one small turn of the
  // arm at the shoulder. Without the smoothing a hand that hovers at the surface is corrected in one frame
  // and not in the next, which shows as shaking; and a push that could point backwards once swung a whole
  // arm round behind the body. Last frame's correction is taken off again before the next frame is worked
  // out (undoContacts), so corrections never pile up or leak into the motion itself.
  resolveContacts(dt = 1 / 60) {
    if (!this.shape || !this.armRest || this.contacts === false) return;
    this.vrm.scene.updateMatrixWorld(true);
    const sw = this.shape.sw, cap = 0.6 * sw;
    const want = {}, hand = {};
    for (const side of ["Right", "Left"]) {
      const r = this.armRest[side];
      if (!r) continue;
      let worst = null, depth = 0;
      for (const pt of this.armPoints(side)) {
        const to = this.pushOut(pt.p, pt.kind);
        if (!to) continue;
        const d = to.distanceTo(pt.p);
        if (d > depth) { depth = d; worst = to.sub(pt.p); }
      }
      want[side] = worst || new THREE.Vector3();
      hand[side] = this.vrm.humanoid.getNormalizedBoneNode(`${side.toLowerCase()}Hand`).getWorldPosition(new THREE.Vector3());
    }
    if (want.Right && want.Left) this.handArmPush(want);
    // palm against palm: allowed to touch, not to pass through
    const pl = this.palmCentre("left"), pr = this.palmCentre("right");
    if (pl && pr && want.Left && want.Right) {
      pl.add(want.Left); pr.add(want.Right);
      const minD = 0.2 * sw, d = pl.distanceTo(pr);
      if (d < minD) {
        let n = pl.clone().sub(pr);
        if (n.lengthSq() < 1e-10) n = this.body.side.clone().transformDirection(this.vrm.scene.matrixWorld);
        n.normalize();
        want.Left.addScaledVector(n, (minD - d) / 2);
        want.Right.addScaledVector(n, -(minD - d) / 2);
      }
    }
    this.push = this.push || {};
    this.preContact = {};
    const k = 1 - Math.exp(-dt / 0.07); // about 70 ms to follow a change
    for (const side of Object.keys(want)) {
      const w = want[side];
      if (w.length() > cap) w.setLength(cap);
      const p = (this.push[side] = this.push[side] || new THREE.Vector3());
      p.lerp(w, k);
      if (p.lengthSq() < 1e-10) continue;
      this.preContact[side] = this.armRest[side].up.quaternion.clone();
      this.swingArm(side, hand[side], hand[side].clone().add(p));
    }
  }

  // Take last frame's contact correction off again, so this frame starts from the motion itself.
  undoContacts() {
    for (const [side, q] of Object.entries(this.preContact || {})) {
      const r = this.armRest && this.armRest[side];
      if (r) r.up.quaternion.copy(q);
    }
    this.preContact = {};
  }

  palmCentre(s0) {
    const h = this.vrm.humanoid;
    const a = h.getNormalizedBoneNode(`${s0}Hand`), m = h.getNormalizedBoneNode(`${s0}MiddleProximal`);
    return a && m ? a.getWorldPosition(new THREE.Vector3()).lerp(m.getWorldPosition(new THREE.Vector3()), 0.55) : null;
  }

  /**
   * Recorded signers finish by folding their hands in their lap. That is the signer resting, not the
   * sign, and on our character it looks like fingers knotted through each other. The importer cuts it
   * off where it can; this catches every clip it missed (feeder recordings included): late in a clip,
   * once both hands have come down into the lower torso and close together after having been higher,
   * the sign is over - stop it there and let the character relax its own way.
   */
  watchLapRest() {
    const c = this.clip, b = this.body, sh = this.shape;
    if (!c || !b || !sh || this.lapRest === false) return;
    const n = c.data.frames.length;
    const prog = (c.t * (c.data.fps || 25)) / n;
    const h = this.vrm.humanoid, root = this.vrm.scene;
    const palm = (s0) => {
      const a = h.getNormalizedBoneNode(`${s0}Hand`), m = h.getNormalizedBoneNode(`${s0}MiddleProximal`);
      return a && m ? a.getWorldPosition(new THREE.Vector3()).lerp(m.getWorldPosition(new THREE.Vector3()), 0.5) : null;
    };
    const pl = palm("left"), pr = palm("right");
    if (!pl || !pr) return;
    const y = (p) => root.worldToLocal(p.clone()).sub(b.c).dot(b.up);
    const top = Math.max(y(pl), y(pr));
    c.peak = Math.max(c.peak ?? -Infinity, top);
    if (prog < 0.55) return;
    const low = b.y0 + 0.45 * (b.y1 - b.y0);                  // lower part of the torso
    const close = pl.distanceTo(pr) < 0.55 * sh.sw;            // hands together
    if (top < low && close && c.peak > top + 0.25 * sh.sw) {   // ...and they came DOWN to get there
      this.lastEnd = null;
      this.clip = null;
      this.restAt = 0;
      this.relax(0.7);
      c.resolve();
    }
  }

  // The character's forward direction in world space (null if the body could not be measured).
  frontDir() {
    if (!this.body) return null;
    this.vrm.scene.updateMatrixWorld(true);
    return this.body.fwd.clone().transformDirection(this.vrm.scene.matrixWorld);
  }

  // A raised hand must stay in front of the shoulder line: signing never happens behind the back.
  // toT = wrist target relative to the shoulder S (world space). Hands hanging at the sides are left alone.
  noBehind(S, toT, fw, raisedOnly) {
    const b = this.body;
    if (!b || !fw) return toT;
    const L = this.vrm.scene.worldToLocal(S.clone().add(toT));
    // fades in over a band below the torso volume, so a hand on its way down is let go gradually (a hard
    // edge here made the hand jump backwards the moment it passed hip height)
    const band = 0.35 * (b.y1 - b.y0);
    const fade = raisedOnly ? smoothstep((L.clone().sub(b.c).dot(b.up) - (b.y0 - band)) / band) : 1;
    if (fade <= 0) return toT;
    const sw = (this.shape && this.shape.sw) || (b.half / 0.62);
    const minF = 0.25 * sw * fade;
    const f = toT.dot(fw);
    return f < minF ? toT.clone().addScaledVector(fw, minF - f) : toT;
  }

  // Push a wrist target out of the body (towards the character's front), fading out towards the sides.
  keepOut(T) {
    const b = this.body;
    if (!b) return T;
    const root = this.vrm.scene;
    const L = root.worldToLocal(T.clone());
    const rel = L.clone().sub(b.c);
    const y = rel.dot(b.up);
    const band = 0.2 * (b.y1 - b.y0);                       // soft top and bottom edges: no jump on the way in or out
    const fy = Math.min(smoothstep((y - (b.y0 - band)) / band), smoothstep(((b.y1 + band) - y) / band));
    if (fy <= 0) return T;
    const sd = Math.abs(rel.dot(b.side));
    const sec = this.shape && this.shape.prof ? profileAt(this.shape.prof, y) : null;
    const half = sec ? Math.max(sec.W, 0.45 * this.shape.sw) : b.half;
    const front = sec ? sec.F + 0.06 * this.shape.sw : 0.52 * (b.half / 0.62);
    const w = fy * (sd < half ? 1 : sd > half * 1.5 ? 0 : 1 - (sd - half) / (half * 0.5));
    const depth = rel.dot(b.fwd), min = front * w;
    if (w <= 0 || depth >= min) return T;
    return root.localToWorld(L.add(b.fwd.clone().multiplyScalar(min - depth)));
  }

  // Long hair and other spring-bone parts bump off the arms and hands instead of passing through them.
  addArmColliders() {
    const sb = this.vrm.springBoneManager;
    const h = this.vrm.humanoid;
    if (!sb || !sb.joints || !sb.joints.size || !this.armRest.Right) return;
    const sw = this.armRest.Right.sw;
    const colliders = [];
    for (const s0 of ["left", "right"]) {
      const up = h.getRawBoneNode(`${s0}UpperArm`), lo = h.getRawBoneNode(`${s0}LowerArm`), hand = h.getRawBoneNode(`${s0}Hand`);
      if (!up || !lo || !hand) continue;
      const seg = (from, to, r) => {
        const c = new VRMSpringBoneCollider(new VRMSpringBoneColliderShapeCapsule({ offset: new THREE.Vector3(), tail: to.position.clone(), radius: r }));
        from.add(c);
        colliders.push(c);
      };
      seg(up, lo, 0.17 * sw);
      seg(lo, hand, 0.15 * sw);
      const ball = new VRMSpringBoneCollider(new VRMSpringBoneColliderShapeSphere({ offset: new THREE.Vector3(), radius: 0.22 * sw }));
      hand.add(ball);
      colliders.push(ball);
    }
    const group = { colliders, name: "signbridge-arms" };
    sb.joints.forEach((j) => { j.colliderGroups = [...(j.colliderGroups || []), group]; });
    sb._isSortedJointsDirty = true;
  }

  // Rotate a bone so its rest direction points along `dir` (world), keeping the parent's twist.
  aim(node, restDir, parentRest, dir, ease) {
    const P = node.parent.getWorldQuaternion(new THREE.Quaternion());
    const cur = restDir.clone().applyQuaternion(parentRest.clone().invert()).applyQuaternion(P).normalize();
    const delta = new THREE.Quaternion().setFromUnitVectors(cur, dir.clone().normalize());
    node.quaternion.slerp(P.clone().invert().multiply(delta).multiply(P), ease);
  }

  // Two-bone IK: put the avatar's wrist where the person's wrist is (relative to the shoulders), elbow bent naturally.
  solveArms(ease) {
    const now = performance.now();
    if (this.twist) for (const s of Object.keys(this.twist)) if (!this.armTgt[s]) delete this.twist[s];
    for (const [side, tg] of Object.entries(this.armTgt)) {
      const r = this.armRest && this.armRest[side];
      if (!r) continue;
      if (!this.clip && now - tg.at > 600) { delete this.armTgt[side]; continue; }
      const S = r.up.getWorldPosition(new THREE.Vector3());
      const reach = r.L1 + r.L2;
      // person's arm length (in their shoulder widths) -> the avatar's arm length; running estimate, default 1.6
      this.reach = this.reach || {};
      if (tg.l) this.reach[side] = this.reach[side] ? this.reach[side] * 0.95 + tg.l * 0.05 : tg.l;
      const raw = V(tg.t).multiplyScalar(reach / (this.reach[side] || 1.6));
      let toT = this.keepOut(S.clone().add(raw)).sub(S); // never inside the chest
      const fw = this.frontDir();
      toT = this.noBehind(S, toT, fw, true); // never behind the back (depth from video is the least reliable axis)
      if (tg.free) toT.lerp(raw, tg.free);   // an arm being lowered ends exactly on the rest pose, which needs no guarding
      let d = toT.length();
      d = Math.min(Math.max(d, 0.25 * reach), 0.995 * reach);
      const u = toT.lengthSq() > 1e-10 ? toT.normalize() : new THREE.Vector3(0, -1, 0);
      const T = S.clone().add(u.clone().multiplyScalar(d));
      // which way the elbow points: the tracked elbow if seen, else down, slightly out and back (natural rest)
      let pole = tg.e ? V(tg.e) : new THREE.Vector3(0.35 * r.outward, -1, -0.25);
      if (fw) { const back = pole.dot(fw); if (back < 0) pole = pole.clone().addScaledVector(fw, -back); } // elbow never points backwards
      let v = pole.clone().sub(u.clone().multiplyScalar(pole.dot(u)));
      if (v.lengthSq() < 1e-8) v = new THREE.Vector3(0, -1, 0).sub(u.clone().multiplyScalar(-u.y));
      v.normalize();
      const a = (r.L1 * r.L1 - r.L2 * r.L2 + d * d) / (2 * d);
      const hgt = Math.sqrt(Math.max(0, r.L1 * r.L1 - a * a));
      const E = S.clone().add(u.clone().multiplyScalar(a)).add(v.multiplyScalar(hgt));
      this.aim(r.up, r.upDir, r.upParentRest, E.clone().sub(S), ease);
      const tw = (this.twist = this.twist || {});
      const ax = r.loDir.clone().applyQuaternion(r.loParentRest.clone().invert()).normalize();
      if (tw[side]) r.lo.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(ax, -tw[side].applied));
      this.aim(r.lo, r.loDir, r.loParentRest, T.clone().sub(E), ease);
      if (tw[side] && !this.handPts[side] && tg.roll === undefined && !tg.o) tw[side].want *= 0.9; // no tracked hand: untwist
      if (tg.roll !== undefined && !tg.o && tw[side] && !this.handPts[side]) tw[side].want += (tg.roll - tw[side].want) * 0.25; // authored palm turn
      const ang = tw[side] ? tw[side].want : 0;
      r.lo.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(ax, ang));
      tw[side] = { want: ang, applied: ang };
    }
  }

  // Palm direction and every finger joint straight from the tracked 3D hand (called every frame).
  solveHands(ease) {
    const now = performance.now();
    const tmp = new THREE.Quaternion(), P = new THREE.Quaternion();
    // a hand that is not tracked (any more) relaxes to its neutral shape instead of freezing in its last pose
    for (const [side, rest] of Object.entries(this.handRest || {})) {
      if (this.handPts[side]) continue;
      // authored hand direction (fingerspelling): fingers along o.f, palm facing o.p, in avatar space
      const o = this.armTgt[side] && this.armTgt[side].o;
      if (o) {
        const R = new THREE.Quaternion().setFromRotationMatrix(
          dirBasis(o.f, o.p).multiply(dirBasis([side === "Right" ? -1 : 1, 0, 0], [0, -1, 0]).transpose()));
        let want = R.multiply(rest.handRest);
        want = this.limitWrist(side, rest, want);
        this.updateTwist(side, rest, want);
        rest.hand.parent.getWorldQuaternion(P);
        rest.hand.quaternion.slerp(P.clone().invert().multiply(want), ease);
        for (const b of rest.bones) b.node.quaternion.slerp(this.target[b.name] || b.restQ, ease);
        continue;
      }
      // glide to the neutral pose (the REST pose's loose curl if it has one, else the model's own rest)
      rest.hand.quaternion.slerp(this.target[`${side.toLowerCase()}Hand`] || rest.restQ, ease * 0.5);
      for (const b of rest.bones) b.node.quaternion.slerp(this.target[b.name] || b.restQ, ease * 0.5);
    }
    for (const [side, data] of Object.entries(this.handPts)) {
      const rest = this.handRest && this.handRest[side];
      if (!rest) continue;
      if (!this.clip && now - data.at > 600) { delete this.handPts[side]; continue; } // hand gone: let go
      const h = data.pts;
      // 1. whole hand: rotation that turns the character's rest hand frame into the tracked one
      const obs = handBasis(pt(h, 0), pt(h, 5), pt(h, 9), pt(h, 17));
      const R = new THREE.Quaternion().setFromRotationMatrix(obs.clone().multiply(rest.basis.clone().transpose()));
      let want = R.clone().multiply(rest.handRest); // desired world rotation of the hand bone
      if (!this.noLimits?.wrist) want = this.limitWrist(side, rest, want);   // noLimits: evaluation switches only
      this.updateTwist(side, rest, want);
      rest.hand.parent.getWorldQuaternion(P);
      rest.hand.quaternion.slerp(P.clone().invert().multiply(want), ease);
      rest.hand.updateMatrixWorld(true);
      // 2. fingers: aim each bone along its tracked segment, inheriting the palm's orientation (no extra twist)
      for (const b of rest.bones) {
        const link = rest.chain.find((c) => c.name === b.name);
        const d = pt(h, link.c).sub(pt(h, link.a));
        if (d.lengthSq() < 1e-8) continue;
        d.normalize();
        b.node.parent.getWorldQuaternion(P);
        const cur = b.dir.clone().applyQuaternion(tmp.copy(b.parentRest).invert()).applyQuaternion(P);
        const delta = new THREE.Quaternion().setFromUnitVectors(cur.normalize(), d);
        let local = P.clone().invert().multiply(delta).multiply(P);
        // human joint ranges here too: tracked points can ask a finger to fold through the palm or bend backwards
        if (!this.noLimits?.finger) local = this.flip === -1 ? YFLIP.clone().multiply(limitFinger(YFLIP.clone().multiply(local).multiply(YFLIP), b.name)).multiply(YFLIP)
                                 : limitFinger(local, b.name);
        b.node.quaternion.slerp(local, ease);
        b.node.updateMatrixWorld(true);
      }
    }
  }

  // A real forearm turns (pronation/supination) to share the palm's roll; without it the wrist looks snapped.
  updateTwist(side, rest, want) {
    const r = this.armRest && this.armRest[side];
    const tw = this.twist && this.twist[side];
    if (!r || !tw) return;
    const ax = r.loDir.clone().applyQuaternion(r.loParentRest.clone().invert()).normalize();
    const lo = r.lo, Q = new THREE.Quaternion();
    lo.getWorldQuaternion(Q);
    Q.multiply(new THREE.Quaternion().setFromAxisAngle(ax, -tw.applied)); // forearm without its twist
    const restRel = r.loParentRest.clone().invert().multiply(rest.handRest);
    const rel = Q.invert().multiply(want).multiply(restRel.invert()); // hand roll relative to its rest, in forearm frame
    const v = new THREE.Vector3(rel.x, rel.y, rel.z);
    let t = 2 * Math.atan2(v.dot(ax), rel.w);
    if (t > Math.PI) t -= 2 * Math.PI; if (t < -Math.PI) t += 2 * Math.PI;
    const goal = Math.max(-1.1, Math.min(1.1, 0.65 * t));
    tw.want = tw.want + (goal - tw.want) * 0.25; // smooth
  }

  // Real wrists bend about 70-80 degrees at most. Tracking noise (and unusual camera angles) can ask for a hand that
  // is folded back onto the forearm; keep the hand within a human range around the forearm line.
  limitWrist(side, rest, want) {
    const MAX = 1.3; // rad (~75 deg) between forearm direction and hand direction: a real wrist bends that far
    const s0 = side.toLowerCase();
    const lo = this.vrm.humanoid.getNormalizedBoneNode(`${s0}LowerArm`);
    const mid = rest.bones.find((b) => b.name === `${s0}MiddleProximal`);
    if (!lo || !mid) return want;
    this.vrm.scene.updateMatrixWorld(true);
    const F = rest.hand.getWorldPosition(new THREE.Vector3()).sub(lo.getWorldPosition(new THREE.Vector3()));
    if (F.lengthSq() < 1e-10) return want;
    F.normalize();
    // the hand's own forward axis (wrist -> middle knuckle) in the rest pose, turned by the wanted rotation
    const H0 = mid.node.getWorldPosition(new THREE.Vector3()).sub(rest.hand.getWorldPosition(new THREE.Vector3())).normalize();
    const cur = rest.hand.getWorldQuaternion(new THREE.Quaternion());
    const H = H0.clone().applyQuaternion(want.clone().multiply(cur.clone().invert()));
    // the palm normal the wanted rotation gives (same palm-normal recipe as handBasis), then human wrist ranges
    const idx = rest.bones.find((b) => b.name === `${s0}IndexProximal`), lit = rest.bones.find((b) => b.name === `${s0}LittleProximal`);
    const W = rest.hand.getWorldPosition(new THREE.Vector3());
    if (idx && lit) {
      const N0 = idx.node.getWorldPosition(new THREE.Vector3()).sub(W).cross(lit.node.getWorldPosition(new THREE.Vector3()).sub(W));
      if (N0.lengthSq() > 1e-12) {
        const N = N0.normalize().applyQuaternion(want.clone().multiply(cur.clone().invert()));
        const H2 = clampWristDir(F, H, N);
        if (H2.distanceToSquared(H) < 1e-10) return want;
        return new THREE.Quaternion().setFromUnitVectors(H, H2).multiply(want);
      }
    }
    const ang = Math.acos(Math.max(-1, Math.min(1, F.dot(H))));
    if (ang <= MAX) return want;
    const axis = new THREE.Vector3().crossVectors(F, H);
    if (axis.lengthSq() < 1e-10) return want;
    axis.normalize();
    // rotate H back about the axis so the angle becomes MAX
    const fix = new THREE.Quaternion().setFromAxisAngle(axis, MAX - ang);
    return fix.multiply(want);
  }

  /** Play a recorded sign. Resolves when finished. */
  play(clip, speed = 1, lead = 0.3) {
    return new Promise((resolve) => {
      if (this.clip) {
        const c = this.clip;
        const i = Math.min(c.data.frames.length - 1, Math.max(0, Math.floor(c.t * (c.data.fps || 25))));
        this.lastEnd = c.data.frames[i] || this.lastEnd; // the pose we are leaving from
        c.resolve();
      }
      if (!clip || !clip.frames || !clip.frames.length) return resolve();
      this.restAt = 0;
      // Co-articulation: the journey between two signs lasts as long as the distance asks
      // for, and the travel time and the momentum-carrying blend are the SAME window, so the
      // hands arrive exactly as the sign begins instead of the blend eating its first frames.
      // Fingerspelling (lead = 0) keeps its own carefully paced timing and is left alone.
      if (lead > 0 && coarticulation()) {
        lead = this.transitionTime(clip.frames[0]);
        this.beginBlend(lead);
      } else if (coarticulation()) {
        // Fingerspelling: every letter is reached with a glide, long enough for how far the hand has to
        // travel. Without this the hand snapped from letter to letter - the jolt on Α -> Π.
        const fromRest = !Object.keys(this.armTgt || {}).length
          || (!!this.retreat && Object.keys(this.retreat).length > 0);
        const d = shapeChange(this.lastEnd, clip.frames[0]);
        this.beginBlend(fromRest ? 0.34 : 0.14 + 0.34 * Math.min(1, d / 0.45));
      }
      for (const side of clip.idle || []) this.releaseArm(side); // an arm this sign does not use hangs at rest
      this.clip = { data: clip, t: -lead * speed, lead, fromFrame: this.lastEnd, speed, resolve }; // negative time = travel to the first pose
    });
  }

  /** Seconds the hands should take to travel into the next sign. */
  transitionTime(nextFrame) {
    return transitionDuration(transitionNeed(this.lastEnd, nextFrame));
  }

  /**
   * Start an inertialized transition: remember the pose AND the motion of every bone right
   * now, so the next `dur` seconds can carry that momentum into whatever comes next instead
   * of stopping dead and cross-fading.
   */
  beginBlend(dur) {
    if (!this.vrm || !(dur > 0.02) || !this.bones.length) return;
    const src = new Map();
    for (const node of this.bones) {
      const prev = this.prevQ.get(node);
      src.set(node, { q: node.quaternion.clone(), v: qVelocity(prev, node.quaternion, this.prevDt || 1 / 60) });
    }
    this.blend = { t: 0, dur, tau: Math.max(0.06, dur * 0.45), src };
  }

  /** Non-manual markers for the sign being performed: { brow: -1..1, head: "shake"|... }. */
  setNonManual(nm) {
    const next = nm && (nm.brow || nm.head) ? { brow: nm.brow || 0, head: nm.head || null } : null;
    const same = !!next === !!this.nm && (!next || (next.brow === this.nm.brow && next.head === this.nm.head));
    if (!same) this.nmT = 0; // a new marker starts its movement from the beginning
    this.nm = next;
  }

  /**
   * Work out the eyebrows and the head offset for the marker being held.
   *
   * The offset is ABSOLUTE: a rotation measured from the pose the hands put the head in, not
   * something added to last frame's result. The first version multiplied it into the bone
   * every frame, and because the bone is only eased toward its target rather than rewritten,
   * a steady marker piled rotation on rotation until the head spun right round. Computing an
   * absolute target makes that impossible, and `headAngle` caps it as well.
   */
  updateNonManual(dt, ease) {
    const nm = this.nm;
    this.nmT = nm ? this.nmT + dt : 0;
    // Brows live apart from this.expr (which the face tracker owns) so a released marker
    // really is released instead of leaving the brows up for the rest of the session.
    this.nmFace = nm ? grammarChannels(nm) : null;     // grammar brows, layered over the sign's face (face.js)
    const want = nm && HEAD_MOVES[nm.head];
    if (want) this.headMove = want;
    this.headAmp = (this.headAmp || 0) + ((want ? 1 : 0) - (this.headAmp || 0)) * Math.min(1, ease * 1.6);
    const move = this.headMove;
    if (!move || this.headAmp < 0.004) {
      this.headQ = null;
      if (!want) this.headMove = null;
      return;
    }
    const ang = headAngle(move, this.nmT, this.headAmp);
    const axis = new THREE.Vector3(+(move.axis === "x"), +(move.axis === "y"), +(move.axis === "z"));
    this.headQ = {
      neck: new THREE.Quaternion().setFromAxisAngle(axis, ang * 0.6),
      head: new THREE.Quaternion().setFromAxisAngle(axis, ang * 0.4),
    };
  }

  stop() {
    if (this.clip) this.clip.resolve();
    this.clip = null;
    this.nm = null;
    this.relax();
    this.settleHair();
  }

  /** Put hair and clothing back at rest. Spring bones can be left swinging by a stall. */
  settleHair() {
    try { this.vrm && this.vrm.springBoneManager && this.vrm.springBoneManager.reset(); } catch { /* older VRM */ }
  }

  tick() {
    const now = performance.now();
    const dt = Math.min(0.1, (now - this.last) / 1000);
    this.last = now;
    if (this.clip) {
      const c = this.clip;
      c.t += dt * c.speed;
      const i = Math.max(0, Math.floor(c.t * (c.data.fps || 25)));
      if (i >= c.data.frames.length) {
        this.lastEnd = c.data.frames[c.data.frames.length - 1] || this.lastEnd;
        this.clip = null;
        this.restAt = this.spelling ? 0 : now + 260; // hold a moment, then glide back (a next sign cancels this)
        // Follow-through: a hand that was still moving on the last frame carries on a little and settles,
        // instead of freezing in mid-air (a next sign replaces this with its own transition).
        if (coarticulation()) this.beginBlend(0.2);
        c.resolve();
      } else if (c.t < 0 && c.lead > 0 && c.fromFrame && coarticulation()) {
        // SA9: during negative-time lead-in between signs, glide wrists along a C2 front-of-chest arc
        // instead of slamming armTgt instantly to frame 0 (never alters frames at t >= 0).
        const u = Math.min(1, Math.max(0, 1 + c.t / (c.lead * c.speed)));
        this.applyFrame(transitionWristArc(c.fromFrame, c.data.frames[0], u));
      } else {
        // Look-ahead: the bones follow their targets through an easing filter that trails by its time constant,
        // so a recorded clip is sampled that much ahead (Phase 3, Workstream E; measured in tools/eval).
        const fps = c.data.fps || 25, last = c.data.frames.length - 1;
        const ta = Math.min(last / fps, Math.max(0, c.t + (this.lookAhead ?? LOOK_AHEAD) * c.speed));
        const j = Math.min(last, Math.floor(ta * fps));
        this.applyFrame(blendFrames(c.data.frames[j], c.data.frames[Math.min(last, j + 1)], ta * fps - j));
      }
    }
    if (this.vrm) {
      const h = this.vrm.humanoid;
      this.undoContacts();
      if (this.restAt && !this.clip && now >= this.restAt) { this.restAt = 0; this.relax(); }
      // smooth, frame-rate independent; the way back to neutral is deliberately slow and gentle
      const ease = 1 - Math.pow(this.slowUntil && now < this.slowUntil ? 0.06 : (this.easeBase || (this.clip ? (this.clipEase ?? CLIP_EASE) : 0.0005)), dt);
      this.updateNonManual(dt, ease);
      for (const [bone, q] of Object.entries(this.target)) {
        const node = h.getNormalizedBoneNode(bone);
        if (!node) continue;
        const off = this.headQ && this.headQ[bone];
        node.quaternion.slerp(off ? q.clone().multiply(off) : q, ease);
      }
      // A marker can move the head even when nothing else is driving it.
      if (this.headQ) {
        for (const bone of ["neck", "head"]) {
          if (this.target[bone]) continue;
          const node = h.getNormalizedBoneNode(bone);
          if (node) node.quaternion.slerp(this.headQ[bone], ease);
        }
      }
      this.stepRetreat(dt);
      this.solveArms(ease);
      // fingers may follow a clip at their own pace (handEase: fraction of the gap left after one second)
      const hEase = this.clip && !this.easeBase && !(this.slowUntil && now < this.slowUntil) && (this.handEase ?? HAND_EASE) != null
        ? 1 - Math.pow(this.handEase ?? HAND_EASE, dt) : ease;
      this.solveHands(hEase);
      // Transitions, as a post-process: every bone starts the transition exactly where it was
      // and still moving the way it was, and arrives at the new sign with C2 quintic ease.
      if (this.blend) {
        const b = this.blend;
        b.t += dt;
        const w = smootherstep(b.t / b.dur);
        for (const [node, s0] of b.src) {
          node.quaternion.slerp(qExtrapolate(s0.q, s0.v, b.t, b.tau), 1 - w);
        }
        if (b.t >= b.dur) this.blend = null;
      }
      // Remember this frame BEFORE the contact correction, so transitions carry the motion, not the correction.
      for (const node of this.bones) {
        const prev = this.prevQ.get(node);
        if (prev) prev.copy(node.quaternion); else this.prevQ.set(node, node.quaternion.clone());
      }
      this.prevDt = dt;
      this.resolveContacts(dt);
      this.watchLapRest();
      // Idle micro-motion: breathing, subtle attentive head sway, and varied-interval blinking when idle.
      // Applied via delta-removal (want - prev) so nothing drifts; honours prefers-reduced-motion.
      this.idleT += dt;
      const reducedMotion = typeof window !== "undefined" && window.matchMedia
        ? window.matchMedia("(prefers-reduced-motion: reduce)").matches : false;
      const idleTarget = !this.clip && !this.nm && !reducedMotion ? 1 : 0;
      this.idleWeight = (this.idleWeight ?? 0) + (idleTarget - (this.idleWeight ?? 0)) * (1 - Math.exp(-dt / 0.35));
      const idle = idleMotion(this.idleT, { reducedMotion });
      // Face: the sign's own face, grammar brows on top, an idle blink when nothing else blinks (face.js).
      const want = composeFace({ lexical: this.faceRec, grammar: this.nmFace, blink: idle.blink });
      this.faceCur = easeChannels(this.faceCur, want, 1 - Math.exp(-dt / 0.06));
      const rig = this.faceRig || { mode: "presets" };
      this.faceOut = faceOutput(rig.mode, this.faceCur);
      const em = this.vrm.expressionManager;
      if (em) {
        for (const e of FACE_PRESETS) {
          const v = rig.mode === "presets" ? (this.faceOut[e] || 0) : 0;   // morph-driven faces leave the presets at rest
          const cur = em.getValue(e) ?? 0;
          if (cur || v) em.setValue(e, cur + (v - cur) * Math.min(1, ease * 3));
        }
      }
      const prevIdle = this.idleApplied || { spineX: 0, chestX: 0, shoulderZ: 0, headY: 0, headZ: 0 };
      const nextIdle = {
        spineX: idle.spineX * this.idleWeight,
        chestX: idle.chestX * this.idleWeight,
        shoulderZ: idle.shoulderZ * this.idleWeight,
        headY: idle.headY * this.idleWeight,
        headZ: idle.headZ * this.idleWeight,
      };
      const spine = h.getNormalizedBoneNode("spine");
      if (spine) spine.rotation.x += nextIdle.spineX - prevIdle.spineX;
      const chest = h.getNormalizedBoneNode("chest") || h.getNormalizedBoneNode("upperChest");
      if (chest) chest.rotation.x += nextIdle.chestX - prevIdle.chestX;
      const lSh = h.getNormalizedBoneNode("leftShoulder"), rSh = h.getNormalizedBoneNode("rightShoulder");
      if (lSh) lSh.rotation.z += (nextIdle.shoulderZ - prevIdle.shoulderZ) * this.flip;
      if (rSh) rSh.rotation.z -= (nextIdle.shoulderZ - prevIdle.shoulderZ) * this.flip;
      const headBone = h.getNormalizedBoneNode("head");
      if (headBone) {
        headBone.rotation.y += nextIdle.headY - prevIdle.headY;
        headBone.rotation.z += (nextIdle.headZ - prevIdle.headZ) * this.flip;
      }
      this.idleApplied = nextIdle;
      this.vrm.update(Math.min(dt, 1 / 30)); // a big step makes spring bones (hair, skirt) explode
      // morph-driven face (ARKit / VRoid): written after the expression manager has run, so it is what renders
      if (this.faceRig && this.faceRig.mode !== "presets" && this.faceOut) {
        for (const [name, w] of Object.entries(this.faceOut)) {
          for (const t of this.faceTargets.get(name.toLowerCase()) || []) t.mesh.morphTargetInfluences[t.index] = w;
        }
      }
      this.updateView(dt);
    }
    this.renderer.render(this.scene, this.camera);
  }
}

if (typeof window !== "undefined") {
  window.SignAvatar = SignAvatar;
  window.solveRig = solveRig;
  window.assignHands = assignHands;
  window.handShape = handShape;
}
