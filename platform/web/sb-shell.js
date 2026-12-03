/* StudentBridge shell (UX1: restored ClearNotes light top-bar design):
   Top bar with brand + simple pill tabs, shared profile (SPEC §4), keyboard commands (SPEC §8), onboarding,
   and FacePilot loader. Every page: <body class="sb" data-page="…">, <main id="main">, and sb-shell.js. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement, page = doc.body.getAttribute("data-page") || "";
  var CACHE = "sb.look";          // theme, text size, reading font only: to paint the right colours before the server answers
  var dark = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : null;
  var motion = window.matchMedia ? matchMedia("(prefers-reduced-motion: reduce)") : null;

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
    return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]; }); }

  /* ---------------------------------------------------------------- look */
  function applyLook(p) {
    var t = p.theme || "auto";
    root.setAttribute("data-theme", t === "auto" ? (dark && dark.matches ? "dark" : "light") : t);
    root.setAttribute("data-reading", p.reading_profile || "clean");
    root.style.setProperty("--scale", String(p.font_scale || 1));
    root.setAttribute("data-motion", p.reduce_motion ? "off" : "on");
    try { localStorage.setItem(CACHE, JSON.stringify({theme: t, font_scale: p.font_scale, reading_profile: p.reading_profile,
                                                     reduce_motion: !!p.reduce_motion})); } catch (e) {}
  }

  /* ---------------------------------------------------------------- calm motion (UX8)
     Page switches cross-fade (CSS @view-transition) with the top bar held still; «Λιγότερη κίνηση» or the system
     setting skips every transition. collapse(): a short fade before hiding something, never moving focus. */
  function motionOff() { return root.getAttribute("data-motion") === "off" || !!(motion && motion.matches); }
  function skipIfCalm(e) { if (e.viewTransition && motionOff()) e.viewTransition.skipTransition(); }
  window.addEventListener("pageswap", skipIfCalm);
  window.addEventListener("pagereveal", skipIfCalm);
  function collapse(el, done) {
    if (!el || el.hidden) { if (done) done(); return; }
    if (motionOff()) { el.hidden = true; if (done) done(); return; }
    el.classList.add("sb-leaving");
    setTimeout(function () { el.classList.remove("sb-leaving"); el.hidden = true; if (done) done(); }, 170);
  }

  /* ---------------------------------------------------------------- top bar (old ClearNotes design) */
  function navLink(href, key, label) {
    return '<a href="' + href + '"' + (page === key ? ' aria-current="page"' : "") + ">" + esc(label) + "</a>";
  }

  var curLang = root.getAttribute("data-lang") === "el" ? "el" : "en";
  var ROUTES = Object.freeze({facepilotDownload: "/facepilot/download"});
  var isWs = doc.body.classList.contains("ws");
  var top = doc.createElement("header");
  top.className = "top" + (isWs ? " top-ws" : "");
  top.innerHTML =
    '<a class="brand" href="/">' +
      '<img class="brand-mark" src="/static/brand/logo-icon.svg" width="32" height="32" alt="">' +
      '<div><span class="name">StudentBridge</span>' +
      (isWs ? "" : '<span class="tag">Προσβασιμότητα για κάθε φοιτητή</span>') +
      "</div></a>" +
    '<nav class="tools-nav" aria-label="Κύρια πλοήγηση">' +
      navLink("/", "home", "Αρχική") +
      navLink("/library", "library", "Τα μαθήματά μου") +
      navLink("/clearnotes", "clearnotes", "ClearNotes") +
      navLink(ROUTES.facepilotDownload, "facepilot-download", "FacePilot") +
      navLink("/insights", "insights", "Για διδάσκοντες") +
      navLink("/settings", "settings", "Ρυθμίσεις") +
    "</nav>" +
    '<div class="top-right">' +
      '<ul class="top-status" aria-label="Κατάσταση τοπικών εργαλείων">' +
        '<li><span class="dot" id="st-ai"></span><span class="name">AI</span><span class="val" id="st-ai-v">…</span></li>' +
        '<li><span class="dot" id="st-sign"></span><span class="name">ΕΝΓ</span><span class="val" id="st-sign-v">…</span></li>' +
        '<li><span class="dot" id="st-fp"></span><span class="name">FacePilot</span><span class="val" id="st-fp-v">…</span></li>' +
      "</ul>" +
    "</div>" +
    // interface language: English by default, Greek on request (sb-i18n.js does the work)
    '<div class="lang-switch" role="group" aria-label="Language / Γλώσσα" translate="no">' +
      '<button type="button" lang="en" data-lang="en" aria-pressed="' + (curLang === "en") + '">EN<span class="sr-only">, English</span></button>' +
      '<button type="button" lang="el" data-lang="el" aria-pressed="' + (curLang === "el") + '">ΕΛ<span class="sr-only">, Ελληνικά</span></button>' +
    "</div>";

  top.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".lang-switch button");
    if (!b || b.getAttribute("aria-pressed") === "true") return;
    var next = b.getAttribute("data-lang");
    if (window.StudentBridge && window.StudentBridge.setLang) window.StudentBridge.setLang(next);
    else { try { localStorage.setItem("sb.lang", next); } catch (err) {} location.reload(); }
  });
  var skip = doc.querySelector(".skip");
  doc.body.insertBefore(top, skip ? skip.nextSibling : doc.body.firstChild);

  if (!isWs) {
    var foot = doc.createElement("footer");
    foot.className = "sb-foot";
    foot.innerHTML =
      '<div class="sb-foot-in">' +
        '<p class="sb-foot-note">StudentBridge · όλα τρέχουν τοπικά σε αυτόν τον υπολογιστή.</p>' +
        '<nav class="sb-foot-links" aria-label="Πληροφορίες">' +
          '<a href="/how"' + (page === "how" ? ' aria-current="page"' : "") + ">Πώς δουλεύει</a>" +
          '<a href="/privacy"' + (page === "privacy" ? ' aria-current="page"' : "") + ">Απόρρητο</a>" +
          '<details class="keys"><summary>Συντομεύσεις</summary><dl>' +
            "<dt><kbd>J</kbd> <kbd>K</kbd></dt><dd>επόμενο / προηγούμενο</dd>" +
            "<dt><kbd>Space</kbd></dt><dd>αναπαραγωγή / παύση</dd>" +
            "<dt><kbd>S</kbd></dt><dd>νοηματική</dd>" +
            "<dt><kbd>A</kbd></dt><dd>προσαρμοσμένες σημειώσεις</dd>" +
            "<dt><kbd>Q</kbd></dt><dd>ρώτα τη διάλεξη</dd>" +
            "<dt><kbd>Esc</kbd></dt><dd>πίσω / διακοπή FacePilot</dd>" +
            "<dt><kbd>Alt</kbd>+<kbd>P</kbd></dt><dd>παύση FacePilot</dd>" +
          "</dl></details>" +
        "</nav>" +
      "</div>";
    doc.body.appendChild(foot);
  }

  function tool(id, state, text) {
    var d = doc.getElementById(id), v = doc.getElementById(id + "-v");
    if (d) d.setAttribute("data-state", state);
    if (v) v.textContent = text;
  }

  /* ---------------------------------------------------------------- profile */
  var SB = window.StudentBridge = window.StudentBridge || {};
  SB.routes = ROUTES;
  SB.esc = esc;
  SB.applyLook = applyLook;
  SB.collapse = collapse;
  SB.profile = null;
  function broadcast(p) {
    SB.profile = window.StudentBridgeProfile = p;
    applyLook(p);
    tool("st-fp", p.facepilot && p.facepilot.enabled ? "on" : "off", p.facepilot && p.facepilot.enabled ? "ενεργό" : "ανενεργό");
    window.dispatchEvent(new CustomEvent("sb:profile", {detail: p}));
  }
  SB.saveProfile = function (patch) {
    return fetch("/api/profile", {method: "PUT", headers: {"Content-Type": "application/json"}, body: JSON.stringify(patch)})
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (p) { broadcast(p); return p; });
  };
  SB.ready = fetch("/api/profile").then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
    .then(function (p) { broadcast(p); return p; })
    .catch(function () {
      var p = {theme: "auto", font_scale: 1, reading_profile: "clean", needs: [], sign: {}, facepilot: {}, onboarded: true};
      broadcast(p);
      return p;
    });
  // FacePilot saves its calibration and on/off through this event (facepilot/src/loader.js)
  window.addEventListener("sb:profile-patch", function (e) { if (e.detail) SB.saveProfile(e.detail); });
  if (dark) dark.addEventListener("change", function () { if (SB.profile) applyLook(SB.profile); });

  /* ---------------------------------------------------------------- status of the tools */
  fetch("/api/status").then(function (r) { return r.json(); }).then(function (st) {
    if (st.llm === "on") tool("st-ai", "on", "έτοιμο");
    else if (st.llm === "off") tool("st-ai", "off", "κλειστό");
    else tool("st-ai", "warn", "κανόνες");
  }).catch(function () { tool("st-ai", "warn", "εκτός"); });
  SB.checkSign = function () {
    return fetch("/api/sign/status").then(function (r) { return r.json(); }).then(function (s) {
      tool("st-sign", s.available ? "on" : "off", s.available ? "έτοιμη" : "κλειστή");
      return s;
    }).catch(function () { tool("st-sign", "off", "κλειστή"); return {available: false}; });
  };
  SB.sign = SB.checkSign();

  /* ---------------------------------------------------------------- commands (SPEC §8) */
  var KEYS = {j: "next", k: "prev", " ": "play-pause", enter: "select", escape: "back", s: "toggle-sign", a: "toggle-adapted"};
  function typing(el) {
    if (!el) return false;
    var t = el.tagName;
    return el.isContentEditable || t === "TEXTAREA" || t === "SELECT" ||
      (t === "INPUT" && !/^(checkbox|radio|button|submit|range)$/.test(el.type));
  }
  function targets() {
    var marked = Array.prototype.slice.call(doc.querySelectorAll("[data-sb-target]"));
    var list = marked.length ? marked : Array.prototype.slice.call(doc.querySelectorAll("main a[href], main button, main [tabindex='0']"));
    return list.filter(function (el) { return !el.disabled && el.offsetParent !== null; });
  }
  function moveFocus(step) {
    var list = targets();
    if (!list.length) return;
    var i = list.indexOf(doc.activeElement);
    var next = list[i < 0 ? (step > 0 ? 0 : list.length - 1) : (i + step + list.length) % list.length];
    next.focus();
    if (next.scrollIntoView) next.scrollIntoView({block: "nearest", behavior: motion && motion.matches ? "auto" : "smooth"});
  }
  function fallback(action) {
    var el = doc.activeElement;
    if (action === "next") moveFocus(1);
    else if (action === "prev") moveFocus(-1);
    else if (action === "select" && el && el !== doc.body && el.click) el.click();
    else if (action === "back") { if (el && el !== doc.body && el.blur) el.blur(); }
    else if (action === "scroll-down") window.scrollBy({top: innerHeight * 0.4});
    else if (action === "scroll-up") window.scrollBy({top: -innerHeight * 0.4});
  }
  SB.command = function (action, source) {
    var ev = new CustomEvent("sb:command", {detail: {action: action, source: source || "keyboard"}, cancelable: true});
    if (window.dispatchEvent(ev)) fallback(action);
  };
  doc.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented || typing(e.target)) return;
    if (doc.querySelector("dialog[open]")) return;
    var action = KEYS[e.key.toLowerCase()];
    if (!action) return;
    var onControl = e.target && e.target !== doc.body && /^(BUTTON|A|INPUT|SUMMARY)$/.test(e.target.tagName);
    if ((action === "select" || action === "play-pause") && onControl) return;   // let buttons and links work as usual
    if (action === "back" && doc.querySelector("details[open].keys")) return;
    e.preventDefault();
    SB.command(action, "keyboard");
  });

  /* ---------------------------------------------------------------- Onboarding (first run when profile.onboarded === false) */
  var ob = doc.createElement("script");
  ob.src = "/static/sb-onboarding.js";
  doc.head.appendChild(ob);

  /* ---------------------------------------------------------------- FacePilot: starts only if the profile says so */
  var fp = doc.createElement("script");
  fp.type = "module";
  fp.src = "/facepilot/src/loader.js";
  doc.head.appendChild(fp);
})();
