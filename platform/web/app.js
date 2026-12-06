/* ClearNotes page: pick material + profile, follow progress, show the result and the reports. */
(function () {
  "use strict";

  var SAFE_ID = /^[A-Za-z0-9_-]{1,64}$/;
  var CONVERTIBLE_EXT = /\.(pdf|pptx|docx|md|txt|vtt|srt)$/i;

  function escHtml(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c];
    });
  }

  function parseCourseContext(search) {
    var qs = new URLSearchParams(search || "");
    var resource = SAFE_ID.test(qs.get("resource") || "") ? qs.get("resource") : null;
    var course = SAFE_ID.test(qs.get("course") || "") ? qs.get("course") : null;
    var name = (qs.get("name") || "").trim();
    var courseTitle = (qs.get("course_title") || "").trim();
    var backUrl = course ? ("/library?course=" + encodeURIComponent(course)) : "/library";
    return {resource: resource, name: name, course: course, courseTitle: courseTitle, backUrl: backUrl};
  }

  function renderCourseCrumb(ctx) {
    if (!ctx || !ctx.resource) return "";
    var bits = ['<a href="/library">Τα μαθήματά μου</a>'];
    if (ctx.course || ctx.courseTitle) {
      bits.push('<span aria-hidden="true">›</span>');
      bits.push('<a href="' + escHtml(ctx.backUrl) + '">' + escHtml(ctx.courseTitle || "Μάθημα") + "</a>");
    }
    bits.push('<span aria-hidden="true">›</span>');
    bits.push('<span aria-current="page">' + escHtml(ctx.name || "Αρχείο") + "</span>");
    return bits.join(" ");
  }

  function courseFileOptions(items, currentId) {
    return (items || []).filter(function (it) {
      return it && it.kind === "file" && CONVERTIBLE_EXT.test(it.filename || "");
    }).map(function (it) {
      return {id: it.id, name: it.title || it.filename || it.id, selected: it.id === currentId};
    });
  }

  /* Is the «Τι άλλαξε» panel visible? Normal view: the reader's saved choice (default: shown). Immersive view: hidden
     unless the reader opens it there (distraction-free first). */
  function viewState(view, imm) {
    var on = !!(imm && imm.on);
    return {immersive: on, report: on ? !!imm.report : !(view && view.report === false)};
  }
  function reportLabel(shown, immersive) {
    if (shown) return "Απόκρυψη «Τι άλλαξε»";
    return immersive ? "«Τι άλλαξε»" : "Εμφάνιση «Τι άλλαξε»";
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      viewState: viewState,
      reportLabel: reportLabel,
      parseCourseContext: parseCourseContext,
      renderCourseCrumb: renderCourseCrumb,
      courseFileOptions: courseFileOptions,
    };
  }

  if (typeof document === "undefined" || typeof window === "undefined") return;

  var $ = function (id) { return document.getElementById(id); };
  var state = {file: null, mode: "file", profile: "dyslexia", job: null, timer: null, status: null, pollErrors: 0, courseFiles: []};

  function esc(s) { return escHtml(s); }

  /* ---- status of the local AI ---- */
  function loadStatus() {
    $("status").textContent = "Έλεγχος τοπικού AI…";
    $("status").className = "status";
    return fetch("/api/status").then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (st) {
      state.status = st;
      $("ver").textContent = st.version ? " · έκδοση " + st.version : "";
      var el = $("status");
      if (st.llm === "on") { el.textContent = "Τοπικό AI: έτοιμο"; el.className = "status ok"; }
      else if (st.llm === "off") { el.textContent = "Τοπικό AI: απενεργοποιημένο"; el.className = "status"; }
      else { el.textContent = "Τοπικό AI: δεν τρέχει (μόνο κανόνες)"; el.className = "status warn";
        el.title = "Το τοπικό μοντέλο δεν τρέχει. Η προσαρμογή θα γίνει μόνο με κανόνες δομής."; }
      if (!st.tts) $("audio").title = "Η τοπική φωνή δεν είναι εγκατεστημένη.";
      renderProfiles(st.profiles);
    }).catch(function () {
      $("status").textContent = "Ο τοπικός διακομιστής δεν απαντά";
      $("status").className = "status bad";
      $("profiles").innerHTML = '<div class="state-box is-error" role="alert"><p class="state-t">Δεν φορτώθηκαν τα προφίλ ανάγνωσης</p>' +
        '<p class="state-d">Βεβαιώσου ότι τρέχει το StudentBridge σε αυτόν τον υπολογιστή και δοκίμασε ξανά.</p>' +
        '<div class="state-acts"><button type="button" class="small-btn primary" id="retry-status">Επανάληψη</button></div></div>';
      var rb = $("retry-status");
      if (rb) rb.onclick = loadStatus;
    });
  }

  function renderProfiles(list) {
    var box = $("profiles"), sel = $("reprofile");
    box.innerHTML = ""; sel.innerHTML = "";
    list.forEach(function (p) {
      var id = "p-" + p.id;
      var lab = document.createElement("label");
      lab.className = "profile"; lab.htmlFor = id;
      lab.innerHTML = '<input type="radio" name="profile" id="' + id + '" value="' + esc(p.id) + '"' +
        (p.id === state.profile ? " checked" : "") + ">" +
        '<span class="p-name">' + esc(p.name) + (p.uses_ai ? ' <span class="ai">AI</span>' : "") + "</span>" +
        '<span class="p-short">' + esc(p.short) + "</span>";
      box.appendChild(lab);
      var o = document.createElement("option"); o.value = p.id; o.textContent = p.name; sel.appendChild(o);
    });
    box.onchange = function (e) { if (e.target.name === "profile") state.profile = e.target.value; };
    window.StudentBridge.ready.then(function (p) {
      var r = document.querySelector('input[name=profile][value="' + p.reading_profile + '"]');
      if (r) { r.checked = true; state.profile = p.reading_profile; }
    });
  }

  /* ---- tabs ---- */
  var tabs = [$("tab-file"), $("tab-text")];
  function selectTab(t) {
    tabs.forEach(function (x) {
      var on = x === t; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1;
      $(x.getAttribute("aria-controls")).hidden = !on;
    });
    state.mode = t === tabs[0] ? "file" : "text";
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { selectTab(t); });
    t.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") { var n = tabs[(i + 1) % 2]; selectTab(n); n.focus(); }
    });
  });

  /* ---- file picking + drag and drop + course context (breadcrumb / back / other course files) ---- */
  var courseCtx = parseCourseContext(window.location.search);
  state.resource = courseCtx.resource;

  function syncCourseUi() {
    var hasCourseCtx = !!state.resource;
    var crumb = $("cn-crumb");
    if (crumb) {
      crumb.hidden = !hasCourseCtx;
      crumb.innerHTML = hasCourseCtx ? renderCourseCrumb(courseCtx) : "";
    }
    var backLabel = courseCtx.courseTitle ? ("← Πίσω στο «" + courseCtx.courseTitle + "»") : "← Πίσω στο μάθημα";
    if ($("cn-course-bar")) $("cn-course-bar").hidden = !hasCourseCtx;
    if ($("res-course-bar")) $("res-course-bar").hidden = !hasCourseCtx;
    if ($("cn-back-form")) { $("cn-back-form").href = courseCtx.backUrl; $("cn-back-form").textContent = backLabel; }
    if ($("back-course")) { $("back-course").href = courseCtx.backUrl; $("back-course").textContent = backLabel; }
    if (hasCourseCtx) {
      $("filename").textContent = "Από τα μαθήματά σου: " + (courseCtx.name || "αρχείο") + " · ή διάλεξε άλλο αρχείο";
      $("drop").classList.add("has");
    }
    syncOtherSelects();
  }

  function syncOtherSelects() {
    var opts = courseFileOptions(state.courseFiles, state.resource);
    var show = !!(state.resource && opts.length > 1);
    [["cn-other-form-wrap", "cn-other-form"], ["other-file-wrap", "other-file"]].forEach(function (pair) {
      var wrap = $(pair[0]), sel = $(pair[1]);
      if (!wrap || !sel) return;
      wrap.hidden = !show;
      if (!show) return;
      sel.innerHTML = opts.map(function (o) {
        return '<option value="' + esc(o.id) + '"' + (o.selected ? " selected" : "") + ">" + esc(o.name) + "</option>";
      }).join("");
    });
  }

  function switchCourseResource(rid, runImmediately) {
    var match = courseFileOptions(state.courseFiles, rid).filter(function (o) { return o.id === rid; })[0];
    if (!match) return;
    state.resource = match.id;
    state.file = null;
    courseCtx.resource = match.id;
    courseCtx.name = match.name;
    var q = new URLSearchParams({resource: match.id, name: match.name});
    if (courseCtx.course) q.set("course", courseCtx.course);
    if (courseCtx.courseTitle) q.set("course_title", courseCtx.courseTitle);
    try { history.replaceState(null, "", "/clearnotes?" + q.toString()); } catch (e) {}
    syncCourseUi();
    if (runImmediately) start(state.profile);
  }

  if ($("cn-other-form")) $("cn-other-form").addEventListener("change", function () { switchCourseResource(this.value, false); });
  if ($("other-file")) $("other-file").addEventListener("change", function () { switchCourseResource(this.value, true); });

  if (courseCtx.course) {
    fetch("/api/library/courses/" + encodeURIComponent(courseCtx.course)).then(function (r) {
      return r.ok ? r.json() : null;
    }).then(function (c) {
      if (!c) return;
      if (!courseCtx.courseTitle && c.title) courseCtx.courseTitle = c.title;
      state.courseFiles = c.items || [];
      syncCourseUi();
    }).catch(function () {});
  }

  function setFile(f) {
    if (f) { state.resource = null; courseCtx.resource = null; }
    state.file = f || null;
    $("filename").textContent = f ? "Επιλέχθηκε: " + f.name + " (" + Math.max(1, Math.round(f.size / 1024)) + " KB)" : "";
    $("drop").classList.toggle("has", !!f);
    if (f) syncCourseUi();
  }
  $("file").addEventListener("change", function () { setFile(this.files[0]); });
  syncCourseUi();
  ["dragenter", "dragover"].forEach(function (ev) {
    $("drop").addEventListener(ev, function (e) { e.preventDefault(); $("drop").classList.add("over"); });
  });
  ["dragleave", "drop"].forEach(function (ev) {
    $("drop").addEventListener(ev, function (e) { e.preventDefault(); $("drop").classList.remove("over"); });
  });
  $("drop").addEventListener("drop", function (e) { if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]); });

  /* ---- submit ---- */
  function start(profile) {
    var fd = new FormData();
    fd.append("profile", profile);
    var url = "/api/jobs";
    if (state.mode === "file" && state.resource && !state.file) {
      url = "/api/library/resources/" + encodeURIComponent(state.resource) + "/open";
    } else if (state.mode === "file") {
      if (!state.file) { $("formmsg").textContent = "Διάλεξε πρώτα ένα αρχείο."; return; }
      fd.append("file", state.file, state.file.name);
    } else {
      var t = $("text").value.trim();
      if (!t) { $("formmsg").textContent = "Επικόλλησε πρώτα κείμενο."; return; }
      fd.append("text", t);
    }
    state.pollErrors = 0;
    $("formmsg").textContent = "";
    $("form").hidden = true; $("result").hidden = true; $("progress").hidden = false;
    $("bar").value = 0; $("prog-label").textContent = "Αποστολή…";
    $("prog-title").setAttribute("tabindex", "-1");
    $("prog-title").focus();
    fetch(url, {method: "POST", body: fd}).then(function (r) {
      return r.json().then(function (j) { if (!r.ok) throw new Error(j.detail || "Σφάλμα"); return j; });
    }).then(function (j) { state.job = j.id; poll(); })
      .catch(function (e) { fail(e.message); });
  }
  $("form").addEventListener("submit", function (e) { e.preventDefault(); start(state.profile); });

  function poll() {
    clearTimeout(state.timer);
    fetch("/api/jobs/" + state.job).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (j) {
      state.pollErrors = 0;
      if (j.state === "done") return showResult(j);
      if (j.state === "error") return fail(j.error);
      if (j.state === "cancelled") return reset();
      $("peek").hidden = !j.partial;
      if (j.partial && !$("preview").hidden && Date.now() - (state.lastPeek || 0) > 6000) {
        state.lastPeek = Date.now(); $("preview").src = "/api/jobs/" + j.id + "/view?t=" + state.lastPeek;
      }
      var pct = j.total ? Math.round(100 * j.done / j.total) : 5;
      $("bar").value = pct;
      $("prog-label").textContent = (j.label || "Επεξεργασία…") + (j.total ? " (" + j.done + "/" + j.total + ")" : "");
      state.timer = setTimeout(poll, 700);
    }).catch(function () {
      state.pollErrors++;
      if (state.pollErrors >= 6) return fail("Χάθηκε η επικοινωνία με τον τοπικό διακομιστή. Δοκίμασε ξανά.");
      state.timer = setTimeout(poll, 1500);
    });
  }
  $("peek").addEventListener("click", function () {
    $("preview").hidden = false; state.lastPeek = Date.now();
    $("preview").src = "/api/jobs/" + state.job + "/view?t=" + state.lastPeek; $("peek").hidden = true;
  });
  $("cancel").addEventListener("click", function () {
    if (state.job) fetch("/api/jobs/" + state.job + "/cancel", {method: "POST"});
    reset();
  });

  function fail(msg) {
    clearTimeout(state.timer);
    $("progress").hidden = true; $("form").hidden = false;
    $("formmsg").textContent = msg || "Κάτι πήγε στραβά. Δοκίμασε ξανά.";
  }
  function stopReading() {   // the notes must never keep talking after they are closed or replaced
    try { var w = $("frame").contentWindow; if (w && w.UBReader) w.UBReader.stop(); } catch (e) {}
  }
  function reset() {
    exitImmersive(); stopReading(); $("frame").removeAttribute("src");
    clearTimeout(state.timer); $("preview").hidden = true; $("preview").removeAttribute("src"); $("progress").hidden = true; $("result").hidden = true; $("form").hidden = false;
  }
  $("again").addEventListener("click", function () { setFile(null); $("file").value = ""; reset(); $("go").focus(); });
  $("reprofile").addEventListener("change", function () { state.profile = this.value; start(this.value); });

  /* ---- sync same-origin ClearNotes result iframe theme with outer page ---- */
  function syncFrameTheme(iframe) {
    try {
      if (!iframe || !iframe.contentDocument || !iframe.contentDocument.documentElement) return;
      var t = document.documentElement.getAttribute("data-theme") || "light";
      iframe.contentDocument.documentElement.setAttribute("data-theme", t);
    } catch (e) {}
  }
  [$("frame"), $("preview")].forEach(function (fr) {
    if (fr) fr.addEventListener("load", function () { syncFrameTheme(fr); });
  });
  if (typeof MutationObserver !== "undefined") {
    new MutationObserver(function () {
      syncFrameTheme($("frame"));
      syncFrameTheme($("preview"));
    }).observe(document.documentElement, {attributes: true, attributeFilter: ["data-theme"]});
  }

  /* ---- view: the «Τι άλλαξε» panel can be hidden; immersive mode shows only the notes, full screen ---- */
  var VIEW_KEY = "sb.cn.view";
  var view = {report: true};
  try { Object.assign(view, JSON.parse(localStorage.getItem(VIEW_KEY) || "{}")); } catch (e) {}
  var imm = {on: false, report: false};
  function say(text) { var l = $("cn-live"); if (l) { l.textContent = ""; setTimeout(function () { l.textContent = text; }, 30); } }
  function applyView() {
    var show = viewState(view, imm).report;
    $("cn-report").hidden = !show;
    $("res-grid").classList.toggle("no-report", !show);
    [["toggle-report", reportLabel(show, false)], ["immersive-report", reportLabel(show, true)]].forEach(function (b) {
      var el = $(b[0]); el.setAttribute("aria-expanded", String(show)); el.textContent = b[1];
    });
  }
  $("toggle-report").addEventListener("click", function () {
    view.report = !(view.report !== false);
    try { localStorage.setItem(VIEW_KEY, JSON.stringify(view)); } catch (e) {}
    applyView();
    say(view.report ? "Ο πίνακας «Τι άλλαξε» εμφανίζεται." : "Ο πίνακας «Τι άλλαξε» κρύφτηκε. Οι σημειώσεις πιάνουν όλο το πλάτος.");
  });
  $("immersive-report").addEventListener("click", function () { imm.report = !imm.report; applyView(); });
  function enterImmersive() {
    if (imm.on || $("result").hidden) return;
    imm.on = true; imm.report = false;
    document.body.classList.add("cn-immersive");
    $("immersive-bar").hidden = false;
    $("immersive-title").textContent = $("res-title").textContent;
    $("immersive").setAttribute("aria-pressed", "true");
    applyView();
    var el = $("result");
    if (el.requestFullscreen && document.fullscreenEnabled !== false) {
      try {   // the browser may refuse (iframe policy, kiosk, old browser): the in-page full view still works
        var pr = el.requestFullscreen({navigationUI: "hide"});
        if (pr && pr.catch) pr.catch(function () {});
      } catch (e) {}
    }
    try { $("frame").focus(); } catch (e) {}
    say("Πλήρης οθόνη: μόνο οι σημειώσεις. Esc ή «Έξοδος» για επιστροφή.");
  }
  function exitImmersive(fromBrowser) {
    if (!imm.on) return;
    imm.on = false;
    document.body.classList.remove("cn-immersive");
    $("immersive-bar").hidden = true;
    $("immersive").setAttribute("aria-pressed", "false");
    applyView();
    if (!fromBrowser && document.fullscreenElement && document.exitFullscreen) {
      try { var pr = document.exitFullscreen(); if (pr && pr.catch) pr.catch(function () {}); } catch (e) {}
    }
    if (!$("result").hidden) $("immersive").focus();
  }
  $("immersive").addEventListener("click", function () { if (imm.on) exitImmersive(); else enterImmersive(); });
  $("immersive-exit").addEventListener("click", function () { exitImmersive(); });
  document.addEventListener("fullscreenchange", function () { if (!document.fullscreenElement && imm.on) exitImmersive(true); });
  function escapeExits(e) {
    if (e.key !== "Escape" || !imm.on) return;
    e.preventDefault(); e.stopPropagation(); exitImmersive();
  }
  window.addEventListener("keydown", escapeExits, true);
  window.addEventListener("sb:command", function (e) {   // FacePilot / keyboard «back»
    if (imm.on && e.detail && e.detail.action === "back") { e.preventDefault(); exitImmersive(); }
  });
  $("frame").addEventListener("load", function () {   // Esc pressed while reading inside the notes
    try {
      var w = $("frame").contentWindow;
      var prof = window.StudentBridge && window.StudentBridge.profile;
      if (w.UBReader && prof && prof.tts) w.UBReader.defaultRate(prof.tts.rate);
      w.addEventListener("keydown", function (e) {
        var box = w.document.querySelector(".explain-box");
        if (box && !box.hidden) return;              // Esc first closes the «Εξήγησέ μου» box
        escapeExits(e);
      }, true);
    } catch (err) {}
  });
  applyView();

  /* ---- result ---- */
  function showResult(j) {
    $("progress").hidden = true; $("preview").hidden = true; $("result").hidden = false;
    var view = "/api/jobs/" + j.id + "/view";
    $("frame").src = view; $("open").href = view;
    $("download").href = "/api/jobs/" + j.id + "/download";
    $("docx").href = "/api/jobs/" + j.id + "/docx";
    $("audio").hidden = !state.status || !state.status.tts; $("audio").disabled = false; $("audio").textContent = "Λήψη ήχου";
    $("fixbox").hidden = !j.fix;
    if (j.fix) {
      $("fixed").href = "/api/jobs/" + j.id + "/fixed";
      $("fixlist").innerHTML = j.fix.map(function (c) { return '<li class="ok">' + esc(c) + "</li>"; }).join("");
    }
    $("reprofile").value = j.profile;
    var prof = ((state.status && state.status.profiles) || []).filter(function (p) { return p.id === j.profile; })[0];
    $("res-title").textContent = (state.resource && courseCtx.name) ? courseCtx.name : (j.title || "Έτοιμο");
    var secN = j.stats ? j.stats.sections : 0, wordN = j.stats ? j.stats.words : 0;
    $("res-sub").textContent = "Προφίλ: " + (prof ? prof.name : j.profile) + (j.stats ? " · " + secN + (secN === 1 ? " ενότητα, " : " ενότητες, ") + wordN + (wordN === 1 ? " λέξη" : " λέξεις") : "");
    $("res-title").setAttribute("tabindex", "-1"); $("res-title").focus();

    var r = j.report || {}, b = r.before || {}, a = r.after || {}, rows = [];
    rows.push(["Τρόπος", r.mode === "ai" ? "Τοπικό AI + έλεγχοι ακρίβειας" : "Κανόνες (χωρίς AI)"]);
    if (r.rewritten_ai || r.rewritten_rules) rows.push(["Κομμάτια που προσαρμόστηκαν", (r.rewritten_ai || 0) + (r.rewritten_rules || 0)]);
    if (r.kept_original) rows.push(["Κράτησαν το πρωτότυπο", r.kept_original + " (απέτυχε ο έλεγχος ακρίβειας)"]);
    if (b.words && a.words) {
      rows.push(["Λέξεις / πρόταση", b.words_per_sentence + " → " + a.words_per_sentence]);
      rows.push(["Σπάνιες λέξεις", (b.rare_pct || 0) + "% → " + (a.rare_pct || 0) + "%"]);
      if (b.passive_pct != null && a.passive_pct != null) {
        rows.push(["Παθητικά ρήματα", b.passive_pct + "% → " + a.passive_pct + "%"]);
        rows.push(["Αφηρημένα ουσιαστικά (-ση, -σμός…)", b.nominal_pct + "% → " + a.nominal_pct + "%"]);
        rows.push(["Προτάσεις μέσα σε κάθε περίοδο", b.clauses_per_sentence + " → " + a.clauses_per_sentence]);
      }
    }
    if (r.images_described) rows.push(["Εικόνες με νέα περιγραφή", r.images_described + " (πρόχειρες)"]);
    var readerNames = {
      transcript: "Υπότιτλοι / απομαγνητοφώνηση",
      pptx: "Παρουσίαση (PPTX)",
      docx: "Έγγραφο Word (DOCX)",
      pdf: "Έγγραφο PDF",
      pypdf: "Έγγραφο PDF",
      pymupdf: "Έγγραφο PDF",
      text: "Κείμενο",
      markdown: "Κείμενο",
      html: "Ιστοσελίδα (HTML)"
    };
    if (j.stats && j.stats.reader) rows.push(["Ανάγνωση αρχείου", readerNames[String(j.stats.reader).toLowerCase()] || j.stats.reader]);
    $("changes").innerHTML = rows.map(function (x) { return "<dt>" + esc(x[0]) + "</dt><dd>" + esc(x[1]) + "</dd>"; }).join("");

    var sev = {high: "Σοβαρό", medium: "Μέτριο", low: "Μικρό"};
    var au = j.author || [];
    $("author").innerHTML = au.length ? au.slice(0, 40).map(function (f) {
      return '<li class="' + f.severity + '"><strong>' + sev[f.severity] + "</strong> · " + esc(f.where) + ": " + esc(f.text) + "</li>";
    }).join("") + (au.length > 40 ? "<li>… και " + (au.length - 40) + " ακόμη</li>" : "") : '<li class="ok">Δεν βρέθηκαν προβλήματα.</li>';
    var ck = j.checks || [];
    $("checks").innerHTML = ck.length ? ck.map(function (c) { return '<li class="medium">' + esc(c) + "</li>"; }).join("")
      : '<li class="ok">Περνά τους βασικούς ελέγχους (γλώσσα, επικεφαλίδες, εικόνες, πίνακες, κουμπιά).</li>';
    $("axe-out").innerHTML = "";
  }

  /* ---- audio of the whole adapted document (Piper, offline) ---- */
  $("audio").addEventListener("click", function () {
    var btn = this, id = state.job;
    btn.disabled = true; btn.textContent = "Δημιουργία ήχου…";
    fetch("/api/jobs/" + id + "/audio", {method: "POST"}).then(function (r) {
      if (!r.ok) return r.json().then(function (j) { throw new Error(j.detail); });
      (function wait() {
        fetch("/api/jobs/" + id).then(function (r) { return r.json(); }).then(function (j) {
          var a = j.audio || {};
          if (a.state === "done") {
            btn.textContent = "Λήψη ήχου"; btn.disabled = false;
            var link = document.createElement("a"); link.href = "/api/jobs/" + id + "/audio"; link.download = "";
            document.body.appendChild(link); link.click(); link.remove();
          } else if (a.state === "error") { throw new Error(a.error); }
          else { btn.textContent = "Ήχος " + (a.total ? Math.round(100 * a.done / a.total) : 0) + "%"; setTimeout(wait, 1000); }
        }).catch(function (e) { btn.textContent = "Ο ήχος απέτυχε"; btn.disabled = false; btn.title = e.message; });
      })();
    }).catch(function (e) { btn.textContent = "Ο ήχος απέτυχε"; btn.disabled = false; btn.title = e.message || ""; });
  });

  /* ---- axe-core, run inside the result page ---- */
  $("run-axe").addEventListener("click", function () {
    var out = $("axe-out"), win = $("frame").contentWindow, doc = win.document;
    out.innerHTML = "<li>Έλεγχος…</li>";
    function run() {
      fetch("/static/vendor/axe-core/el.json").then(function (r) { return r.json(); }).catch(function () { return null; })
        .then(function (loc) {
          if (loc) win.axe.configure({locale: loc});
          return win.axe.run(doc, {runOnly: {type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]}});
        }).then(function (res) {
          var v = res.violations;
          out.innerHTML = v.length ? v.map(function (x) {
            return '<li class="' + (x.impact === "critical" || x.impact === "serious" ? "high" : "medium") + '">' +
              esc(x.help) + " (" + x.nodes.length + ")</li>";
          }).join("") : '<li class="ok">axe-core: καμία παραβίαση WCAG 2.1 A/AA (' + res.passes.length + " έλεγχοι πέρασαν). " +
            "Οι αυτόματοι έλεγχοι δεν τα πιάνουν όλα.</li>";
        }).catch(function (e) { out.innerHTML = '<li class="medium">Ο έλεγχος απέτυχε: ' + esc(e.message) + "</li>"; });
    }
    if (win.axe && typeof win.axe.run === "function") return run();
    var s = doc.createElement("script"); s.src = "/static/vendor/axe-core/axe.min.js"; s.onload = run;
    s.onerror = function () { out.innerHTML = '<li class="medium">Δεν βρέθηκε το axe-core.</li>'; };
    doc.head.appendChild(s);
  });

  loadStatus();
})();
