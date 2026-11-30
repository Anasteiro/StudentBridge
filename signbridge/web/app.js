const $ = (id) => document.getElementById(id);
const player = new SignPlayer($("stage"), $("nowWord"), "");

let segments = [];
let segIdx = -1;
let lastT = 0;
let getTime = null; // returns current playback time in seconds
let seekTo = null;
let pollTimer = null;
let mic = null;

function setStatus(msg, err = false) {
  $("status").textContent = msg;
  $("status").className = err ? "err" : "";
}
// Turns a failed server reply into a readable message (JSON or plain text).
async function readError(r) {
  const body = await r.text();
  try { return JSON.parse(body).detail || body; } catch { return body || r.statusText; }
}
const fmt = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

fetch("/api/library").then((r) => r.json()).then((s) => {
  $("libstat").textContent = `${s.signs} νοήματα · ${s.with_poses} για τον χαρακτήρα · ${s.with_clips} βίντεο`;
  fetch("/api/health").then((r) => r.json()).then((h) => {
    $("libstat").textContent += ` · αναγνώριση: ${h.engine}`;
  });
});

// ---------- character ----------
const store = {
  get: (k) => { try { return localStorage.getItem(k); } catch { return null; } },
  set: (k, v) => { try { localStorage.setItem(k, v); } catch {} },
};

async function setCharacter(value) {
  try {
    if (value === "none") player.disableAvatar();
    else if (value === "file") return $("vrmFile").click();
    else await player.enableAvatar(value);
    store.set("character", value);
  } catch (e) {
    setStatus(`Ο χαρακτήρας δεν φόρτωσε: ${e.message}`, true);
  }
}

function loadCharacters(select) {
  return fetch("/api/avatars").then((r) => r.json()).then((list) => {
    const opts = list.map((a) => new Option(a.custom ? `${a.name} (δικός μου)` : a.name, a.url));
    opts.push(new Option("Δικό μου αρχείο .vrm…", "file"), new Option("Χωρίς χαρακτήρα", "none"));
    $("character").replaceChildren(...opts);
    const saved = select || store.get("character");
    if (saved && [...$("character").options].some((o) => o.value === saved) && saved !== "file") $("character").value = saved;
    return setCharacter($("character").value);
  });
}
loadCharacters();
$("character").onchange = () => setCharacter($("character").value);
// A file chosen here is checked and kept by SignFlow (POST /api/avatars, avatar_store.py), so it stays after a restart
// and appears in StudentBridge › Settings too. Only VRM 0.x / 1.0 with a signing skeleton is accepted.
$("vrmFile").onchange = async () => {
  const f = $("vrmFile").files[0];
  $("vrmFile").value = "";
  if (!f) return;
  const fd = new FormData();
  fd.append("file", f, f.name);
  try {
    const r = await fetch("/api/avatars", { method: "POST", body: fd });
    const j = await r.json();
    if (!r.ok) throw new Error(j.detail || `HTTP ${r.status}`);
    await loadCharacters(j.url);
    setStatus(`Φορτώθηκε ο χαρακτήρας «${j.name}».` + (j.warnings && j.warnings.length ? ` ${j.warnings[0]}` : ""));
  } catch (e) {
    setStatus(`Ο χαρακτήρας δεν φόρτωσε: ${e.message}`, true);
    loadCharacters();
  }
};

// ---------- tabs ----------
document.querySelectorAll(".tabs button").forEach((b) => {
  b.onclick = () => {
    document.querySelectorAll(".tabs button").forEach((x) => x.classList.toggle("active", x === b));
    document.querySelectorAll("[data-panel]").forEach((p) => (p.hidden = p.dataset.panel !== b.dataset.mode));
  };
});

// ---------- shared ----------
function resetAll() {
  jobGen++; // stop following any previous job
  clearInterval(pollTimer);
  stopMic();
  segments = [];
  segIdx = -1;
  lastT = 0;
  getTime = seekTo = null;
  player.clear();
  $("transcript").replaceChildren();
  $("caption").textContent = "";
  $("coverage").textContent = "–";
}

// Adds newly transcribed segments to the list (they arrive a few at a time).
function addSegments(list) {
  for (const seg of list) {
    const i = segments.length;
    segments.push(seg);
    const li = document.createElement("li");
    li.innerHTML = `<span class="t">${fmt(seg.start)}</span>`;
    li.append(seg.text);
    li.onclick = () => seekTo && seekTo(seg.start);
    li.id = `seg${i}`;
    $("transcript").append(li);
  }
}

const STAGES = {
  queued: "Σε αναμονή…",
  downloading: "Λήψη ήχου από YouTube",
  decoding: "Ανάγνωση ήχου…",
  waiting: "Περιμένει να τελειώσει άλλη μεταγραφή…",
  transcribing: "Μεταγραφή",
};

// Polls a server job; shows progress and feeds segments to the page as they appear.
async function followJob(id, onInfo) {
  let since = 0, myGen = ++jobGen;
  while (myGen === jobGen) {
    const r = await fetch(`/api/job/${id}?since=${since}`);
    if (!r.ok) throw new Error(await readError(r));
    const j = await r.json();
    if (j.segments.length) {
      addSegments(j.segments);
      since = j.total;
      $("coverage").textContent = `${j.coverage}%`;
    }
    onInfo?.(j);
    if (j.error) throw new Error(j.error);
    if (j.done) return j;
    const pct = Math.round(100 * j.progress);
    const where = j.stage === "transcribing" && j.duration ? ` · ${fmt(j.progress * j.duration)} / ${fmt(j.duration)}` : "";
    setStatus(`${STAGES[j.stage] || j.stage} ${pct ? pct + "%" : ""}${where} · ${j.total} φράσεις${j.total ? " (μπορείς ήδη να πατήσεις play)" : ""}`);
    await new Promise((res) => setTimeout(res, 800));
  }
}
let jobGen = 0;

function highlight(i) {
  document.querySelectorAll("#transcript li.on").forEach((x) => x.classList.remove("on"));
  const li = $(`seg${i}`);
  if (li) {
    li.classList.add("on");
    li.scrollIntoView({ block: "nearest" });
  }
}

// Called 4x per second: when playback reaches a segment, show its caption and signs.
function tick() {
  if (!getTime || !segments.length) return;
  const t = getTime();
  if (Math.abs(t - lastT) > 1.5) {
    // user jumped in the video
    player.clear();
    let i = segments.findIndex((s) => s.start > t);
    if (i === -1) i = segments.length;
    segIdx = i - 2;
  }
  lastT = t;
  while (segIdx + 1 < segments.length && segments[segIdx + 1].start <= t) {
    segIdx++;
    const s = segments[segIdx];
    $("caption").textContent = s.text;
    highlight(segIdx);
    if (t - s.start < 3) player.push(s.tokens);
  }
}

// ---------- recorded file ----------
$("fileInput").onchange = async () => {
  const f = $("fileInput").files[0];
  if (!f) return;
  resetAll();
  const el = document.createElement(f.type.startsWith("audio") ? "audio" : "video");
  el.controls = true;
  el.src = URL.createObjectURL(f);
  $("mediaBox").replaceChildren(el);
  getTime = () => el.currentTime;
  seekTo = (t) => { el.currentTime = t; el.play(); };
  pollTimer = setInterval(tick, 250);
  setStatus("Ανέβασμα αρχείου…");
  const fd = new FormData();
  fd.append("file", f);
  try {
    const r = await fetch("/api/transcribe", { method: "POST", body: fd });
    if (!r.ok) throw new Error(await readError(r));
    const done = await followJob((await r.json()).job);
    if (done) setStatus(`Έτοιμο: ${segments.length} φράσεις. Πάτα play.`);
  } catch (e) {
    setStatus(`Σφάλμα: ${e.message}`, true);
  }
};

// ---------- YouTube ----------
function loadYouTubeApi() {
  return new Promise((res) => {
    if (window.YT && YT.Player) return res();
    window.onYouTubeIframeAPIReady = res;
    const s = document.createElement("script");
    s.src = "https://www.youtube.com/iframe_api";
    document.head.append(s);
  });
}

$("ytGo").onclick = async () => {
  const url = $("ytUrl").value.trim();
  if (!url) return;
  resetAll();
  setStatus("Ξεκινά η λήψη…");
  let yt = null;
  try {
    const r = await fetch("/api/youtube", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    if (!r.ok) throw new Error(await readError(r));
    const done = await followJob((await r.json()).job, async (j) => {
      if (j.video_id && !yt) {
        // show the video as soon as we know which one it is
        yt = "loading";
        await loadYouTubeApi();
        const holder = document.createElement("div");
        $("mediaBox").replaceChildren(holder);
        yt = new YT.Player(holder, { videoId: j.video_id, width: "100%", height: "100%" });
        getTime = () => (yt.getCurrentTime ? yt.getCurrentTime() : 0);
        seekTo = (s) => { yt.seekTo(s, true); yt.playVideo(); };
        pollTimer = setInterval(tick, 250);
      }
    });
    if (done) setStatus(`Έτοιμο: «${done.title}» · ${segments.length} φράσεις. Πάτα play.`);
  } catch (e) {
    setStatus(`Σφάλμα: ${e.message}`, true);
  }
};

// ---------- what the GSL plan did (Phase 5): rules applied, guesses, words with no sign ----------
const RULE_TEXT = {
  wh_final: "η ερώτηση στο τέλος",
  neg_post: "η άρνηση μετά το ρήμα",
  pronoun: "προστέθηκε αντωνυμία (υπόθεση από δεδομένα)",
  sov: "αντικείμενο πριν το ρήμα",
  question_from_wh_word: "κατάλαβα ερώτηση χωρίς ερωτηματικό",
};
function showPlan(plan) {
  const box = $("planNote");
  if (!box) return;
  box.replaceChildren();
  if (!plan) return;
  const rules = [...new Set(plan.clauses.flatMap((c) => c.rules.map((r) => RULE_TEXT[r.rule] || r.rule)))];
  if (rules.length) box.append(Object.assign(document.createElement("div"), { textContent: "Σειρά ΕΝΓ: " + rules.join(" · ") }));
  if (plan.missing && plan.missing.length) {
    box.append(Object.assign(document.createElement("div"), {
      className: "missing",
      textContent: "Χωρίς νόημα στη βιβλιοθήκη (δακτυλοσυλλαβίζεται): " + plan.missing.join(", "),
    }));
  }
  const low = plan.clauses.flatMap((c) => c.items).filter((i) => i.conf < 0.6 && i.status !== "spelled");
  if (low.length) {
    box.append(Object.assign(document.createElement("div"), {
      className: "unsure",
      textContent: "Αβέβαιη επιλογή: " + low.map((i) => `${i.gloss} (${i.words || "προσθήκη"})`).join(", "),
    }));
  }
}

// ---------- live microphone ----------
let liveTokens = [];

function onLiveSegment(seg) {
  const li = document.createElement("li");
  li.textContent = seg.text;
  $("transcript").append(li);
  li.scrollIntoView({ block: "nearest" });
  $("caption").textContent = seg.text;
  player.push(seg.tokens);
  showPlan(seg.plan);
  liveTokens.push(...seg.tokens);
  const signed = liveTokens.filter((t) => t.type === "sign").length;
  if (liveTokens.length) $("coverage").textContent = `${Math.round((100 * signed) / liveTokens.length)}%`;
}

$("micStart").onclick = async () => {
  resetAll();
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
    const meter = Object.assign(document.createElement("div"), { className: "empty", textContent: "🎙️ Σύνδεση με τον server…" });
    $("mediaBox").replaceChildren(meter);
    liveTokens = [];
    const live = new LiveStream(stream, location.origin, {
      final: onLiveSegment,
      record: $("saveLive")?.checked,
      partial: (t, stable) => {
        if (!t) return;
        // stable = words two hypotheses agree on; the rest may still change. Signs wait for the final text.
        const rest = t.startsWith(stable) ? t.slice(stable.length) : t;
        const grey = Object.assign(document.createElement("span"), { className: "provisional", textContent: (stable ? rest : t) + " …" });
        $("caption").replaceChildren(stable ? stable : "", grey);
      },
      status: (t, m) => {
        if (t === "ready") {
          setStatus("Μίλα ελληνικά. Οι φράσεις εμφανίζονται 1–3 δευτ. μετά.");
          $("savingNote").textContent = m && m.saving ? "● Η απομαγνητοφώνηση αποθηκεύεται στον υπολογιστή" : "Δεν αποθηκεύεται τίποτα από τη συνεδρία.";
        }
        if (t === "busy") setStatus("Ο server τελειώνει άλλη μεταγραφή (αρχείο/YouTube). Περίμενε…", true);
      },
      level: (v) => { meter.textContent = "🎙️ " + "▮".repeat(Math.round(v * 20)).padEnd(20, "▯"); },
      error: (m) => setStatus(m, true),
    });
    live.start();
    mic = { stream, live };
    $("micStart").disabled = true;
    $("micStop").disabled = false;
  } catch (e) {
    setStatus(`Δεν δόθηκε πρόσβαση στο μικρόφωνο: ${e.message}`, true);
  }
};

function stopMic() {
  if (!mic) return;
  mic.live.stop();
  mic.stream.getTracks().forEach((t) => t.stop());
  mic = null;
  $("micStart").disabled = false;
  $("micStop").disabled = true;
}
$("micStop").onclick = () => { stopMic(); setStatus("Σταμάτησε."); };

// ---------- typed text (handy demo fallback) ----------
async function translateText() {
  const text = $("textIn").value.trim();
  if (!text) return;
  resetAll();
  const data = await (await fetch("/api/match", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  })).json();
  $("caption").textContent = text;
  $("coverage").textContent = `${data.coverage}%`;
  showPlan(data.plan);
  player.push(data.tokens);
}
$("textGo").onclick = translateText;
// Only Enter is handled; every other key (typing, Ctrl+V) is left alone.
$("textIn").addEventListener("keydown", (e) => {
  if (e.key === "Enter") translateText();
});
