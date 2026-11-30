// Sign recorder: webcam or sign videos -> MediaPipe tracking -> rig clip for the avatar.
// MediaPipe Tasks Vision (Apache-2.0) + our avatar engine (Kalidokit, three-vrm: MIT).
import { FilesetResolver, PoseLandmarker, FaceLandmarker } from "@mediapipe/tasks-vision";
import { createHandTracker } from "./handtrack.js";
import { SignAvatar, solveRig, assignHands } from "./avatar.js";
import { mountPhoneCamera } from "./phonecam.js";

const MODELS = "https://storage.googleapis.com/mediapipe-models";
const $ = (id) => document.getElementById(id);
const FPS = 25;
const BATCH = false; // live camera: tracked + smoothed. Video files switch to per-frame detection below.

let pose, hands, face, avatar;
let lastTs = 0;
const work = document.createElement("canvas");
const wctx = work.getContext("2d", { willReadFrequently: true });
let recording = null; // { frames: [], times: [] }
let lastClip = null;
let liveOn = false;

const log = (m) => {
  const li = document.createElement("li");
  li.textContent = m;
  $("log").prepend(li);
};
const status = (m) => ($("status").textContent = m);

async function init() {
  status("Φόρτωση μοντέλων ανίχνευσης… (την πρώτη φορά χρειάζεται internet)");
  const files = await FilesetResolver.forVisionTasks("/web/vendor/mediapipe-wasm");
  const base = { runningMode: "VIDEO" };
  const mk = async (Cls, path, extra) => {
    try {
      return await Cls.createFromOptions(files, { baseOptions: { modelAssetPath: path, delegate: "GPU" }, ...base, ...extra });
    } catch {
      return await Cls.createFromOptions(files, { baseOptions: { modelAssetPath: path, delegate: "CPU" }, ...base, ...extra });
    }
  };
  [pose, hands, face] = await Promise.all([
    mk(PoseLandmarker, `${MODELS}/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task`, { numPoses: 1 }),
    createHandTracker(files, { numHands: 2, batch: BATCH, onStatus: status }),
    mk(FaceLandmarker, `${MODELS}/face_landmarker/face_landmarker/float16/latest/face_landmarker.task`, { numFaces: 1 }),
  ]);
  avatar = new SignAvatar($("avatar"));
  await avatar.load($("character").value);
  status("Έτοιμο.");
}

// Track one frame. Frames are mirrored first (unless "mirror" is ticked) so the avatar
// signs with the same hand as the person in the video.
async function track(source, w, h, ts) {
  work.width = w;
  work.height = h;
  wctx.save();
  if (!$("mirror").checked) {
    wctx.translate(w, 0);
    wctx.scale(-1, 1);
  }
  wctx.drawImage(source, 0, 0, w, h);
  wctx.restore();
  ts = Math.max(lastTs + 1, Math.round(ts));
  lastTs = ts;
  const p = pose.detectForVideo(work, ts);
  const hd = await hands.detect(work, ts);
  const fc = face.detectForVideo(work, ts);
  const poseLm = p.landmarks[0] || null;
  const { leftHand, rightHand } = assignHands(poseLm, hd.landmarks || []);
  const frame = solveRig(
    { pose: poseLm, poseWorld: p.worldLandmarks[0] || null, leftHand, rightHand, face: fc.faceLandmarks[0] || null, mirrored: !$("mirror").checked },
    { width: w, height: h }
  );
  return { frame, handCount: (hd.landmarks || []).length, hasPose: !!poseLm };
}

// Cut the still parts at the start and end (no hands visible).
function trim(frames, flags) {
  let a = flags.findIndex(Boolean), b = flags.length - 1 - [...flags].reverse().findIndex(Boolean);
  if (a === -1) return frames;
  a = Math.max(0, a - 3);
  b = Math.min(frames.length - 1, b + 3);
  return frames.slice(a, b + 1);
}

function resample(frames, times) {
  if (frames.length < 2) return frames;
  const out = [];
  const end = times[times.length - 1];
  for (let t = times[0], i = 0; t <= end; t += 1000 / FPS) {
    while (i < times.length - 1 && times[i + 1] <= t) i++;
    out.push(frames[i]);
  }
  return out;
}

async function save(id, frames, source) {
  const clip = { id, fps: FPS, frames, source, created: new Date().toISOString() };
  const r = await fetch(`/api/poses/${encodeURIComponent(id)}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(clip),
  });
  if (!r.ok) throw new Error((await r.json()).detail || r.statusText);
  // The server saves any id, but only ids in the vocabulary are ever played. A file processed under
  // its own name ("Kanw.webm" -> "Kanw") used to be saved silently where nothing could reach it.
  const res = await r.json().catch(() => ({}));
  clip.inLibrary = res.in_library !== false;
  clip.status = res.status;
  clip.version = res.version;
  return clip;
}

// ---------- webcam ----------
async function startCamera(given) {
  const stream = given || await navigator.mediaDevices.getUserMedia({ video: { width: 960, height: 540 }, audio: false });
  const v = $("cam");
  const old = v.srcObject;
  v.srcObject = stream;
  if (old && old !== stream) old.getTracks().forEach((t) => t.stop());
  await v.play().catch(() => {});
  if (liveOn) return status("Η κάμερα άλλαξε. Ο χαρακτήρας σε ακολουθεί.");
  liveOn = true;
  const loop = async () => {
    if (!liveOn) return;
    if (v.readyState >= 2) {
      try {
        const now = performance.now();
        const { frame, handCount, hasPose } = await track(v, v.videoWidth, v.videoHeight, now);
        if (!avatar.clip) avatar.applyFrame(frame);
        $("seen").textContent = `${hasPose ? "σώμα ✓" : "σώμα ✗"} · χέρια: ${handCount}`;
        if (recording) {
          recording.frames.push(frame);
          recording.times.push(now);
          recording.flags.push(handCount > 0);
        }
      } catch (e) {
        status(`Σφάλμα ανίχνευσης: ${e.message}`);
      }
    }
    v.requestVideoFrameCallback(loop);
  };
  v.requestVideoFrameCallback(loop);
  $("rec").disabled = false;
  status("Η κάμερα είναι ανοιχτή. Ο χαρακτήρας σε ακολουθεί.");
}

async function toggleRecord() {
  if (!recording) {
    for (const n of [3, 2, 1]) {
      $("rec").textContent = `${n}…`;
      await new Promise((r) => setTimeout(r, 700));
    }
    recording = { frames: [], times: [], flags: [] };
    $("rec").textContent = "■ Τέλος εγγραφής";
    $("rec").classList.add("on");
    return;
  }
  const r = recording;
  recording = null;
  $("rec").textContent = "● Εγγραφή νοήματος";
  $("rec").classList.remove("on");
  const frames = trim(resample(r.frames, r.times), resample(r.flags, r.times));
  lastClip = { id: $("signId").value.trim(), fps: FPS, frames };
  $("save").disabled = $("replay").disabled = !frames.length;
  status(`Εγγράφηκαν ${frames.length} καρέ (${(frames.length / FPS).toFixed(1)} δευτ.). Δες το «Επανάληψη» και πάτα «Αποθήκευση».`);
}

// ---------- sign videos (batch) ----------
async function processFiles(fileList) {
  hands.batch = true; // files are read frame by frame: detect each frame on its own
  try {
    await processFilesInner(fileList);
  } finally {
    hands.batch = false;
  }
}

async function processFilesInner(fileList) {
  for (const file of fileList) {
    const id = file.name.replace(/\.[^.]+$/, "");
    status(`Επεξεργασία ${file.name}…`);
    const v = document.createElement("video");
    v.muted = true;
    v.src = URL.createObjectURL(file);
    await new Promise((r, j) => { v.onloadeddata = r; v.onerror = () => j(new Error("cannot read video")); });
    $("cam").srcObject = null;
    const frames = [], flags = [];
    for (let t = 0; t < v.duration; t += 1 / FPS) {
      v.currentTime = t;
      await new Promise((r) => (v.onseeked = r));
      const { frame, handCount } = await track(v, v.videoWidth, v.videoHeight, lastTs + 1000 / FPS);
      frames.push(frame);
      flags.push(handCount > 0);
      avatar.applyFrame(frame);
    }
    URL.revokeObjectURL(v.src);
    const clip = trim(frames, flags);
    try {
      const saved = await save(id, clip, file.name);
      log(saved.inLibrary
        ? (saved.status === "pending"
          ? `✓ ${id}: ${clip.length} καρέ — νέα έκδοση v${saved.version}, ΕΚΚΡΕΜΕΙ: δεν παίζει μέχρι να την εγκρίνεις στη σελίδα /review`
          : `✓ ${id}: ${clip.length} καρέ`)
        : `⚠ ${id}: αποθηκεύτηκε, αλλά κανένα νόημα του λεξιλογίου δεν έχει id «${id}», οπότε ΔΕΝ θα παίζει. ` +
          `Μετονόμασε το αρχείο στο id του νοήματος (π.χ. do.webm) ή πέρασέ το από τον feeder.`);
    } catch (e) {
      log(`✗ ${id}: ${e.message}`);
    }
  }
  status("Η επεξεργασία των αρχείων ολοκληρώθηκε.");
}

// ---------- UI ----------
async function fillLists() {
  const signs = await (await fetch("/api/signs")).json();
  $("signList").replaceChildren(
    ...signs.map((s) => Object.assign(document.createElement("option"), { value: s.id, label: `${s.gloss}${s.pose ? " ✓" : ""}` }))
  );
  const avatars = await (await fetch("/api/avatars")).json();
  $("character").replaceChildren(...avatars.map((a) => Object.assign(document.createElement("option"), { value: a.url, textContent: a.name })));
}

mountPhoneCamera($("phoneHost"), {
  onStream: (s) => startCamera(s).catch((e) => status(`Κάμερα: ${e.message}`)),
});
$("camBtn").onclick = () => startCamera().catch((e) => status(`Κάμερα: ${e.message}`));
$("rec").onclick = toggleRecord;
$("replay").onclick = () => lastClip && avatar.play(lastClip);
$("save").onclick = async () => {
  const id = $("signId").value.trim();
  if (!id) return status("Γράψε πρώτα το αναγνωριστικό του νοήματος (π.χ. exercise ή letter-alpha).");
  try {
    const saved = await save(id, lastClip.frames, "webcam");
    const wait = saved.status === "pending" ? ` ως έκδοση v${saved.version} — εκκρεμεί έγκριση στη σελίδα /review` : "";
    log(`✓ αποθηκεύτηκε: ${id}${wait}`);
    status(`Αποθηκεύτηκε το «${id}»${wait}.`);
    fillLists();
  } catch (e) {
    status(`Σφάλμα: ${e.message}`);
  }
};
$("files").onchange = () => processFiles([...$("files").files]);
$("character").onchange = () => avatar.load($("character").value);

fillLists().then(init).catch((e) => status(`Σφάλμα: ${e.message}`));
