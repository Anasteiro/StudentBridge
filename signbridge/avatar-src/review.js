// Review page: Deaf signer review session (good / wrong / unclear + note, saved locally, CSV export,
// keyboard-only) plus technical lexicon review (/api/lexicon/..., never auto-approved).
import { SignAvatar } from "./avatar.js";
import {
  VERDICTS,
  loadReviews,
  saveReviews,
  recordReview,
  summarizeReviews,
  exportCsv,
  filterSignerRows,
  parsePriorityList,
} from "./signer_review.js";

const $ = (id) => document.getElementById(id);
let avatar = null;
let allRows = [];
let rows = [];
let priorityList = null;  // optional loaded review_top100_*.json order
let current = null;       // the sign shown on the right
let chosen = null;        // the version the keys act on
let reviews = loadReviews(typeof localStorage !== "undefined" ? localStorage : null);

const BASIS = { recorded: "καταγεγραμμένο", inferred: "συμπέρασμα", unknown: "άγνωστο" };
const STATUS = {
  unreviewed: "μη ελεγμένο", pending: "εκκρεμεί", approved: "εγκεκριμένο", rejected: "απορρίφθηκε",
  needs_correction: "θέλει διόρθωση", no_recording: "χωρίς εγγραφή",
};
const FACT_NAMES = {
  source_kind: "Πηγή", source_ref: "Αρχείο πηγής", dataset: "Σύνολο δεδομένων", licence: "Άδεια", video: "Βίντεο πηγής",
  tracking: "Παρακολούθηση", tracker: "Tracker", signer: "Νοηματιστής/ές", created: "Δημιουργία", hamnosys: "HamNoSys",
  recovered_from: "Ανακτήθηκε από", recovery_evidence: "Τεκμήριο ανάκτησης", importer_version: "Έκδοση importer",
  dataset_text: "Κείμενο συνόλου",
};

async function api(url, opts) {
  const r = await fetch(url, opts);
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.detail || r.statusText);
  return j;
}
const status = (t) => { $("status").textContent = t; };
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function updateSignerSummary() {
  const s = summarizeReviews(reviews);
  const el = $("signerCounts");
  if (el) el.textContent = `Αξιολογήθηκαν: ${s.total} (✓ ${s.good} · ~ ${s.close} · ✗ ${s.wrong} · ? ${s.unclear})`;
}

function persistReviews() {
  saveReviews(typeof localStorage !== "undefined" ? localStorage : null, reviews);
  updateSignerSummary();
}

function rateSign(verdict, advance = false) {
  if (!current) return;
  const noteEl = $("signerNote");
  const note = noteEl ? noteEl.value : (reviews[current.id]?.note || "");
  const reviewer = ($("signerName")?.value || "").trim();
  reviews = recordReview(reviews, { id: current.id, gloss: current.gloss || current.id, verdict, note, reviewer });
  persistReviews();
  renderSignerVerdictState();
  renderList();
  status(`Αποθηκεύτηκε τοπικά: ${current.gloss || current.id} → ${VERDICTS[verdict].label}`);
  if (advance && $("autoNext")?.checked) step(1);
}

function saveCurrentNote() {
  if (!current) return;
  const note = $("signerNote")?.value || "";
  const prev = reviews[current.id];
  if (!prev && !note.trim()) return;
  const reviewer = ($("signerName")?.value || "").trim();
  reviews = recordReview(reviews, {
    id: current.id,
    gloss: current.gloss || current.id,
    verdict: prev?.verdict || "",
    note,
    reviewer,
  });
  persistReviews();
}

function renderSignerVerdictState() {
  const v = current ? (reviews[current.id]?.verdict || "") : "";
  for (const key of ["good", "close", "wrong", "unclear"]) {
    const btn = document.querySelector(`[data-sr="${key}"]`);
    if (btn) btn.setAttribute("aria-pressed", v === key ? "true" : "false");
  }
}

function downloadCsv() {
  const s = summarizeReviews(reviews);
  const csv = exportCsv(reviews);
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
  const a = document.createElement("a");
  const stamp = new Date().toISOString().slice(0, 10);
  a.href = URL.createObjectURL(blob);
  a.download = `signbridge_signer_review_${stamp}.csv`;
  document.body.append(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  status(`Εξαγωγή CSV (${s.total} αξιολογήσεις): ${a.download}`);
}

async function loadCounts() {
  const s = await api("/api/lexicon/summary");
  if (!s.present) {
    $("counts").innerHTML = `<div class="warn">Ο έλεγχος ποιότητας δεν έχει στηθεί ακόμα: τρέξε μία φορά το <b>server\\migrate.bat</b>. ${esc(s.warning || "")}</div>`;
    return false;
  }
  const c = s.summary;
  $("counts").textContent = `${c.playable} παίζουν · μη ελεγμένα ${c.unreviewed} · εγκεκριμένα ${c.approved} · εκκρεμείς εκδόσεις ${c.pending_versions ?? c.pending} · ` +
    `θέλουν διόρθωση ${c.needs_correction} · απορριφθέντα ${c.rejected} · γλωσσικά επαληθευμένα ${c.linguistically_verified}`;
  if (s.warning) $("counts").innerHTML += `<div class="warn">${esc(s.warning)}</div>`;
  return true;
}

function renderList() {
  rows = filterSignerRows(allRows, reviews, $("fSigner")?.value || "all", priorityList);
  const box = $("list");
  box.replaceChildren();
  for (const row of rows) {
    const b = document.createElement("button");
    b.type = "button";
    const isSel = Boolean(current && current.id === row.id);
    b.className = "item" + (isSel ? " sel" : "");
    b.dataset.id = row.id;
    b.setAttribute("role", "option");
    b.setAttribute("aria-selected", isSel ? "true" : "false");
    if (isSel) b.setAttribute("aria-current", "true");
    const sr = reviews[row.id];
    const srBadge = sr && VERDICTS[sr.verdict]
      ? `<span class="st sr-${sr.verdict}">${esc(VERDICTS[sr.verdict].short)}</span>`
      : "";
    const repBadge = row.repaired
      ? `<span class="st sr-repaired" title="Επισκευάστηκε μηχανικά (περνάει signcheck), θέλει έλεγχο από κωφό νοηματιστή">⚙ επισκευή</span>`
      : "";
    const rankPrefix = row._priorityRank != null
      ? `<span class="st unreviewed">#${row._priorityRank}${row._priorityCount != null ? ` (×${row._priorityCount})` : ""}</span> `
      : "";
    b.innerHTML = `<div><b>${rankPrefix}${row.doubtful ? "⚠ " : ""}${esc(row.gloss || row.id)}</b><br><small>${esc(row.id)} · ${esc(row.source_kind || "άγνωστη πηγή")} · ${row.versions} εκδ.${row.pending ? ` · ${row.pending} εκκρεμ.` : ""}</small></div>` +
      `<span class="badges">${repBadge}${srBadge}<span class="st ${row.status}">${esc(STATUS[row.status] || row.status)}</span></span>`;
    b.onclick = () => show(row.id);
    box.append(b);
  }
  const extra = priorityList && priorityList.length ? ` · λίστα Top-${priorityList.length}` : "";
  status(`${rows.length} νοήματα σε αυτό το φίλτρο (σύνολο λίστας: ${allRows.length}${extra}).`);
}

async function loadList() {
  const p = new URLSearchParams({
    status: $("fStatus").value, source: $("fSource").value, q: $("fQ").value,
    doubtful: $("fDoubt").checked ? "true" : "false", limit: "2000",
  });
  const r = await api(`/api/lexicon/signs?${p}`);
  allRows = r.rows;
  renderList();
}

function factRows(prov) {
  return Object.entries(prov || {}).map(([k, f]) => {
    const v = f.value == null ? "—" : (Array.isArray(f.value) ? f.value.join(", ") : f.value);
    const link = typeof f.value === "string" && /^https?:\/\//.test(f.value) ? `<a href="${esc(f.value)}" target="_blank" rel="noopener">${esc(f.value)}</a>` : esc(v);
    return `<div class="k">${esc(FACT_NAMES[k] || k)}</div><div>${link} <span class="b-${esc(f.basis)}" title="${esc(f.from || "")}">(${esc(BASIS[f.basis] || f.basis)})</span></div>`;
  }).join("");
}

function qualityRows(q) {
  const out = [];
  for (const [k, v] of Object.entries(q || {})) {
    if (k === "doubts") continue;
    const val = v && typeof v === "object" && "basis" in v ? `${v.value} (${BASIS[v.basis] || v.basis})` : v;
    out.push(`<div class="k">${esc(k)}</div><div>${esc(val)}</div>`);
  }
  if ((q || {}).doubts && q.doubts.length) out.push(`<div class="k">αμφιβολίες</div><div>⚠ ${esc(q.doubts.join(" · "))}</div>`);
  return out.join("") || `<div class="k">έλεγχοι</div><div>—</div>`;
}

async function show(id) {
  const s = await api(`/api/lexicon/sign/${encodeURIComponent(id)}`);
  current = s;
  const versions = [...s.versions].sort((a, b) => b.version - a.version);
  chosen = versions.find((v) => v.version === s.active_version) || versions.find((v) => v.status === "pending") || versions[0] || null;
  const saved = reviews[s.id] || {};
  const rep = s.repaired || (chosen && chosen.repaired);
  const repHtml = rep ? `<div class="repaired-note" role="note">
      <b>⚙ Επισκευάστηκε μηχανικά</b> (περνάει <code>signcheck</code>, <b>δεν έχει ελεγχθεί ακόμα από Κωφό/ή νοηματιστή/τρια</b>).<br>
      <small>Πριν (${esc(rep.before_verdict || "—")}): ${esc((rep.before_reasons || []).join("; ") || "—")}</small><br>
      <small>Τι έγινε (${esc(rep.tool || "repair_poses")}): ${esc((rep.ops || []).join(", ") || "—")}</small>
    </div>` : "";
  $("head").innerHTML = `<div>
      <h2 style="margin:0">${esc(s.gloss || s.id)} <span class="st ${s.status}">${esc(STATUS[s.status] || s.status)}</span></h2>
      <p class="keys">id ${esc(s.id)} · πακέτο ${esc(s.pack || "—")} · λέξεις: ${esc((s.words || []).slice(0, 12).join(", "))}</p>
      <p>Παίζει τώρα: <b>${s.plays ? esc(s.plays) : "τίποτα (η λέξη συλλαβίζεται)"}</b></p>
      ${repHtml}
      <div class="signer-panel" role="region" aria-label="Αξιολόγηση από Κωφό/ή νοηματιστή/τρια">
        <h3>Αξιολόγηση ΕΝΓ (αποθηκεύεται τοπικά)</h3>
        <div class="signer-btns">
          <button type="button" class="play" id="btnReplay"><span class="kbd">Space</span> ▶ Επανάληψη</button>
          <button type="button" class="btn-good" data-sr="good" aria-pressed="${saved.verdict === "good" ? "true" : "false"}"><span class="kbd">1</span> ✓ Καλό</button>
          <button type="button" class="btn-close" data-sr="close" aria-pressed="${saved.verdict === "close" ? "true" : "false"}"><span class="kbd">4</span> ~ Κατανοητό (σχήμα/κίνηση)</button>
          <button type="button" class="btn-wrong" data-sr="wrong" aria-pressed="${saved.verdict === "wrong" ? "true" : "false"}"><span class="kbd">2</span> ✗ Λάθος</button>
          <button type="button" class="btn-unclear" data-sr="unclear" aria-pressed="${saved.verdict === "unclear" ? "true" : "false"}"><span class="kbd">3</span> ? Άλλο / Ασαφές</button>
        </div>
        <label class="field-lbl" for="signerNote">Σημείωση νοηματιστή/τριας (<span class="kbd">N</span> για εστίαση, <span class="kbd">Esc</span> για επιστροφή):</label>
        <textarea id="signerNote" placeholder="π.χ. λάθος χειρομορφή, λείπει κίνηση, πολύ γρήγορο…">${esc(saved.note || "")}</textarea>
      </div>
    </div>`;

  $("btnReplay").onclick = () => play(chosen);
  for (const key of ["good", "close", "wrong", "unclear"]) {
    const btn = document.querySelector(`[data-sr="${key}"]`);
    if (btn) btn.onclick = () => rateSign(key, true);
  }
  $("signerNote").oninput = () => saveCurrentNote();
  $("signerNote").onkeydown = (ev) => {
    if (ev.key === "Escape") { ev.preventDefault(); $("signerNote").blur(); }
  };

  const html = [];
  html.push(`<details class="tech"><summary>Τεχνική έγκριση βιβλιοθήκης & προέλευση (${versions.length} εκδ.)</summary>`);
  html.push(`<div class="warn">Η τεχνική έγκριση αφορά μόνο την κίνηση/καθαρότητα, όχι γλωσσική ορθότητα ΕΝΓ.
      <label class="field-lbl" for="note">Τεχνική σημείωση:</label>
      <textarea id="note" placeholder="Τεχνική σημείωση (προαιρετικά)"></textarea>
      <div id="history"></div></div>`);
  if (!versions.length) html.push(`<p>Δεν υπάρχει καμία εγγραφή. Κατέγραψέ το στη σελίδα <a href="/recorder">καταγραφής</a> (id <b>${esc(s.id)}</b>).</p>`);
  for (const v of versions) {
    html.push(`<div class="ver ${v.version === s.active_version ? "active" : ""}" data-v="${v.version}">
      <h4>v${v.version} <span class="st ${v.status}">${esc(STATUS[v.status] || v.status)}</span>
        ${v.version === s.active_version ? "<small>← παίζει</small>" : ""}<small>${esc(v.file)} · ${v.frames ?? "?"} καρέ · προστέθηκε ${esc(v.added_at || "")} από ${esc(v.added_by || "?")}</small></h4>
      <div class="facts">${factRows(v.provenance)}</div>
      <div class="facts" style="margin-top:6px">${qualityRows(v.quality)}</div>
      ${(v.evidence || []).length ? `<p class="keys">Ενδείξεις (όχι απόδειξη): ${esc(v.evidence.map((e) => e.kind + (e.url ? " " + e.url : "")).join(" · "))}</p>` : ""}
      <div class="actions">
        <button type="button" class="play" data-a="play">▶ Δες το</button>
        ${v.status !== "approved" ? `<button type="button" class="ok" data-a="approve">✓ Έγκριση (τεχνική)</button>` : ""}
        ${v.status !== "needs_correction" ? `<button type="button" class="fix" data-a="needs_correction">✎ Θέλει διόρθωση</button>` : ""}
        ${v.status !== "rejected" ? `<button type="button" class="no" data-a="reject">✗ Απόρριψη</button>` : ""}
      </div></div>`);
  }
  html.push(`</details>`);
  $("detail").innerHTML = html.join("");
  const hist = $("history");
  if (hist) {
    hist.innerHTML = (s.review || []).slice().reverse().map((r) =>
      `<div>${esc(r.at)} · ${esc(r.action)}${r.version ? " v" + r.version : ""}${r.from ? ` ${esc(r.from)}→${esc(r.to)}` : ""}${r.note ? " · " + esc(r.note) : ""} (${esc(r.by || "")})</div>`).join("");
  }
  for (const el of $("detail").querySelectorAll(".ver")) {
    const n = +el.dataset.v;
    el.onclick = () => { chosen = versions.find((v) => v.version === n); };
    for (const b of el.querySelectorAll("button")) {
      b.onclick = (ev) => {
        ev.stopPropagation();
        chosen = versions.find((v) => v.version === n);
        if (b.dataset.a === "play") play(chosen);
        else act(b.dataset.a);
      };
    }
  }
  for (const it of $("list").children) {
    const active = it.dataset.id === id;
    it.classList.toggle("sel", active);
    it.setAttribute("aria-selected", active ? "true" : "false");
    if (active) {
      it.setAttribute("aria-current", "true");
      it.scrollIntoView({ block: "nearest" });
    } else {
      it.removeAttribute("aria-current");
    }
  }
  if (chosen) play(chosen);
}

async function play(v) {
  if (!v) return;
  try {
    if (!avatar) {
      const avs = await api("/api/avatars");
      avatar = new SignAvatar($("avatar"));
      await avatar.load(avs[0].url);
    }
    if (!v.file.startsWith("poses/")) {
      status("Αυτή η έκδοση είναι βίντεο (clips/), όχι κίνηση για τον χαρακτήρα.");
      return;
    }
    avatar.play(await api(`${v.url}?t=${Date.now()}`));
    status(`▶ ${current.gloss || current.id} v${v.version}`);
  } catch (e) {
    status(`Δεν παίζει: ${e.message}`);
  }
}

async function act(action) {
  if (!current || !chosen) return;
  try {
    const r = await api(`/api/lexicon/sign/${encodeURIComponent(current.id)}/review`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ version: chosen.version, action, note: ($("note") || {}).value || "" }),
    });
    status(`${current.gloss || current.id} v${chosen.version}: ${STATUS[{ approve: "approved", reject: "rejected", needs_correction: "needs_correction" }[action]]}. ` +
      (r.plays ? `Παίζει: ${r.plays}` : "Δεν παίζει τίποτα· η λέξη συλλαβίζεται."));
    const id = current.id;
    await loadCounts();
    await loadList();
    await show(id);
  } catch (e) {
    status(`Σφάλμα: ${e.message}`);
  }
}

function step(d) {
  if (!rows.length) return;
  const i = Math.max(0, rows.findIndex((r) => current && r.id === current.id));
  const j = Math.min(rows.length - 1, Math.max(0, i + d));
  show(rows[j].id);
}

document.addEventListener("keydown", (e) => {
  const tag = e.target && e.target.tagName;
  if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") {
    if (e.key === "Escape") { e.preventDefault(); e.target.blur(); }
    return;
  }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const k = e.key.toLowerCase();
  if (k === "j" || e.key === "ArrowDown") { e.preventDefault(); step(1); }
  else if (k === "k" || e.key === "ArrowUp") { e.preventDefault(); step(-1); }
  else if (k === " ") { e.preventDefault(); play(chosen); }
  else if (k === "1") { e.preventDefault(); rateSign("good", true); }
  else if (k === "2") { e.preventDefault(); rateSign("wrong", true); }
  else if (k === "3") { e.preventDefault(); rateSign("unclear", true); }
  else if (k === "4") { e.preventDefault(); rateSign("close", true); }
  else if (k === "n") { e.preventDefault(); const n = $("signerNote"); if (n) n.focus(); }
  else if (k === "e") { e.preventDefault(); downloadCsv(); }
  else if (k === "a") act("approve");
  else if (k === "r") act("reject");
  else if (k === "c") act("needs_correction");
});

$("fSigner").onchange = renderList;
for (const id of ["fStatus", "fSource", "fDoubt"]) $(id).onchange = loadList;
let t = null;
$("fQ").oninput = () => { clearTimeout(t); t = setTimeout(loadList, 250); };
$("btnExportCsv").onclick = downloadCsv;
if ($("btnLoadTopList") && $("topListFile")) {
  $("btnLoadTopList").onclick = () => $("topListFile").click();
  $("topListFile").onchange = async (ev) => {
    const f = ev.target.files && ev.target.files[0];
    if (!f) return;
    try {
      const parsed = JSON.parse(await f.text());
      const list = parsePriorityList(parsed);
      if (!list.length) { status("Το αρχείο JSON δεν περιέχει λίστα νοημάτων."); return; }
      priorityList = list;
      if ($("btnClearTopList")) $("btnClearTopList").hidden = false;
      renderList();
      if (rows.length) await show(rows[0].id);
      status(`Φορτώθηκε λίστα Top-${list.length} (${rows.length} βρέθηκαν στη βιβλιοθήκη).`);
    } catch (err) {
      status(`Αδυναμία ανάγνωσης λίστας JSON: ${err.message}`);
    } finally {
      ev.target.value = "";
    }
  };
}
if ($("btnClearTopList")) {
  $("btnClearTopList").onclick = async () => {
    priorityList = null;
    $("btnClearTopList").hidden = true;
    renderList();
    if (rows.length) await show(rows[0].id);
  };
}
$("btnClearReviews").onclick = () => {
  if (!Object.keys(reviews).length) { status("Δεν υπάρχουν τοπικές αξιολογήσεις για εκκαθάριση."); return; }
  if (typeof window !== "undefined" && !window.confirm("Να διαγραφούν όλες οι τοπικές αξιολογήσεις αυτής της συνεδρίας; (Εξάγετε πρώτα CSV αν θέλετε αντίγραφο.)")) return;
  reviews = {};
  persistReviews();
  renderSignerVerdictState();
  renderList();
  status("Οι τοπικές αξιολογήσεις εκκαθαρίστηκαν.");
};

updateSignerSummary();

(async () => {
  try {
    if (await loadCounts()) {
      await loadList();
      if (!rows.length) { $("fStatus").value = ""; await loadList(); }
      if (rows.length) await show(rows[0].id);
    }
  } catch (e) {
    status(`Σφάλμα: ${e.message}`);
  }
})();
