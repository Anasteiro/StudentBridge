// Tracking lab: compares hand trackers on the same video (or live camera) so you can pick the best one with evidence.
//   red = MediaPipe alone, blue = RTMPose alone, green = the fused result the app uses.
import { FilesetResolver } from "@mediapipe/tasks-vision";
import { createHandTracker } from "./handtrack.js";
import { mountPhoneCamera } from "./phonecam.js";

const $ = (id) => document.getElementById(id);
const CONN = [[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],[13,17],[17,18],[18,19],[19,20],[0,17]];
const TIPS = [4, 8, 12, 16, 20];
const LAYERS = { mp: "#ff5d5d", rtm: "#4da3ff", fused: "#3fb68b" };

let tracker, looping = false, lastTs = 0;
let stats;
const resetStats = () => (stats = { frames: 0, mp: 0, rtm: 0, fused: 0, scoreSum: 0, scoreN: 0, disSum: 0, disN: 0, ms: 0, jit: { mp: [0, 0], rtm: [0, 0], fused: [0, 0] }, prev: {} });
resetStats();

async function ensureTracker() {
  if (tracker) return;
  $("status").textContent = "Φόρτωση μοντέλων…";
  const files = await FilesetResolver.forVisionTasks("/web/vendor/mediapipe-wasm");
  tracker = await createHandTracker(files, { numHands: 1, mode: "fused", onStatus: (m) => ($("status").textContent = m) });
  $("backend").textContent = tracker.rtm
    ? `RTMPose τρέχει στο: ${tracker.rtm.backend}`
    : "RTMPose ΔΕΝ είναι διαθέσιμο (μοντέλο δεν κατέβηκε). Συγκρίνεται μόνο το MediaPipe.";
}

function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }

function track(name, lm, size) {
  if (!lm) { stats.prev[name] = null; return; }
  stats[name]++;
  const p = stats.prev[name];
  if (p) {
    let d = 0;
    for (const t of TIPS) d += dist(lm[t], p[t]);
    stats.jit[name][0] += d / TIPS.length / (size || 1);
    stats.jit[name][1]++;
  }
  stats.prev[name] = lm;
}

function draw(parts, v) {
  const c = $("overlay");
  c.width = v.videoWidth;
  c.height = v.videoHeight;
  const ctx = c.getContext("2d");
  ctx.clearRect(0, 0, c.width, c.height);
  const part = parts[0];
  if (!part) return;
  for (const [key, col] of Object.entries(LAYERS)) {
    const lm = key === "rtm" ? part.rtm && part.rtm.lm : part[key];
    if (!lm || !$("show_" + key).checked) continue;
    ctx.strokeStyle = col;
    ctx.fillStyle = col;
    ctx.lineWidth = key === "fused" ? 4 : 2;
    for (const [a, b] of CONN) {
      ctx.beginPath();
      ctx.moveTo(lm[a].x * c.width, lm[a].y * c.height);
      ctx.lineTo(lm[b].x * c.width, lm[b].y * c.height);
      ctx.stroke();
    }
    for (const p of lm) { ctx.beginPath(); ctx.arc(p.x * c.width, p.y * c.height, key === "fused" ? 4 : 3, 0, 7); ctx.fill(); }
  }
}

function render() {
  const n = Math.max(1, stats.frames), pct = (x) => `${Math.round((100 * x) / n)}%`;
  const jit = (k) => (stats.jit[k][1] ? (stats.jit[k][0] / stats.jit[k][1]).toFixed(3) : "–");
  $("stats").innerHTML =
    `<tr><th></th><th style="color:${LAYERS.mp}">MediaPipe</th><th style="color:${LAYERS.rtm}">RTMPose</th><th style="color:${LAYERS.fused}">Σύνθεση</th></tr>` +
    `<tr><td>Καρέ με χέρι</td><td>${pct(stats.mp)}</td><td>${pct(stats.rtm)}</td><td>${pct(stats.fused)}</td></tr>` +
    `<tr><td>Τρέμουλο δακτύλων (μικρότερο = καλύτερο)</td><td>${jit("mp")}</td><td>${jit("rtm")}</td><td>${jit("fused")}</td></tr>`;
  const sc = stats.scoreN ? (stats.scoreSum / stats.scoreN).toFixed(2) : "–";
  const dis = stats.disN ? (100 * stats.disSum / stats.disN).toFixed(1) : "–";
  $("extra").textContent = `Καρέ: ${stats.frames} · μέση βεβαιότητα RTMPose: ${sc} · μέση απόκλιση MediaPipe↔RTMPose: ${dis}% του χεριού · ${stats.ms ? Math.round(stats.ms) : "–"} ms/καρέ`;
  const mean = (k) => (stats.jit[k][1] ? stats.jit[k][0] / stats.jit[k][1] : 0);
  const jm = mean("mp"), jr = mean("rtm");
  let v = "Τρέξε ένα βίντεο ή την κάμερα με το χέρι σου να κάνει νοήματα για μερικά δευτερόλεπτα.";
  if (stats.frames > 40) {
    const dm = stats.mp / n, dr = stats.rtm / n;
    if (!tracker.rtm) v = "Μόνο το MediaPipe τρέχει. Περίμενε να κατέβει το μοντέλο ή δες την οδηγία στο README.";
    else if (dr > dm + 0.05) v = "Το RTMPose βρίσκει το χέρι πιο συχνά: η «Σύνθεση» (προεπιλογή) ή το «RTMPose» αξίζουν.";
    else if (jm && jr && jr < 0.8 * jm) v = "Το RTMPose τρέμει λιγότερο από το MediaPipe: δοκίμασε «Σύνθεση» ή «RTMPose».";
    else v = "Δεν φαίνεται μεγάλη διαφορά σε αυτό το βίντεο. Κοίτα τα χρώματα στην εικόνα: ποιο ακολουθεί τα δάχτυλα πιο σωστά;";
  }
  $("verdict").textContent = v;
}

async function loop() {
  if (looping) return;
  looping = true;
  const v = $("cam");
  const step = async () => {
    if (!v.videoWidth || v.paused && !v.srcObject) { v.requestVideoFrameCallback(step); return; }
    const t0 = performance.now();
    try {
      const ts = Math.max(lastTs + 1, performance.now());
      lastTs = ts;
      const res = await tracker.detect(v, ts);
      const part = res.parts[0];
      stats.frames++;
      if (part) {
        const b = part.mp, size = Math.hypot(b[0].x - b[9].x, b[0].y - b[9].y) || 1;
        track("mp", part.mp, size);
        track("rtm", part.rtm && part.rtm.lm, size);
        track("fused", part.fused, size);
        if (part.rtm) {
          stats.scoreSum += part.rtm.score; stats.scoreN++;
          let d = 0;
          for (let i = 0; i < 21; i++) d += dist(part.mp[i], part.rtm.lm[i]);
          stats.disSum += d / 21 / size; stats.disN++;
        }
      } else { track("mp", null); track("rtm", null); track("fused", null); }
      draw(res.parts, v);
      stats.ms = stats.ms ? stats.ms * 0.9 + (performance.now() - t0) * 0.1 : performance.now() - t0;
      if (stats.frames % 5 === 0) render();
    } catch (e) {
      $("status").textContent = `Σφάλμα: ${e.message}`;
    }
    v.requestVideoFrameCallback(step);
  };
  v.requestVideoFrameCallback(step);
}

async function useSource(setup) {
  await ensureTracker();
  resetStats();
  const v = $("cam");
  setup(v);
  await v.play().catch(() => {});
  $("status").textContent = "Τρέχει η σύγκριση…";
  loop();
}

$("file").onchange = () => {
  const f = $("file").files[0];
  if (!f) return;
  useSource((v) => { v.srcObject = null; v.src = URL.createObjectURL(f); v.loop = true; v.muted = true; }).catch((e) => ($("status").textContent = `Σφάλμα: ${e.message}`));
};
$("camBtn").onclick = async () => {
  try {
    const s = await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false });
    await useSource((v) => { v.src = ""; v.srcObject = s; });
  } catch (e) { $("status").textContent = `Κάμερα: ${e.message}`; }
};
mountPhoneCamera($("phoneHost"), { onStream: (s) => useSource((v) => { v.src = ""; v.srcObject = s; }).catch((e) => ($("status").textContent = `Σφάλμα: ${e.message}`)) });
$("reset").onclick = () => { resetStats(); render(); };

const modeSel = $("mode");
modeSel.value = (() => { try { return localStorage.getItem("sb_tracker") || "fused"; } catch { return "fused"; } })();
modeSel.onchange = () => {
  try { localStorage.setItem("sb_tracker", modeSel.value); } catch {}
  $("saved").textContent = "Αποθηκεύτηκε. Ισχύει μόλις ανοίξεις ξανά τις άλλες σελίδες.";
};
render();
