/* EClassContentParser: reads Open eClass pages the student can already see, inside the student's own tab.
 *
 * Runs in the eClass tab (injected only when the student presses a button). Every request is a normal same-origin
 * GET that the student's browser would make by clicking a link; the browser attaches its own session, and nothing
 * here can read or send that session anywhere. Only GET pages of the same eClass, only listing pages and files.
 *
 * Built on URL patterns from the Open eClass source (gunet/openeclass, GPL), not on CSS classes, so it keeps
 * working across themes and versions:
 *   courses            {base}courses/{CODE}/
 *   document listing   {base}modules/document/index.php?course={CODE}[&openDir=/path]
 *   file               {base}modules/document/file.php/{CODE}/...
 *   external file      {base}modules/document/ext.php?course=...
 *   download blocked   {base}main/prevent_pdf.php?urlPr=...   (the lecturer disabled downloading: we respect it)
 */
(function () {
  "use strict";
  if (globalThis.SBParser && globalThis.SBParser.version === 1) return;

  const IMPORTABLE = ["pdf", "pptx", "docx", "txt", "md", "vtt", "srt"];
  const MAX_BYTES = 40 * 1024 * 1024;
  const LIMITS = { pages: 150, delayMs: 250 };

  class SessionExpired extends Error {}

  function baseUrl(loc) {
    const u = new URL(loc || location.href);
    const m = u.pathname.match(/^(.*?\/)(modules|main|courses)\//);
    return u.origin + (m ? m[1] : "/");
  }

  function sameOrigin(url, base) {
    try { return new URL(url, base).origin === new URL(base).origin; } catch (e) { return false; }
  }

  function text(el) { return (el && el.textContent || "").replace(/\s+/g, " ").trim(); }

  function looksLikeLogin(doc, url, base) {
    if (!sameOrigin(url, base)) return true;                       // redirected to the SSO / CAS server
    if (/login_form\.php|\/login\b|\/cas\//i.test(url)) return true;
    return !!doc.querySelector("input[type=password]");
  }

  function parseCourses(doc, base) {
    const found = new Map();
    for (const a of doc.querySelectorAll("a[href]")) {
      let u;
      try { u = new URL(a.getAttribute("href"), base); } catch (e) { continue; }
      if (!sameOrigin(u.href, base)) continue;
      const rel = u.pathname.slice(new URL(base).pathname.length);
      const m = rel.match(/^courses\/([A-Za-z0-9_\-]+)\/?(index\.php)?$/);
      if (!m) continue;
      const title = text(a) || a.getAttribute("title") || a.getAttribute("aria-label") || "";
      const prev = found.get(m[1]);
      if (!prev || title.length > prev.title.length) found.set(m[1], { code: m[1], title: title || m[1], url: u.origin + u.pathname });
    }
    return [...found.values()];
  }

  function extOf(name) { const m = /\.([A-Za-z0-9]{1,6})$/.exec(name || ""); return m ? m[1].toLowerCase() : ""; }

  function cellInfo(row) {
    let size = "", date = "";
    for (const td of row.querySelectorAll("td")) {
      const t = text(td);
      if (!size && /^\d[\d.,]*\s*(B|Bytes|KB|MB|GB|kB)$/i.test(t)) size = t;
      else if (!date && /\b\d{1,2}[\/.\-]\d{1,2}[\/.\-]\d{2,4}\b/.test(t) && t.length < 40) date = t;
    }
    return { size, date };
  }

  function parseDocuments(doc, base, code) {
    const out = { folders: [], files: [] };
    const rows = doc.querySelectorAll("table tbody tr");
    for (const row of rows) {
      if (row.classList.contains("not_visible")) continue;         // hidden by the lecturer
      for (const a of row.querySelectorAll("a[href]")) {
        const href = a.getAttribute("href");
        let u;
        try { u = new URL(href, base); } catch (e) { continue; }
        if (!sameOrigin(u.href, base)) continue;
        const path = u.pathname.slice(new URL(base).pathname.length);
        const title = text(a);
        if (!title) continue;
        const info = cellInfo(row);
        if (path === "modules/document/index.php" && u.searchParams.has("openDir") &&
            u.searchParams.get("course") === code && !u.searchParams.has("sort")) {
          out.folders.push({ title, dir: u.searchParams.get("openDir") });
          break;
        }
        if (path === "main/prevent_pdf.php") {
          const inner = u.searchParams.get("urlPr") || "";
          out.files.push({ title, url: new URL(inner || u.href, base).href, filename: title, ...info,
                           state: "restricted", reason: "Ο διδάσκων έχει απενεργοποιήσει τη λήψη. Άνοιξέ το στο eClass." });
          break;
        }
        if (path.startsWith("modules/document/ext.php")) {
          out.files.push({ title, url: u.href, filename: title, ...info, state: "external",
                           reason: "Εξωτερικός σύνδεσμος· θα κρατηθεί μόνο ο σύνδεσμος." });
          break;
        }
        if (path.startsWith(`modules/document/file.php/${code}/`)) {
          const filename = decodeURIComponent(u.pathname.split("/").pop() || title);
          const ext = extOf(filename) || extOf(title);
          const ok = IMPORTABLE.includes(ext);
          out.files.push({ title, url: u.origin + u.pathname, filename, ext, ...info,
                           state: ok ? "importable" : "unsupported",
                           reason: ok ? "" : `Ο τύπος .${ext || "?"} δεν υποστηρίζεται ακόμα· άνοιξέ το στο eClass.` });
          break;
        }
      }
    }
    return out;
  }

  // Lecturer names, as eClass prints them under the course title (a person icon followed by "Name Surname, ...").
  // Built on the icon, not on theme classes; anything that doesn't look like a list of names is ignored.
  // Every word capitalised ("Θανάσης Αυγερινός"), 2 to 4 words: menu texts like "Ο λογαριασμός μου" don't pass.
  const WORD = "[A-ZΑ-ΩΆΈΉΊΌΎΏΪΫ][A-Za-zΑ-Ωα-ωΆ-Ώά-ώϊϋΐΰ'\\-]*\\.?";
  const NAME = new RegExp("^" + WORD + "(\\s+" + WORD + "){1,3}$");
  // Never the student's own name: the user menu (header, nav, dropdowns, links, buttons) is skipped.
  const NOT_HERE = "header, nav, [role=menu], [role=navigation], .dropdown, .dropdown-menu, .navbar, a, button, form";
  function parseInstructors(doc) {
    const icons = doc.querySelectorAll('[class*="fa-user"], [class*="fa-chalkboard-user"], [class*="bi-person"]');
    for (const icon of icons) {
      if (/fa-users\b|fa-user-plus|fa-user-group|fa-user-gear|fa-user-circle/.test(icon.className || "")) continue;
      if (icon.closest(NOT_HERE)) continue;
      for (let el = icon.parentElement, depth = 0; el && depth < 3; el = el.parentElement, depth++) {
        const names = text(el).split(/\s*[,;·]\s*|\s+(?:και|and|&)\s+/).map(x => x.trim()).filter(Boolean);
        if (names.length && names.length <= 12 && names.every(n => NAME.test(n))) return names;
        if (text(el).length > 300) break;
      }
    }
    return [];
  }

  // Links to the university's lecture videos (Uniflix) anywhere on a course page.
  function parseVideoLinks(doc, base) {
    const out = new Set();
    for (const a of doc.querySelectorAll("a[href]")) {
      let u;
      try { u = new URL(a.getAttribute("href"), base); } catch (e) { continue; }
      if (u.protocol === "https:" && u.hostname === "uniflix.uoa.gr" && /^\/vod\/(search|player)/.test(u.pathname)) out.add(u.href);
    }
    return [...out].slice(0, 20);
  }

  // The course home, links and video pages: who teaches it and where its recorded lectures are.
  async function courseFacts(code) {
    const base = baseUrl();
    const facts = { instructors: [], video_links: [] };
    const links = new Set();
    for (const page of [`courses/${encodeURIComponent(code)}/`, `modules/link/index.php?course=${encodeURIComponent(code)}`,
                        `modules/video/index.php?course=${encodeURIComponent(code)}`]) {
      let doc;
      try { doc = await fetchDoc(base + page, base); } catch (e) { if (e instanceof SessionExpired) throw e; continue; }
      if (!facts.instructors.length) facts.instructors = parseInstructors(doc);
      parseVideoLinks(doc, base).forEach(u => links.add(u));
      await sleep(LIMITS.delayMs);
    }
    facts.video_links = [...links].slice(0, 20);
    return facts;
  }

  const sleep = ms => new Promise(r => setTimeout(r, ms));

  async function fetchDoc(url, base) {
    if (!sameOrigin(url, base)) throw new Error("Μόνο σελίδες του ίδιου eClass.");
    const res = await fetch(url, { credentials: "same-origin", redirect: "follow" });
    if (res.status === 401 || res.status === 403) throw new SessionExpired("Δεν έχεις πρόσβαση ή έληξε η σύνδεση.");
    if (!res.ok) throw new Error(`eClass: ${res.status}`);
    const html = await res.text();
    const doc = new DOMParser().parseFromString(html, "text/html");
    if (looksLikeLogin(doc, res.url, base)) throw new SessionExpired("Η σύνδεσή σου στο eClass έληξε. Συνδέσου ξανά.");
    return doc;
  }

  async function discoverCourses() {
    const base = baseUrl();
    let courses = parseCourses(document, base);
    for (const page of ["main/portfolio.php", "main/my_courses.php"]) {
      if (courses.length) break;
      try { courses = parseCourses(await fetchDoc(base + page, base), base); }
      catch (e) { if (e instanceof SessionExpired) throw e; }
    }
    return { base, institution: new URL(base).host, courses };
  }

  async function scanCourse(code, title) {
    const base = baseUrl();
    const queue = [{ dir: "", section: "" }];
    const seen = new Set();
    const files = [];
    let pages = 0, truncated = false;
    while (queue.length) {
      const { dir, section } = queue.shift();
      if (seen.has(dir)) continue;
      seen.add(dir);
      if (pages >= LIMITS.pages) { truncated = true; break; }
      const url = `${base}modules/document/index.php?course=${encodeURIComponent(code)}` +
                  (dir ? `&openDir=${encodeURIComponent(dir)}` : "");
      const doc = await fetchDoc(url, base);
      pages++;
      const got = parseDocuments(doc, base, code);
      for (const f of got.files) files.push({ ...f, section: section || "Έγγραφα" });
      for (const f of got.folders) {
        if (!seen.has(f.dir)) queue.push({ dir: f.dir, section: (section ? section + " / " : "") + f.title });
      }
      await sleep(LIMITS.delayMs);
    }
    const uniq = new Map(files.map(f => [f.url, f]));
    const facts = await courseFacts(code);
    return { code, title, files: [...uniq.values()], pages, truncated, ...facts };
  }

  async function fetchFile(url) {
    const base = baseUrl();
    if (!sameOrigin(url, base)) throw new Error("Μόνο αρχεία του ίδιου eClass.");
    const res = await fetch(url, { credentials: "same-origin", redirect: "follow" });
    if (!sameOrigin(res.url, base)) throw new SessionExpired("Η σύνδεσή σου στο eClass έληξε. Συνδέσου ξανά.");
    if (!res.ok) throw new Error(`eClass: ${res.status}`);
    const type = (res.headers.get("content-type") || "").toLowerCase();
    const len = Number(res.headers.get("content-length") || 0);
    if (len > MAX_BYTES) throw new Error("Πολύ μεγάλο αρχείο (πάνω από 40 MB).");
    const buf = new Uint8Array(await res.arrayBuffer());
    if (buf.length > MAX_BYTES) throw new Error("Πολύ μεγάλο αρχείο (πάνω από 40 MB).");
    if (type.includes("text/html") && /<input[^>]+type=["']?password/i.test(new TextDecoder().decode(buf.slice(0, 200000))))
      throw new SessionExpired("Η σύνδεσή σου στο eClass έληξε. Συνδέσου ξανά.");
    let bin = "";
    for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
    return { b64: btoa(bin), size: buf.length, type };
  }

  async function run(fn, ...args) {
    try { return { ok: true, value: await fn(...args) }; }
    catch (e) { return { ok: false, expired: e instanceof SessionExpired, error: String(e && e.message || e) }; }
  }

  globalThis.SBParser = { version: 1, IMPORTABLE, LIMITS, baseUrl, parseCourses, parseDocuments, looksLikeLogin,
                          parseInstructors, parseVideoLinks,
                          discoverCourses, scanCourse, fetchFile, run };
})();
