// Sign -> text: recognise Greek fingerspelling from the webcam and build words.
// Hand tracking: MediaPipe Tasks Vision (Apache-2.0). Letter model: Signo (MIT), see gsl.js.
import { FilesetResolver } from "@mediapipe/tasks-vision";
import { createHandTracker } from "./handtrack.js";
import { GslClassifier } from "./gsl.js";
import { SignAvatar } from "./avatar.js";
import { mountPhoneCamera } from "./phonecam.js";

const $ = (id) => document.getElementById(id);
const HOLD_FRAMES = 12; // same letter this many frames in a row -> typed
const MIN_CONF = 0.5;
const GAP_MS = 1500; // no hand for this long -> space

let hands, clf, avatar;
let text = "";
let streak = { letter: null, n: 0, typed: false };
let lastHandAt = 0;
let lastTs = 0;

const CONNECTIONS = [[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],[13,17],[17,18],[18,19],[19,20],[0,17]];

function render() {
  $("text").textContent = text || "…";
}

function draw(lm) {
  const c = $("overlay"), v = $("cam");
  c.width = v.videoWidth;
  c.height = v.videoHeight;
  const ctx = c.getContext("2d");
  ctx.clearRect(0, 0, c.width, c.height);
  if (!lm) return;
  ctx.lineWidth = 4;
  ctx.strokeStyle = "#3fb68b";
  for (const [a, b] of CONNECTIONS) {
    ctx.beginPath();
    ctx.moveTo(lm[a].x * c.width, lm[a].y * c.height);
    ctx.lineTo(lm[b].x * c.width, lm[b].y * c.height);
    ctx.stroke();
  }
  ctx.fillStyle = "#e0a82e";
  for (const p of lm) {
    ctx.beginPath();
    ctx.arc(p.x * c.width, p.y * c.height, 5, 0, 7);
    ctx.fill();
  }
}

function onFrame(lm) {
  const now = performance.now();
  if (!lm) {
    $("letter").textContent = "–";
    $("conf").textContent = "Δείξε το χέρι σου στην κάμερα";
    if (lastHandAt && now - lastHandAt > GAP_MS && text && !text.endsWith(" ")) {
      text += " ";
      render();
    }
    streak = { letter: null, n: 0, typed: false };
    clf.reset();
    return;
  }
  lastHandAt = now;
  // Signo's model was trained on mirrored right hands: mirror x for the right hand.
  const right = $("hand").value === "right";
  const pts = lm.map((p) => ({ x: right ? 1 - p.x : p.x, y: p.y, z: p.z || 0 }));
  const r = clf.predict(pts);
  if (!r) return;
  $("letter").textContent = r.letter;
  $("conf").textContent = `${Math.round(r.confidence * 100)}% · επίσης: ${r.top.slice(1).map((t) => t.letter).join(", ")}`;
  if (r.letter === streak.letter) streak.n++;
  else streak = { letter: r.letter, n: 1, typed: false };
  $("hold").style.width = `${Math.min(100, (100 * streak.n) / HOLD_FRAMES)}%`;
  if (!streak.typed && streak.n >= HOLD_FRAMES && r.confidence >= MIN_CONF) {
    text += r.letter;
    streak.typed = true; // change the handshape (or lower the hand) to type the next letter
    render();
  }
}

let looping = false;
let frames = 0, fpsAt = performance.now(), fps = 0;

// Small line under the camera: picture size, speed and hand size, so you can see WHY tracking is poor.
function diag(v) {
  frames++;
  const t = performance.now();
  if (t - fpsAt < 1000) return;
  fps = Math.round((frames * 1000) / (t - fpsAt));
  frames = 0;
  fpsAt = t;
  let el = $("diag");
  if (!el) {
    el = document.createElement("div");
    el.id = "diag";
    el.className = "hint";
    $("overlay").parentElement.after(el);
  }
  const size = Math.round(hands.info.handSize * 100);
  const tip = !lastHandAt || performance.now() - lastHandAt > 1000 ? "" : size < 25 ? " · Το χέρι είναι μικρό: πλησίασε το κινητό ή το χέρι." : size > 90 ? " · Το χέρι είναι πολύ κοντά: απομακρύνσου λίγο." : " · Μέγεθος χεριού ΟΚ.";
  el.textContent = `Εικόνα ${v.videoWidth}×${v.videoHeight} · ${fps} καρέ/δευτ. · χέρι ${size}% του ύψους${hands.info.zoomed ? " (ζουμ)" : ""} · ανίχνευση: ${hands.rtm ? "MediaPipe + RTMPose στο " + hands.info.backend : "MediaPipe μόνο"}${tip}`;
}

// Shows a camera stream (webcam or phone) and, once the hand model is loaded, tracks it.
async function useStream(stream) {
  const v = $("cam");
  const old = v.srcObject;
  v.srcObject = stream;
  if (old && old !== stream) old.getTracks().forEach((t) => t.stop());
  await v.play().catch(() => {});
  if (!hands) {
    $("status").textContent = "Φόρτωση μοντέλων…";
    const files = await FilesetResolver.forVisionTasks("/web/vendor/mediapipe-wasm");
    hands = await createHandTracker(files, { numHands: 1, onStatus: (m) => ($("status").textContent = m) });
    clf = new GslClassifier(await (await fetch("/web/vendor/signo/gsl_model.json")).json());
  }
  $("status").textContent = "Κράτα κάθε γράμμα σταθερό για λίγο. Κατέβασε το χέρι για κενό.";
  if (looping) return;
  looping = true;
  const loop = async () => {
    const ts = Math.max(lastTs + 1, performance.now());
    lastTs = ts;
    if (v.videoWidth) {
      try {
        const res = await hands.detect(v, ts);
        const lm = res.landmarks && res.landmarks[0];
        draw(lm);
        onFrame(lm || null);
        diag(v);
      } catch (e) {
        $("status").textContent = `Σφάλμα ανίχνευσης: ${e.message}`;
      }
    }
    v.requestVideoFrameCallback(loop);
  };
  v.requestVideoFrameCallback(loop);
}

async function start() {
  $("start").disabled = true;
  await useStream(await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30 } }, audio: false }));
}

async function signBack() {
  const word = text.trim();
  if (!word) return;
  if (!avatar) {
    avatar = new SignAvatar($("avatar"));
    const list = await (await fetch("/api/avatars")).json();
    await avatar.load(list[0].url);
  }
  const { tokens } = await (await fetch("/api/match", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: word }),
  })).json();
  for (const t of tokens) {
    const steps = t.type === "sign" ? [t.pose] : t.letters.map((l) => l.pose);
    for (const p of steps) {
      if (!p) continue;
      const clip = await (await fetch(p)).json();
      await avatar.play(clip, 1.2);
    }
  }
  avatar.rest();
}

function speak() {
  const u = new SpeechSynthesisUtterance(text.trim().toLowerCase());
  u.lang = "el-GR";
  speechSynthesis.speak(u);
}

mountPhoneCamera($("phoneHost"), {
  onStream: (s) => { $("start").disabled = true; useStream(s).catch((e) => ($("status").textContent = `Σφάλμα: ${e.message}`)); },
});
$("start").onclick = () => start().catch((e) => ($("status").textContent = `Σφάλμα: ${e.message}`));
$("space").onclick = () => { text += " "; render(); };
$("back").onclick = () => { text = text.slice(0, -1); render(); };
$("clear").onclick = () => { text = ""; render(); };
$("speak").onclick = speak;
$("signBack").onclick = () => signBack().catch((e) => ($("status").textContent = `Σφάλμα: ${e.message}`));
render();
