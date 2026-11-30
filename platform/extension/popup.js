/* Popup: the student stays in control. Find courses -> choose -> scan -> choose files -> import. */
"use strict";
const view = document.getElementById("view");
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const send = msg => new Promise((res, rej) => chrome.runtime.sendMessage(msg, r =>
  chrome.runtime.lastError ? rej(new Error(chrome.runtime.lastError.message)) : r && r.ok ? res(r.value) : rej(new Error(r ? r.error : "?"))));

let tab = null, backend = "http://127.0.0.1:8100", discovered = null;
const BADGE = { new: ["Νέο", "b-new"], changed: ["Άλλαξε", "b-changed"], same: ["Υπάρχει ήδη", "b-same"] };

function show(html) { view.innerHTML = html; }
function error(msg) { return `<p class="error" role="alert">${esc(msg)}</p>`; }

async function start() {
  const forced = new URLSearchParams(location.search).get("tab");   // used by the automated test only
  [tab] = forced ? [await chrome.tabs.get(Number(forced))] : await chrome.tabs.query({ active: true, currentWindow: true });
  const st = await send({ type: "ping" }).catch(e => ({ paired: false, error: e.message }));
  backend = st.backend || backend;
  document.getElementById("unpair").hidden = !st.paired;
  if (!st.paired) return pairView(st.error && st.error.includes("δεν απαντά") ? st.error : "");
  const { job, scan } = await chrome.storage.session.get(["job", "scan"]);
  if (job && ["importing", "scanning"].includes(job.state)) { poll(); return progressView(job); }
  const onDelos = tab && tab.url && /delos/i.test(new URL(tab.url).host);
  if (!onDelos && job && job.results && ["done", "expired"].includes(job.state)) return doneView(job);
  if (!onDelos && scan && scan.courses) return resultsView(scan);
  if (job && !job.results && ["expired", "error"].includes(job.state)) { await send({ type: "reset" }); return homeView(job.label); }
  homeView();
}

function pairView(msg) {
  show(`<h2>Σύνδεση με το StudentBridge</h2>
    <p>Άνοιξε το StudentBridge σε αυτόν τον υπολογιστή → <b>Τα μαθήματά μου</b> → <b>Σύνδεση eClass</b>, και γράψε εδώ τον κωδικό που βλέπεις.</p>
    ${msg ? error(msg) : ""}
    <label class="field" for="code">Κωδικός σύνδεσης</label>
    <input type="text" id="code" autocomplete="off" spellcheck="false" placeholder="π.χ. K7M2QX9P" maxlength="12">
    <details><summary>Ρυθμίσεις</summary><div style="padding:0 8px 8px">
      <label class="field" for="backend">Διεύθυνση StudentBridge</label>
      <input type="text" id="backend" value="${esc(backend)}"></div></details>
    <div class="row"><button class="primary" id="pair">Σύνδεση</button></div><div id="msg"></div>`);
  document.getElementById("pair").onclick = async () => {
    const code = document.getElementById("code").value.trim();
    try {
      await send({ type: "pair", code, backend: document.getElementById("backend").value.trim() });
      start();
    } catch (e) { document.getElementById("msg").innerHTML = error(e.message); }
  };
  document.getElementById("code").focus();
}

function homeView(msg) {
  const host = tab && tab.url ? new URL(tab.url).host : "";
  const delos = /delos/i.test(host);
  show(`${msg ? error(msg) : ""}
    ${delos ? `<h2>Διάλεξη Delos</h2>
      <p>Πρόσθεσε αυτή τη διάλεξη στο StudentBridge. Το βίντεο μένει στο Delos· κρατάμε τον σύνδεσμο και τους υπότιτλους, αν η σελίδα τους δίνει.</p>
      <label class="field" for="course">Μάθημα (προαιρετικό)</label><input type="text" id="course" maxlength="200">
      <div class="row"><button class="primary" id="delos">Πρόσθεσε τη διάλεξη</button></div>`
    : `<h2>Τα μαθήματά σου στο eClass</h2>
      <p>Συνδέσου στο eClass όπως πάντα, μείνε σε αυτή την καρτέλα και πάτα το κουμπί. Θα δούμε μόνο ό,τι βλέπεις ήδη εσύ.</p>
      <p class="note">Τρέχουσα σελίδα: ${esc(host || "—")}</p>
      <div class="row"><button class="primary" id="discover">Βρες τα μαθήματά μου</button></div>`}
    <div id="msg"></div>`);
  const d = document.getElementById("discover");
  if (d) d.onclick = discover;
  const l = document.getElementById("delos");
  if (l) l.onclick = async () => {
    l.disabled = true;
    try {
      const r = await send({ type: "delos", tabId: tab.id, course: document.getElementById("course").value.trim() });
      show(`<h2>Έγινε ✓</h2><p>Η διάλεξη «${esc(r.title)}» προστέθηκε${r.captions ? " μαζί με τους υπότιτλους" : " (χωρίς υπότιτλους: η σελίδα δεν τους έδινε)"}.</p>
        <div class="row"><button class="secondary" id="open">Άνοιξε το StudentBridge</button></div>`);
      document.getElementById("open").onclick = openLibrary;
    } catch (e) { l.disabled = false; document.getElementById("msg").innerHTML = error(e.message); }
  };
}

async function discover() {
  show(`<p>Ψάχνω τα μαθήματά σου…</p>`);
  try {
    discovered = await send({ type: "discover", tabId: tab.id });
  } catch (e) {
    return homeView(/Cannot access|permission/i.test(e.message)
      ? "Δεν έχω άδεια για αυτή τη σελίδα. Άνοιξε το eClass του ιδρύματός σου και πάτα ξανά."
      : e.message);
  }
  if (!discovered.courses.length)
    return homeView("Δεν βρέθηκαν μαθήματα. Είσαι συνδεδεμένος/η στο eClass; Άνοιξε τη σελίδα «Τα μαθήματά μου» και ξαναδοκίμασε.");
  show(`<h2>Βρέθηκαν ${discovered.courses.length} μαθήματα</h2>
    <p>Διάλεξε ποια θα σαρώσουμε για υλικό.</p>
    <div class="row"><button class="link" id="all">Όλα</button><button class="link" id="none">Κανένα</button></div>
    <ul class="list">${discovered.courses.map((c, i) => `<li><input type="checkbox" id="c${i}" data-i="${i}">
      <label class="grow" for="c${i}">${esc(c.title)} <span class="sec">${esc(c.code)}</span></label></li>`).join("")}</ul>
    <div class="row"><button class="primary" id="scan">Σάρωση υλικού</button></div><div id="msg"></div>`);
  const boxes = [...view.querySelectorAll("input[type=checkbox]")];
  document.getElementById("all").onclick = () => boxes.forEach(b => b.checked = true);
  document.getElementById("none").onclick = () => boxes.forEach(b => b.checked = false);
  document.getElementById("scan").onclick = async () => {
    const chosen = boxes.filter(b => b.checked).map(b => discovered.courses[b.dataset.i]);
    if (!chosen.length) return document.getElementById("msg").innerHTML = error("Διάλεξε τουλάχιστον ένα μάθημα.");
    await send({ type: "scan", tabId: tab.id, courses: chosen, institution: discovered.institution });
    poll();
  };
}

function progressView(job) {
  const pct = job.total ? Math.round(100 * (job.done || 0) / job.total) : 0;
  show(`<h2>${job.state === "scanning" ? "Σάρωση…" : "Εισαγωγή…"}</h2>
    <p>${esc(job.label || (job.total ? `${job.done || 0} από ${job.total}` : ""))}</p>
    ${job.total ? `<progress max="100" value="${pct}"></progress>` : `<progress></progress>`}
    <p class="note">Μην κλείσεις την καρτέλα του eClass μέχρι να τελειώσει.</p>`);
}

function poll() {
  const t = setInterval(async () => {
    const { job, scan } = await chrome.storage.session.get(["job", "scan"]);
    if (!job) return;
    if (job.state === "scanned" && scan) { clearInterval(t); return resultsView(scan); }
    if (["done", "expired"].includes(job.state) && job.results) { clearInterval(t); return doneView(job); }
    if (job.state === "expired") { clearInterval(t); await send({ type: "reset" }); return homeView(job.label); }
    if (job.state === "error") { clearInterval(t); await send({ type: "reset" }); return homeView(job.label); }
    progressView(job);
  }, 400);
}

function itemBadge(f) {
  if (f.state === "restricted") return `<span class="badge b-off" title="${esc(f.reason)}">Μόνο σύνδεσμος</span>`;
  if (f.state === "external") return `<span class="badge b-off" title="${esc(f.reason)}">Εξωτερικό</span>`;
  if (f.state === "unsupported") return `<span class="badge b-off" title="${esc(f.reason)}">Δεν υποστηρίζεται</span>`;
  const [t, c] = BADGE[f.status] || BADGE.new;
  return `<span class="badge ${c}">${t}</span>`;
}

function resultsView(scan) {
  let n = 0;
  const html = scan.courses.map((c, ci) => {
    const rows = c.files.map((f, fi) => {
      const pick = f.state !== "unsupported" && f.status !== "same";
      const id = `f${ci}_${fi}`;
      n++;
      return `<li><input type="checkbox" id="${id}" data-c="${ci}" data-f="${fi}" ${pick ? "checked" : ""} ${f.state === "unsupported" ? "disabled" : ""}>
        <label class="grow" for="${id}">${esc(f.title)}<br><span class="sec">${esc(f.section)}${f.size ? " · " + esc(f.size) : ""}</span></label>${itemBadge(f)}</li>`;
    }).join("");
    return `<details open><summary>${esc(c.title)} (${c.files.length})</summary>
      ${c.truncated ? `<p class="note" style="padding:0 8px">Πολλοί φάκελοι: σαρώθηκαν οι πρώτες ${c.pages} σελίδες.</p>` : ""}
      <ul class="list">${rows || `<li class="note">Δεν βρέθηκε υλικό στα «Έγγραφα».</li>`}</ul></details>`;
  }).join("");
  show(`<h2>Διάλεξε τι θα έρθει στο StudentBridge</h2>
    <p class="note">«Μόνο σύνδεσμος»: ο διδάσκων δεν επιτρέπει λήψη, οπότε κρατάμε μόνο τον σύνδεσμο προς το eClass.</p>
    ${html}
    <div class="row"><button class="primary" id="go">Εισαγωγή</button><button class="secondary" id="back">Πίσω</button></div><div id="msg"></div>`);
  document.getElementById("back").onclick = async () => { await send({ type: "reset" }); homeView(); };
  document.getElementById("go").onclick = async () => {
    const items = [...view.querySelectorAll("input[type=checkbox]:checked")].map(b => {
      const c = scan.courses[b.dataset.c], f = c.files[b.dataset.f];
      return Object.assign({}, f, { course_code: c.code, course_title: c.title, course_url: c.url || "" });
    });
    if (!items.length) return document.getElementById("msg").innerHTML = error("Δεν διάλεξες τίποτα.");
    await send({ type: "import", tabId: tab.id, institution: scan.institution, items });
    poll();
  };
}

function doneView(job) {
  const res = job.results || [];
  const count = k => res.filter(r => r.ok && r.outcome === k).length;
  const bad = res.filter(r => !r.ok);
  show(`<h2>${job.state === "expired" ? "Η σύνδεση στο eClass έληξε" : "Έτοιμο ✓"}</h2>
    ${job.state === "expired" ? error("Συνδέσου ξανά στο eClass στην ίδια καρτέλα και ξαναδοκίμασε. Όσα ήρθαν ήδη έχουν κρατηθεί.") : ""}
    <ul class="list">
      <li class="grow">Νέα αρχεία: <b>${count("new")}</b></li>
      <li class="grow">Ενημερωμένα: <b>${count("updated")}</b></li>
      <li class="grow">Ίδια με πριν: <b>${count("same")}</b></li>
      <li class="grow">Σύνδεσμοι: <b>${count("link")}</b></li>
    </ul>
    ${bad.length ? `<h2 style="margin-top:10px">Δεν ήρθαν (${bad.length})</h2><ul class="list">${bad.map(r =>
      `<li class="grow">${esc(r.title)}<br><span class="sec">${esc(r.error)}</span></li>`).join("")}</ul>
      <p class="note">Αυτά μπορείς να τα κατεβάσεις από το eClass και να τα ανεβάσεις στο StudentBridge.</p>` : ""}
    <div class="row"><button class="primary" id="open">Άνοιξε το StudentBridge</button><button class="secondary" id="again">Νέα σάρωση</button></div>`);
  document.getElementById("open").onclick = openLibrary;
  document.getElementById("again").onclick = async () => { await send({ type: "reset" }); homeView(); };
}

function openLibrary() { chrome.tabs.create({ url: backend + "/library" }); }

document.getElementById("unpair").onclick = async () => { await send({ type: "unpair" }); start(); };
start();
