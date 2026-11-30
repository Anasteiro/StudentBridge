/* EClassBrowserConnector: runs the student's chosen actions and sends ONLY the chosen files and their origin to the
 * StudentBridge server on this computer. It has no "cookies" permission, never reads the eClass session, and never
 * sends passwords or cookies anywhere. eClass pages are read inside the student's own tab (see eclass_parser.js).
 */
const DEFAULT_BACKEND = "http://127.0.0.1:8100";
const PARSER = ["src/eclass_parser.js"];
const DELOS = ["src/delos_reader.js"];

async function settings() {
  const s = await chrome.storage.local.get(["backend", "token"]);
  return { backend: s.backend || DEFAULT_BACKEND, token: s.token || "" };
}

async function api(path, opts = {}) {
  const { backend, token } = await settings();
  if (!token && path !== "/api/connect/pair") throw new Error("Δεν έχει γίνει σύνδεση με το StudentBridge.");
  const headers = Object.assign({}, opts.headers || {});
  if (token) headers.Authorization = "Bearer " + token;
  let res;
  try {
    res = await fetch(backend + path, Object.assign({}, opts, { headers, credentials: "omit" }));
  } catch (e) {
    throw new Error("Το StudentBridge δεν απαντά. Είναι ανοιχτό (start.bat / start.command);");
  }
  const body = await res.json().catch(() => ({}));
  if (res.status === 401) { await chrome.storage.local.remove("token"); }
  if (!res.ok) throw new Error(body.detail || `StudentBridge: ${res.status}`);
  return body;
}

const json = body => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

async function inTab(tabId, files, name, args) {
  await chrome.scripting.executeScript({ target: { tabId }, files });
  const [r] = await chrome.scripting.executeScript({
    target: { tabId },
    func: (lib, fn, a) => globalThis[lib].run ? globalThis[lib].run(globalThis[lib][fn], ...a) :
      globalThis[lib][fn](...a).then(v => ({ ok: true, value: v }), e => ({ ok: false, error: String(e.message || e) })),
    args: [files === PARSER ? "SBParser" : "SBDelos", name, args || []],
  });
  const out = r && r.result;
  if (!out) throw new Error("Δεν ήταν δυνατή η ανάγνωση της σελίδας.");
  if (!out.ok) { const e = new Error(out.error); e.expired = !!out.expired; throw e; }
  return out.value;
}

async function setJob(patch) {
  const { job } = await chrome.storage.session.get("job");
  await chrome.storage.session.set({ job: Object.assign({}, job || {}, patch) });
}

function b64ToBlob(b64, type) {
  const bin = atob(b64);
  const u8 = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  return new Blob([u8], { type: type || "application/octet-stream" });
}

async function scan(tabId, chosen, institution) {
  const courses = [];
  for (const c of chosen) {
    await setJob({ state: "scanning", label: `Σάρωση: ${c.title}` });
    const r = await inTab(tabId, PARSER, "scanCourse", [c.code, c.title]);
    courses.push(Object.assign({ url: c.url }, r));
  }
  const status = await api("/api/connect/eclass/status", json({
    institution,
    courses: courses.map(c => ({ code: c.code, title: c.title, url: c.url,
      instructors: c.instructors || [], video_links: c.video_links || [],
      items: c.files.map(f => ({ url: f.url, date: f.date || "", size: f.size || "" })) })),
  }));
  courses.forEach((c, i) => c.files.forEach((f, j) => { f.status = status.courses[i].items[j]; }));
  await chrome.storage.session.set({ scan: { institution, courses, at: Date.now() } });
  await setJob({ state: "scanned", label: "" });
  return courses;
}

async function runImport(tabId, institution, items) {
  const results = [];
  await setJob({ state: "importing", total: items.length, done: 0, results, label: "" });
  for (const it of items) {
    const meta = { institution, course_code: it.course_code, course_title: it.course_title, course_url: it.course_url,
                   title: it.title, filename: it.filename, url: it.url, section: it.section, date: it.date || "",
                   size: it.size || "" };
    let r;
    try {
      if (it.state === "importable") {
        const f = await inTab(tabId, PARSER, "fetchFile", [it.url]);
        const fd = new FormData();
        fd.append("meta", JSON.stringify(meta));
        fd.append("file", b64ToBlob(f.b64, f.type), it.filename);
        const out = await api("/api/connect/eclass/import", { method: "POST", body: fd });
        r = { title: it.title, ok: true, outcome: out.outcome };
      } else {
        const kind = it.state === "restricted" ? "restricted" : it.state === "external" ? "external" : "link";
        await api("/api/connect/eclass/link", json({ institution, course_code: it.course_code,
          course_title: it.course_title, course_url: it.course_url, title: it.title, url: it.url,
          section: it.section, kind, note: it.reason || "" }));
        r = { title: it.title, ok: true, outcome: "link" };
      }
    } catch (e) {
      r = { title: it.title, ok: false, error: e.message, expired: !!e.expired };
      if (e.expired) { results.push(r); await setJob({ state: "expired", results, label: e.message }); return; }
    }
    results.push(r);
    await setJob({ done: results.length, results });
  }
  await setJob({ state: "done", results });
}

chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
  (async () => {
    switch (msg.type) {
      case "pair": {
        const backend = (msg.backend || DEFAULT_BACKEND).replace(/\/+$/, "");
        if (!/^http:\/\/(127\.0\.0\.1|localhost):\d+$/.test(backend))
          throw new Error("Το StudentBridge τρέχει μόνο σε αυτόν τον υπολογιστή (http://127.0.0.1:8100).");
        await chrome.storage.local.set({ backend });
        const out = await api("/api/connect/pair", json({ code: msg.code, label: "StudentBridge Connector" }));
        await chrome.storage.local.set({ token: out.token });
        return { ok: true };
      }
      case "unpair":
        await chrome.storage.local.remove("token");
        await chrome.storage.session.clear();
        return { ok: true };
      case "ping": {
        const { backend, token } = await settings();
        if (!token) return { paired: false, backend };
        try { await api("/api/connect/ping"); return { paired: true, backend }; }
        catch (e) { return { paired: false, backend, error: e.message }; }
      }
      case "discover":
        return await inTab(msg.tabId, PARSER, "discoverCourses", []);
      case "scan":
        await chrome.storage.session.remove("scan");
        scan(msg.tabId, msg.courses, msg.institution).catch(e => setJob({ state: e.expired ? "expired" : "error", label: e.message }));
        return { started: true };
      case "import":
        runImport(msg.tabId, msg.institution, msg.items).catch(e => setJob({ state: "error", label: e.message }));
        return { started: true };
      case "delos": {
        const lec = await inTab(msg.tabId, DELOS, "readLecture", []);
        if (msg.course) lec.course = msg.course;
        const out = await api("/api/connect/delos/lecture", json(lec));
        return { ok: true, captions: !!out.captions, title: lec.title };
      }
      case "reset":
        await chrome.storage.session.clear();
        return { ok: true };
      default:
        throw new Error("unknown message");
    }
  })().then(v => reply({ ok: true, value: v }), e => reply({ ok: false, error: e.message }));
  return true;
});
