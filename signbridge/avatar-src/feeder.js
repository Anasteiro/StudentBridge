// Sign-data feeder page: sign videos in a folder on this PC -> MediaPipe tracking -> takes sent to the server.
// The server then keeps the best take of each sign (feeder.py). Nothing leaves this PC.
import { FilesetResolver, PoseLandmarker, FaceLandmarker } from "@mediapipe/tasks-vision";
import { createHandTracker } from "./handtrack.js";
import { SignAvatar, solveRig, assignHands } from "./avatar.js";
import { Rtmw } from "./rtmw.js";
import { keepAlive } from "./keepalive.js";
import { personBox, combine, handHints, assignByLabel } from "./rtmw_core.js";
import { Wilor } from "./wilor.js";

const MODELS = "https://storage.googleapis.com/mediapipe-models";
const $ = (id) => document.getElementById(id);
const FPS = 25;
const BATCH = true; // seeked video frames: detect each frame on its own (no live tracking, no smoothing; the server smooths)

let pose, hands, face, avatar;
let rtmw = null, rtmwTried = false;
let wilor = null; // WiLoR 3D hands (optional, installed with wilor_setup.bat)
// Stored with every take, so takes made with an older method can be re-done later.
export const trackerName = () => `${wilor ? "wilor+" : ""}${rtmw ? "rtmw-x" : "mediapipe"}`;
let wilorInstalled = false; // asked from the server when the page opens
// What the ticked boxes will give once the models are loaded (used when scanning, before anything is loaded).
const wantedTracker = () => `${$("wilor").checked && wilorInstalled ? "wilor+" : ""}${$("rtmw").checked ? "rtmw-x" : "mediapipe"}`;
// per video: the last place each hand was seen (for bridging short MediaPipe drop-outs) and counters
let mem = { Left: null, Right: null }, stats = null;
let lastTs = 0;
let scanData = null;
let running = false;
const work = document.createElement("canvas");
const wctx = work.getContext("2d", { willReadFrequently: true });

const status = (m) => ($("status").textContent = m);
const log = (m) => {
  const li = document.createElement("li");
  li.textContent = m;
  $("log").prepend(li);
  while ($("log").children.length > 200) $("log").lastChild.remove();
};
const api = async (url, opts) => {
  const r = await fetch(url, opts);
  if (!r.ok) {
    let d = r.statusText;
    try { d = (await r.json()).detail || d; } catch {}
    throw new Error(d);
  }
  return r.json();
};

async function initModels() {
  if (pose) return;
  status("Φόρτωση μοντέλων ανίχνευσης… (την πρώτη φορά χρειάζεται internet)");
  const files = await FilesetResolver.forVisionTasks("/web/vendor/mediapipe-wasm");
  const mk = async (Cls, path, extra) => {
    const opts = (delegate) => ({ baseOptions: { modelAssetPath: path, delegate }, runningMode: "VIDEO", ...extra });
    try { return await Cls.createFromOptions(files, opts("GPU")); } catch { return await Cls.createFromOptions(files, opts("CPU")); }
  };
  [pose, hands, face] = await Promise.all([
    mk(PoseLandmarker, `${MODELS}/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task`, { numPoses: 1 }),
    createHandTracker(files, { numHands: 2, batch: BATCH, onStatus: status }),
    mk(FaceLandmarker, `${MODELS}/face_landmarker/face_landmarker/float16/latest/face_landmarker.task`, { numFaces: 1 }),
  ]);
}

async function initRtmw() {
  if (!$("rtmw").checked) { rtmw = null; return; }
  if (rtmw || rtmwTried) return;
  rtmwTried = true;
  try {
    const head = await fetch("/models/rtmw_x.onnx", { method: "HEAD" });
    if (!head.ok) {
      const st = await api("/api/models").catch(() => ({}));
      $("rtmwInfo").textContent = st.wholebody === "downloading" ? "Το RTMW-x κατεβαίνει ακόμα (δες το μαύρο παράθυρο του server) — συνεχίζω χωρίς αυτό." : "Το RTMW-x δεν βρέθηκε — συνεχίζω χωρίς αυτό.";
      rtmwTried = false; // try again on the next start
      return;
    }
    rtmw = await Rtmw.load("/models/rtmw_x.onnx", { onStatus: status });
    $("rtmwInfo").textContent = `RTMW-x: ${rtmw.backend}`;
  } catch (e) {
    $("rtmwInfo").textContent = `RTMW-x δεν ξεκίνησε: ${e.message}`;
  }
}



async function initWilor() {
  if (!$("wilor").checked) { wilor = null; return; }
  if (wilor) { wilor.fails = 0; return; }
  try {
    wilor = await Wilor.connect({ onStatus: status });
    $("wilorInfo").textContent = wilor ? `WiLoR: ${wilor.device}` : "WiLoR: δεν είναι εγκατεστημένο (τρέξε μία φορά το wilor_setup.bat στον φάκελο server)";
  } catch (e) {
    wilor = null;
    $("wilorInfo").textContent = `WiLoR δεν ξεκίνησε: ${e.message}`;
  }
}

// Same tracking as the recorder: frames are mirrored first (unless "mirror" is ticked).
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
  const fc = face.detectForVideo(work, ts);
  let poseLm = p.landmarks[0] || null;
  const res = rtmw ? await rtmw.detect(work, personBox(poseLm, w, h)) : null;
  // Hands: WiLoR's 3D hand model when it is installed (sides hinted by the whole-body model), else MediaPipe.
  let found = [];
  if (wilor && wilor.fails < 5) {
    try {
      found = await wilor.detect(work, res ? handHints(res, w, h) : []);
      wilor.fails = 0;
      if (found.length) stats.wilor++;
    } catch (e) {
      if (++wilor.fails === 5) log(`⚠ Το WiLoR σταμάτησε να απαντά (${e.message}) — συνεχίζω με MediaPipe.`);
    }
  }
  if (!found.length) found = (await hands.detect(work, ts)).landmarks || [];
  // sides: WiLoR's labels when it has them, else the old rule (nearest pose wrist); RTMW has the last word below
  let { leftHand, rightHand } = assignByLabel(found, assignHands(poseLm, found));
  const poseRawFeeder = poseLm;
  if (res) {
    ({ leftHand, rightHand, poseLm } = combine({ res, w, h, poseLm, mpHands: found, leftHand, rightHand, mem, stats }));
  } else {
    for (const [side, hand] of [["Right", rightHand], ["Left", leftHand]]) if (hand) mem[side] = { lm: hand, age: 0 };
  }
  const frame = solveRig(
    { pose: poseLm, poseWorld: p.worldLandmarks[0] || null, leftHand, rightHand, face: fc.faceLandmarks[0] || null, mirrored: !$("mirror").checked },
    { width: w, height: h }
  );
  // source layer (Phase 3): the keypoints themselves (body points 0-16 = head and arms, both whole hands),
  // so the server can rebuild the 3D arms - and later the hands - from them
  const raw = {
    pose: lmR(poseRawFeeder, true), poseFused: res ? lmR(poseLm, true) : undefined,
    poseWorld: lmR(p.worldLandmarks[0], false), right: rightHand ? lmR(rightHand) : null, left: leftHand ? lmR(leftHand) : null,
  };
  return { frame, raw, hasHands: !!(leftHand || rightHand) };
}

const rR = (v) => Math.round(v * 1e3) / 1e3;   // 0.001 of the picture: under 1 px at 640
const lmR = (arr, vis) => (arr ? arr.slice(0, arr.length > 21 ? 17 : 21).map((q) => (vis ? [rR(q.x), rR(q.y), rR(q.z || 0), rR(q.visibility ?? 1)] : [rR(q.x), rR(q.y), rR(q.z || 0)])) : null);

// Cut the still parts at the start and end (no hands visible).
function trim(frames, flags, raws) {
  const a0 = flags.findIndex(Boolean);
  if (a0 === -1) return { frames: [], raws: [], hands: 0 };
  const b0 = flags.length - 1 - [...flags].reverse().findIndex(Boolean);
  const a = Math.max(0, a0 - 3), b = Math.min(frames.length - 1, b0 + 3);
  return { frames: frames.slice(a, b + 1), raws: raws.slice(a, b + 1), hands: flags.slice(a, b + 1).filter(Boolean).length };
}

async function processVideo(v) {
  const blob = await (await fetch(`/api/feeder/video?root=${encodeURIComponent(scanData.root)}&rel=${encodeURIComponent(v.rel)}`)).blob();
  const el = document.createElement("video");
  el.muted = true;
  el.src = URL.createObjectURL(blob);
  try {
    await new Promise((res, rej) => { el.onloadeddata = res; el.onerror = () => rej(new Error("το βίντεο δεν ανοίγει (κωδικοποίηση;)")); });
    const frames = [], flags = [], raws = [];
    mem = { Left: null, Right: null };
    stats = { rtmw: 0, swaps: 0, filled: 0, wilor: 0 };
    const maxSec = Math.min(el.duration || 0, v.glosses ? 30 : 12); // whole sentences are longer than single signs
    for (let t = 0; t < maxSec; t += 1 / FPS) {
      el.currentTime = t;
      await new Promise((res) => (el.onseeked = res));
      const { frame, raw, hasHands } = await track(el, el.videoWidth, el.videoHeight, lastTs + 1000 / FPS);
      frames.push(frame);
      flags.push(hasHands);
      raws.push(raw);
    }
    return { ...trim(frames, flags, raws), stats, width: el.videoWidth, height: el.videoHeight };
  } finally {
    URL.revokeObjectURL(el.src);
  }
}

function pick() {
  const per = Math.max(1, +$("perSign").value || 6);
  const maxSigns = Math.max(0, +$("maxSigns").value || 0);
  const done = new Set(scanData.done_keys);
  const byLabel = new Map();
  for (const v of scanData.videos) {
    if (!byLabel.has(v.label)) byLabel.set(v.label, []);
    byLabel.get(v.label).push(v);
  }
  let labels = [...byLabel.keys()];
  // "N signs" means N signs that still have work to do - not the first N names, which may all be done already
  const pending = (l) => byLabel.get(l).slice(0, per).some((v) => !done.has(`${scanData.root}|${v.rel}`));
  labels = labels.filter(pending);
  if (maxSigns) labels = labels.slice(0, maxSigns);
  const todo = [];
  for (const l of labels) for (const v of byLabel.get(l).slice(0, per)) if (!done.has(`${scanData.root}|${v.rel}`)) todo.push(v);
  return { todo, labels: labels.length };
}

async function run() {
  if (running) return;
  running = true;
  $("start").disabled = true;
  $("stop").disabled = false;
  const guard = keepAlive(); // keep full speed with the tab hidden / window minimised / screen off
  try {
    await initModels();
    await initRtmw();
    await initWilor();
    const { todo, labels } = pick();
    log(`Θα επεξεργαστώ ${todo.length} βίντεο από ${labels} νοήματα.`);
    const t0 = Date.now();
    let n = 0, bad = 0;
    const total = { swaps: 0, filled: 0, frames: 0, wilor: 0 };
    for (const v of todo) {
      if (!running) break;
      const eta = n ? Math.round(((Date.now() - t0) / n) * (todo.length - n) / 60000) : "?";
      const gs = guard.state, prot = ` · προστασία φόντου: ${gs.audio ? "✓" : "✗"}ήχος ${gs.lock ? "✓" : "✗"}κλείδωμα ${gs.wake ? "✓" : "✗"}ύπνος`;
      const speed = prot + (rtmw && rtmw.ms ? ` · RTMW-x ${Math.round(rtmw.ms)} ms/καρέ (${rtmw.backend})` : "")
        + (wilor && wilor.ms ? ` · WiLoR ${Math.round(wilor.ms)} ms/καρέ` : "");
      status(`Βίντεο ${n + 1}/${todo.length} · ${v.label} · απομένουν ~${eta} λεπτά${speed}. Μπορείς να ελαχιστοποιήσεις το παράθυρο· μην το κλείσεις.`);
      $("bar").value = n / Math.max(1, todo.length);
      try {
        const { frames, raws, width, height, hands: hf, stats: st } = await processVideo(v);
        const r = await api("/api/feeder/take", {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ root: scanData.root, rel: v.rel, label: v.label, aliases: v.aliases || [], sentence: v.glosses || undefined, signer: v.signer || "", frames, hand_frames: hf,
            tracker: trackerName(), tracker_stats: st,
            source: { version: "src-1", width, height, mirrored: !$("mirror").checked, raws } }),
        });
        scanData.done_keys.push(`${scanData.root}|${v.rel}`);
        const extra = (rtmw && st ? ` · RTMW: ${st.swaps} διορθώσεις χεριού, ${st.filled} καρέ σώθηκαν` : "")
          + (wilor && st ? ` · WiLoR 3D: ${st.wilor}/${frames.length} καρέ` : "");
        log(`${hf >= 3 ? "✓" : "✗ (δεν βρέθηκαν χέρια)"} ${v.label} · ${v.rel} · ποιότητα ${r.score}${extra}`);
        if (st) { total.swaps += st.swaps; total.filled += st.filled; total.frames += st.rtmw; total.wilor += st.wilor || 0; }
        if (hf < 3) bad++;
      } catch (e) {
        bad++;
        log(`✗ ${v.rel}: ${e.message}`);
      }
      n++;
    }
    $("bar").value = 1;
    const wl = total.wilor ? ` WiLoR: 3D χέρια σε ${total.wilor} καρέ.` : "";
    const rt = wl + (total.frames ? ` RTMW-x: σε ${total.frames} καρέ διόρθωσε το χέρι ${total.swaps} φορές και έσωσε ${total.filled} καρέ με χαμένο χέρι.` : "");
    status((running ? `Τέλος. ${n - bad} καλά, ${bad} προβληματικά. Πάτα «Δημιουργία νοημάτων».` : `Σταμάτησε. Επεξεργάστηκαν ${n}. Μπορείς να συνεχίσεις αργότερα.`) + rt);
    refreshProgress();
  } catch (e) {
    status(`Σφάλμα: ${e.message}`);
  } finally {
    running = false;
    guard.stop();
    $("start").disabled = !scanData;
    $("stop").disabled = true;
  }
}

async function scan() {
  const path = $("path").value.trim();
  if (!path) return status("Γράψε πρώτα τον φάκελο, π.χ. D:\\signdata");
  status("Ψάχνω τον φάκελο…");
  try {
    scanData = await api(`/api/feeder/scan?path=${encodeURIComponent(path)}&mode=${$("mode").value}&sentences=${$("sent").checked ? 1 : 0}&redo=${$("redo").checked ? encodeURIComponent(wantedTracker()) : ""}`);
    const others = Object.entries(scanData.other_files).map(([k, v]) => `${k}: ${v}`).join(", ") || "—";
    const L = scanData.lemma;
    $("scanInfo").textContent = [
      `Βρέθηκαν ${scanData.videos.length} βίντεο, ${scanData.labels} νοήματα (έως ${scanData.per_label_max} βίντεο/νόημα)` + (scanData.signers ? `, ${scanData.signers} νοηματιστές.` : "."),
      scanData.missing_labels !== undefined
        ? `Από αυτά, ${scanData.missing_labels} είναι νοήματα που ΜΑΣ ΛΕΙΠΟΥΝ και ${scanData.known_labels - scanData.missing_labels} που ήδη έχουμε — μπαίνουν πρώτα στη σειρά, οπότε το «Πόσα νοήματα» κόβει τα λιγότερο χρήσιμα.`
        : "",
      L ? `Ονόματα νοημάτων από «${L.file}»: στήλες ${L.key} → ${L.label_col} (${L.label_lang === "el" ? "ελληνικά" : "λατινικά"}), ${L.mapped} αντιστοιχίσεις.` : "",
      scanData.unmapped_folders ? `⚠ ${scanData.unmapped_folders} αριθμημένοι φάκελοι χωρίς όνομα (π.χ. ${scanData.unmapped_examples.slice(0, 4).join(", ")}) — αγνοούνται.` : "",
      scanData.depth_skipped ? `Αρχεία βάθους (depth) που αγνοήθηκαν: ${scanData.depth_skipped}.` : "",
      scanData.sentences_skipped ? `Προτάσεις με πολλές λέξεις (αγνοούνται): ${scanData.sentences_skipped}.` : "",
      `Ήδη επεξεργασμένα: ${scanData.already_done}. Άλλα αρχεία: ${others}.`,
    ].filter(Boolean).join(" ");
    const seen = new Set(), sample = [];
    for (const v of scanData.videos) if (!seen.has(v.label) && sample.length < 10) { seen.add(v.label); sample.push(v); }
    $("examples").textContent = sample.map((v) => `${v.label}${v.aliases && v.aliases.length ? ` (${v.aliases[0]})` : ""}  ←  ${v.rel}${v.signer ? `  [${v.signer}]` : ""}`).join("\n");
    $("start").disabled = scanData.videos.length === 0;
    status(scanData.videos.length ? "Έλεγξε ότι τα ονόματα νοημάτων (αριστερά) είναι σωστά και πάτα «Έναρξη»." : "Δεν βρέθηκαν βίντεο. Δες τα «Άλλα αρχεία».");
  } catch (e) {
    status(`Σφάλμα: ${e.message}`);
  }
}

async function refreshProgress() {
  try {
    const p = await api("/api/feeder/progress");
    $("prog").textContent = `Αποθηκευμένα: ${p.processed} βίντεο, ${p.usable} χρήσιμα, ${p.signs} νοήματα.`;
  } catch {}
}

async function finalize() {
  status("Διαλέγω την καλύτερη λήψη κάθε νοήματος…");
  try {
    const r = await api(`/api/feeder/finalize?min_score=${encodeURIComponent($("minScore").value || 0.35)}`, { method: "POST" });
    status(`Έτοιμο: ${r.pending} νέες εκδόσεις περιμένουν έγκριση (δεν παίζουν ακόμα), ${r.unchanged} ήταν ήδη εκεί, ` +
      `${r.skipped_low_quality} απορρίφθηκαν (χαμηλή ποιότητα). ${r.doubtful ? `⚠ ${r.doubtful} αμφίβολα είναι πρώτα στη λίστα. ` : ""}` +
      `Έγκρινέ τα με ✓ εδώ ή στη σελίδα /review.`);
    const box = $("review");
    box.replaceChildren();
    for (const s of r.signs) {
      const row = document.createElement("div");
      row.className = "rv";
      row.innerHTML = `<b></b><span class="hint"></span>`;
      row.querySelector("b").textContent = (s.doubtful ? "⚠ " : "") + s.label;
      row.querySelector("span").textContent = `ποιότητα ${s.score} · ${s.agree}/${s.takes} λήψεις συμφωνούν` + (s.outliers ? ` · ${s.outliers} διαφορετικές πετάχτηκαν` : "") + (s.signers ? ` · ${s.signers} νοηματιστές` : "");
      const play = Object.assign(document.createElement("button"), { textContent: "▶" });
      play.onclick = async () => {
        if (!avatar) {
          avatar = new SignAvatar($("avatar"));
          await avatar.load($("character").value);
        }
        avatar.play(await (await fetch(`${s.pose || `/poses/${s.id}.json`}?t=${Date.now()}`)).json());
      };
      const ok = Object.assign(document.createElement("button"), { textContent: "✓ Έγκριση" });
      ok.onclick = async () => {
        await api(`/api/lexicon/sign/${encodeURIComponent(s.id)}/review`, {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ version: s.version, action: "approve", note: "approved in the feeder review list" }),
        });
        row.querySelector("span").textContent += " · ✓ εγκρίθηκε, παίζει";
        ok.remove();
      };
      const del = Object.assign(document.createElement("button"), { textContent: "✗ Απόρριψη" });
      del.onclick = async () => {
        await api(`/api/feeder/sign/${encodeURIComponent(s.id)}?version=${s.version || 0}`, { method: "DELETE" });
        row.remove();
      };
      if (s.status === "pending" && s.new !== false) row.append(play, ok, del);
      else row.append(play, del);
      box.append(row);
    }
  } catch (e) {
    status(`Σφάλμα: ${e.message}`);
  }
}

(async () => {
  const avatars = await (await fetch("/api/avatars")).json();
  $("character").replaceChildren(...avatars.map((a) => Object.assign(document.createElement("option"), { value: a.url, textContent: a.name })));
  refreshProgress();
  try { const d = await api("/api/feeder/default"); if (d.path && !$("path").value) $("path").value = d.path; } catch {}
})();
// WiLoR 3D hands: offered only when wilor_setup.bat has been run on this computer.
(async () => {
  try {
    const st = await api("/api/wilor/status");
    wilorInstalled = st.state !== "not_installed";
    $("wilor").disabled = !wilorInstalled;
    $("wilor").checked = wilorInstalled && remembered("wilor", true);
    $("wilorInfo").textContent = wilorInstalled ? "WiLoR: εγκατεστημένο" : "WiLoR: όχι εγκατεστημένο — τρέξε μία φορά το wilor_setup.bat (φάκελος server)";
  } catch { $("wilor").disabled = true; }
})();
// Remember the form between visits (the folder and the numbers are the same every time).
function remembered(id, fallback) {
  try { const v = localStorage.getItem(`sb_feeder_${id}`); return v === null ? fallback : JSON.parse(v); } catch { return fallback; }
}
for (const id of ["path", "perSign", "maxSigns", "mode"]) {
  const v = remembered(id, null);
  if (v !== null && v !== "") $(id).value = v;
  $(id).addEventListener("change", () => { try { localStorage.setItem(`sb_feeder_${id}`, JSON.stringify($(id).value)); } catch {} });
}
for (const id of ["rtmw", "redo", "wilor"]) {
  if (id !== "wilor") $(id).checked = remembered(id, $(id).checked);
  $(id).addEventListener("change", () => { try { localStorage.setItem(`sb_feeder_${id}`, JSON.stringify($(id).checked)); } catch {} });
}
$("scan").onclick = scan;
$("start").onclick = run;
$("stop").onclick = () => { running = false; };
$("finalize").onclick = finalize;
