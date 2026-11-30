/* StudentBridge reader: settings, reading ruler, one-section-at-a-time, read aloud in Greek, feedback.
   No libraries, works from a file with no server. Settings are remembered per device (if the browser allows). */
(function () {
  "use strict";
  var UB = window.UB || {};
  var root = document.documentElement, body = document.body;
  var KEY = "unibridge.reader." + (UB.profile || "clean");
  var defaults = Object.assign({font: "noto", rare: false, size: 18, line: 1.6, letter: 0, word: 0, width: 70, theme: "light",
    ruler: false, focus: false, orig: false}, UB.style || {});
  var s = Object.assign({}, defaults);
  try { Object.assign(s, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) { /* storage blocked */ }

  function save() { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }

  function apply() {
    root.style.setProperty("--size", s.size + "px");
    root.style.setProperty("--line", s.line);
    root.style.setProperty("--letter", s.letter + "em");
    root.style.setProperty("--word", s.word + "em");
    root.style.setProperty("--width", s.width + "ch");
    root.setAttribute("data-theme", s.theme);
    root.setAttribute("data-font", s.font);
    body.classList.toggle("show-orig", !!s.orig);
    body.classList.toggle("hl-rare", !!s.rare);
    document.querySelectorAll("details.orig").forEach(function (d) { if (s.orig) d.open = true; });
    ruler.hidden = !s.ruler;
    setFocusMode(!!s.focus);
    document.querySelectorAll("[data-set]").forEach(function (el) {
      var k = el.getAttribute("data-set");
      if (el.type === "checkbox") el.checked = !!s[k]; else el.value = s[k];
    });
  }

  document.querySelectorAll("[data-set]").forEach(function (el) {
    el.addEventListener(el.type === "range" ? "input" : "change", function () {
      var k = el.getAttribute("data-set");
      s[k] = el.type === "checkbox" ? el.checked : (el.type === "range" ? parseFloat(el.value) : el.value);
      apply(); save();
    });
  });
  var resetBtn = document.querySelector("[data-act=reset]");
  if (resetBtn) resetBtn.addEventListener("click", function () { s = Object.assign({}, defaults); apply(); save(); });

  /* ---- reading ruler: follows the mouse, or the element that has keyboard focus ---- */
  var ruler = document.querySelector(".ruler");
  function moveRuler(y) { ruler.style.top = (y - ruler.offsetHeight / 2) + "px"; }
  document.addEventListener("mousemove", function (e) { if (s.ruler) moveRuler(e.clientY); }, {passive: true});
  document.addEventListener("focusin", function (e) {
    if (!s.ruler || !e.target.getBoundingClientRect) return;
    var r = e.target.getBoundingClientRect(); moveRuler(r.top + Math.min(r.height, 40) / 2);
  });

  /* ---- one section at a time ---- */
  var sections = Array.prototype.slice.call(document.querySelectorAll(".sec"));
  var current = 0;
  var fnav = document.querySelector(".focus-nav"), fpos = document.querySelector(".focus-pos");
  var sectionListeners = [];
  function show(i, scroll, quiet) {
    if (!sections.length) return;
    var before = current;
    current = Math.max(0, Math.min(sections.length - 1, i));
    if (!quiet && current !== before) sectionListeners.forEach(function (f) { f(current); });
    sections.forEach(function (sec, j) { sec.classList.toggle("current", j === current); });
    if (fpos) fpos.textContent = "Ενότητα " + (current + 1) + " από " + sections.length;
    markToc(current);
    if (scroll && body.classList.contains("focus")) {
      var h = sections[current].querySelector("h2");
      if (h) { h.setAttribute("tabindex", "-1"); h.focus(); }
      window.scrollTo(0, 0);
    }
  }
  function setFocusMode(on) {
    body.classList.toggle("focus", on);
    if (fnav) fnav.hidden = !on;
    if (on) show(current, false);
  }
  if (fnav) fnav.addEventListener("click", function (e) {
    var act = e.target.getAttribute("data-act");
    if (act === "prev") show(current - 1, true);
    if (act === "next") show(current + 1, true);
  });
  document.querySelectorAll(".toc a").forEach(function (a, i) {
    a.addEventListener("click", function () { if (body.classList.contains("focus")) show(i, true);
      else { current = i; sectionListeners.forEach(function (f) { f(i); }); } });
  });
  function markToc(i) {
    document.querySelectorAll(".toc a").forEach(function (a, j) {
      if (j === i) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
  }
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && !body.classList.contains("focus")) {
          current = sections.indexOf(en.target); markToc(current);
        }
      });
    }, {rootMargin: "-20% 0px -70% 0px"});
    sections.forEach(function (sec) { io.observe(sec); });
  }

  /* ---- read aloud (reader_tts.js): sentence by sentence with highlighting, pause/resume, sentence and section
     skipping, speed, voice choice and progress. Uses a Greek voice of THIS computer; if there is none and the page
     is open from the StudentBridge server, StudentBridge's own offline Greek voice (Piper). Online voices: never. ---- */
  var SP = window.UBSpeech, synth = window.speechSynthesis, msg = document.querySelector(".tts-msg");
  var btn = function (n) { return document.querySelector("[data-tts=" + n + "]"); };
  var TTS_KEY = "unibridge.tts";
  var ttsPrefs = {rate: 1, voice: ""}, ownRate = false;
  try { var savedTts = JSON.parse(localStorage.getItem(TTS_KEY) || "{}"); ownRate = "rate" in savedTts; Object.assign(ttsPrefs, savedTts); } catch (e) {}
  function saveTts() { try { localStorage.setItem(TTS_KEY, JSON.stringify(ttsPrefs)); } catch (e) {} }
  var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var serverOk = !!(UB.tts && location.protocol.indexOf("http") === 0);
  var audio = null, speakingEl = null, engineName = null;

  function voices() { return synth ? synth.getVoices() : []; }
  function currentVoice() {
    if (ttsPrefs.voice === "server") return null;
    return SP.chooseVoice(voices(), ttsPrefs.voice);
  }
  function pickEngine() {
    if (ttsPrefs.voice === "server" && serverOk) return "server";
    if (ttsPrefs.voice && ttsPrefs.voice !== "server" && currentVoice()) return "system";
    return SP.voiceStatus(voices(), serverOk).engine;
  }
  var engine = {
    speak: function (text, opts, done) {
      if (engineName === "server") {
        fetch("/api/tts", {method: "POST", headers: {"Content-Type": "application/json"},
          body: JSON.stringify({text: text, rate: opts.rate})})
          .then(function (r) { if (!r.ok) throw new Error(); return r.blob(); })
          .then(function (b) {
            audio = new Audio(URL.createObjectURL(b));
            audio.onended = function () { done(); };
            audio.onerror = function () { done({message: "audio"}); };
            return audio.play();
          }).catch(function () { done({fatal: true, message: "Η φωνή του StudentBridge δεν απάντησε."}); });
        return;
      }
      var u = new SpeechSynthesisUtterance(text);
      u.lang = "el-GR"; if (opts.voice) u.voice = opts.voice; u.rate = opts.rate;
      u.onend = function () { done(); };
      u.onerror = function (e) {
        if (e && (e.error === "interrupted" || e.error === "canceled")) return;   // our own cancel()
        done({message: e && e.error});
      };
      synth.speak(u);
    },
    cancel: function () {
      if (synth) synth.cancel();
      if (audio) { audio.pause(); audio = null; }
    },
  };
  function sectionOf(el) { var s = el.closest(".sec"); return s ? sections.indexOf(s) : -1; }
  function clean(el) {   // text to speak: without the hidden glossary explanations
    var c = el.cloneNode(true);
    c.querySelectorAll(".tip").forEach(function (t) { t.remove(); });
    return c.textContent.replace(/\s+/g, " ").trim();
  }
  function buildItems() {
    var els = Array.prototype.slice.call(document.querySelectorAll("main .sec > h2, main .s")).filter(function (el) {
      return el.textContent.trim() && !el.closest("details.orig:not([open])") && !el.closest("details.notes:not([open])");
    });
    var items = [];
    els.forEach(function (el) {
      SP.splitLong(clean(el)).forEach(function (t) { items.push({text: t, el: el, section: sectionOf(el)}); });
    });
    return items;
  }
  function mark(el) {
    if (speakingEl === el) return;
    if (speakingEl) speakingEl.classList.remove("speaking");
    speakingEl = el || null;
    if (!el) return;
    el.classList.add("speaking");
    var sec = sectionOf(el);
    if (body.classList.contains("focus") && sec >= 0 && sec !== current) show(sec, false, true);
    el.scrollIntoView({block: "center", behavior: calm ? "auto" : "smooth"});
  }
  var bar = btn("progress"), pos = btn("pos");
  var player = SP.createPlayer(engine, {
    onState: function (st) {
      var on = st.state !== "idle";
      var play = btn("play");
      play.textContent = st.state === "playing" ? "Παύση" : (st.state === "paused" ? "Συνέχεια" : "Ανάγνωση φωναχτά");
      play.setAttribute("data-state", st.state);
      ["stop", "prev", "next", "prev-sec", "next-sec"].forEach(function (n) { var b = btn(n); if (b) b.disabled = !on; });
      if (bar) { bar.max = Math.max(1, st.total); bar.value = on ? st.index + 1 : 0; bar.hidden = !on; }
      if (pos) pos.textContent = on && st.total ? "Πρόταση " + (st.index + 1) + " από " + st.total +
        (st.item && st.item.section >= 0 ? " · ενότητα " + (st.item.section + 1) : "") +
        (st.state === "paused" ? " · σε παύση" : "") : "";
      mark(on && st.item ? st.item.el : null);
    },
    onError: function (e) { if (e && e.fatal && msg) msg.textContent = e.message; },
  });
  player.setRate(ttsPrefs.rate);

  var rateEl = btn("rate"), rateOut = btn("rate-out"), voiceEl = btn("voice");
  function showRate() { if (rateOut) rateOut.textContent = Number(ttsPrefs.rate).toFixed(1).replace(".", ",") + "×"; }
  if (rateEl) {
    rateEl.value = ttsPrefs.rate; showRate();
    rateEl.addEventListener("input", function () {
      ttsPrefs.rate = parseFloat(rateEl.value) || 1; ownRate = true; player.setRate(ttsPrefs.rate); showRate(); saveTts();
    });
  }
  function escAttr(s) { return String(s).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;"); }
  function fillVoices() {
    if (!voiceEl) return;
    var list = SP.usableVoices(voices()), cur = currentVoice(), useServer = engineName === "server";
    var opts = list.map(function (v) {
      var sel = !useServer && cur && v.voiceURI === cur.voiceURI;
      return '<option value="' + escAttr(v.voiceURI) + '"' + (sel ? " selected" : "") + ">" +
        escAttr(v.name) + " (" + escAttr(v.lang) + ")</option>";
    });
    if (serverOk) opts.unshift('<option value="server"' + (useServer ? " selected" : "") +
      ">StudentBridge · ελληνικά (χωρίς internet)</option>");
    voiceEl.innerHTML = opts.join("") || '<option value="">Καμία τοπική φωνή</option>';
    voiceEl.disabled = !opts.length;
  }
  function checkVoice() {
    engineName = pickEngine();
    player.setVoice(engineName === "system" ? currentVoice() : null);
    fillVoices();
    btn("play").disabled = !engineName;
    if (!msg) return;
    var v = currentVoice(), st = SP.voiceStatus(voices(), serverOk);
    var fine = engineName === "server" || (engineName === "system" && v && SP.isGreek(v));
    msg.textContent = fine ? "" : st.text;
    var help = document.querySelector(".tts-help");
    if (help) { help.hidden = fine || !st.tip; help.querySelector("p").textContent = st.tip || ""; }
  }
  if (voiceEl) voiceEl.addEventListener("change", function () {
    ttsPrefs.voice = voiceEl.value; saveTts();
    var resumeAt = player.state === "playing" ? player.index : -1;
    if (resumeAt >= 0) player.pause();
    checkVoice();
    if (resumeAt >= 0) player.play(resumeAt);
  });
  if (synth && synth.addEventListener) synth.addEventListener("voiceschanged", checkVoice);
  else if (synth) synth.onvoiceschanged = checkVoice;
  checkVoice(); setTimeout(checkVoice, 600);

  btn("play").addEventListener("click", function () {
    if (player.state !== "idle") { player.toggle(); return; }
    checkVoice(); if (!engineName) return;
    var items = buildItems(), start = 0;
    var from = window.getSelection && window.getSelection().anchorNode;
    var el = from && (from.nodeType === 1 ? from : from.parentElement);
    el = el && el.closest ? el.closest(".s, .sec > h2") : null;
    if (!el && body.classList.contains("focus")) el = sections[current] && sections[current].querySelector("h2");
    if (el) { for (var k = 0; k < items.length; k++) if (items[k].el === el) { start = k; break; } }
    player.load(items, start);
    player.play(start);
  });
  btn("stop").addEventListener("click", function () { player.stop(); });
  [["prev", "prev"], ["next", "next"], ["prev-sec", "prevSection"], ["next-sec", "nextSection"]].forEach(function (p) {
    var b = btn(p[0]); if (b) b.addEventListener("click", function () { player[p[1]](); });
  });
  // The reader moves to another section while listening: continue from the start of that section.
  sectionListeners.push(function (i) { if (player.state === "playing") player.seekSection(i); });
  // Leaving the page (new file, new profile, closing ClearNotes): never keep talking in the background.
  window.addEventListener("pagehide", function () { player.stop(); });
  window.UBReader = {stop: function () { player.stop(); }, pause: function () { player.pause(); },
    /* StudentBridge's shared profile speed (Settings › Ανάγνωση), unless the reader already chose one here */
    defaultRate: function (r) {
      r = Number(r); if (ownRate || !(r > 0)) return;
      ttsPrefs.rate = Math.max(0.6, Math.min(1.8, r)); player.setRate(ttsPrefs.rate);
      if (rateEl) rateEl.value = ttsPrefs.rate; showRate();
    },
    get state() { return player.state; }};

  /* ---- «Εξήγησέ μου»: select text, get a simple explanation from the local AI (server only) ---- */
  var fab = document.querySelector(".explain-fab"), box = document.querySelector(".explain-box");
  function selectedText() {
    var sel = window.getSelection(); if (!sel || sel.isCollapsed) return "";
    var frag = sel.getRangeAt(0).cloneContents();          // without the hidden glossary explanations
    frag.querySelectorAll(".tip").forEach(function (x) { x.remove(); });
    var t = frag.textContent.replace(/\s+/g, " ").trim();
    return t.split(/\s+/).length >= 3 ? t.slice(0, 1500) : "";
  }
  function explain() {
    var t = selectedText();
    if (!t) { box.hidden = false; box.querySelector(".ex-text").textContent = "Επίλεξε πρώτα μια πρόταση ή μια παράγραφο."; return; }
    var node = window.getSelection().anchorNode, secEl = node && (node.nodeType === 1 ? node : node.parentElement).closest(".sec");
    var ctx = secEl ? secEl.querySelector("h2").textContent : "";
    fab.hidden = true; box.hidden = false;
    var out = box.querySelector(".ex-text"); out.textContent = "Σκέφτομαι…";
    box.querySelector(".ex-close").focus();
    fetch("/api/explain", {method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({text: t, context: ctx})})
      .then(function (r) { return r.json(); })
      .then(function (j) { out.textContent = j.text || j.detail || "Δεν βρέθηκε ασφαλής εξήγηση για αυτό το κομμάτι."; })
      .catch(function () { out.textContent = "Το τοπικό AI δεν απάντησε."; });
  }
  if (UB.explain && fab) {
    document.querySelector("main").addEventListener("mouseup", function (e) {
      setTimeout(function () {
        if (!selectedText()) { fab.hidden = true; return; }
        fab.style.left = (e.pageX + 8) + "px"; fab.style.top = (e.pageY + 12) + "px"; fab.hidden = false;
      }, 10);
    });
    fab.addEventListener("click", explain);
    var exBtn = document.querySelector("[data-act=explain]"); if (exBtn) exBtn.addEventListener("mousedown", function (e) { e.preventDefault(); });
    if (exBtn) exBtn.addEventListener("click", explain);
  }
  if (box) {
    box.querySelector(".ex-close").addEventListener("click", function () { box.hidden = true; });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") box.hidden = true; });
  }

  /* ---- feedback (only when opened from the StudentBridge server, never from a saved file) ---- */
  if (UB.served && location.protocol.indexOf("http") === 0) {
    document.querySelectorAll(".fb").forEach(function (fb, i) {
      fb.hidden = false;
      fb.addEventListener("click", function (e) {
        var v = e.target.getAttribute("data-fb"); if (!v || fb.classList.contains("done")) return;
        var blk = fb.closest(".blk");
        fetch("/api/feedback", {method: "POST", headers: {"Content-Type": "application/json"},
          body: JSON.stringify({job: UB.job, profile: UB.profile, block: i, vote: v,
            text: (blk.querySelector(":scope > p, :scope > ul, :scope > ol") || blk).textContent.slice(0, 600)})})
          .then(function () { fb.classList.add("done"); fb.querySelector("span").textContent = "Ευχαριστούμε!"; })
          .catch(function () { fb.hidden = true; });
      });
    });
  }

  document.addEventListener("keydown", function (e) {
    if (!body.classList.contains("focus") || /input|select|textarea/i.test(e.target.tagName)) return;
    if (e.altKey && e.key === "ArrowRight") show(current + 1, true);
    if (e.altKey && e.key === "ArrowLeft") show(current - 1, true);
  });

  apply();
})();
