/* "Τα μαθήματά μου": every course and file, whatever way it arrived (eClass/Delos connector, upload, demo, LTI).
   UX6: toggleable open course, two calm groups (Βιντεοδιαλέξεις on top, Υλικό below), collapsed eClass folders
   with item counts (open only when there is 1 folder; search opens folders with matches), one obvious action per file. */
(function () {
  "use strict";

  var ICON = {pdf: "PDF", pptx: "PPTX", docx: "DOCX", vtt: "VTT", srt: "SRT", md: "MD", txt: "TXT"};

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c];
    });
  }

  function itemRow(it) {
    var ext = ((it.filename || "").split(".").pop() || "").toLowerCase();
    var file = it.kind === "file";
    var icon = file ? (ICON[ext] || "ΑΡΧ.") : it.kind === "video" ? "ΒΙΝΤΕΟ" : it.kind === "restricted" ? "ΚΛΕΙΣΤΟ" : "ΣΥΝΔ.";
    var meta = [file ? Math.max(1, Math.round((it.size || 0) / 1024)) + " KB" : "", it.remote_date ? "στην πηγή: " + it.remote_date : "",
                it.versions > 1 ? "έκδοση " + it.versions : ""].filter(Boolean).join(" · ");
    var acts = "";
    if (file && ["pdf", "pptx", "docx", "md", "txt", "vtt", "srt"].indexOf(ext) >= 0) {
      acts += '<button type="button" class="btn small primary-soft" data-sb-target data-open="' + esc(it.id) + '" data-name="' +
        esc(it.title || it.filename) + '">Άνοιγμα στο ClearNotes</button>';
    } else if (file) {
      acts += '<a class="btn small" href="/api/library/resources/' + esc(it.id) + '/file">Αρχικό</a>';
    }
    if (file && ["pdf", "pptx", "docx", "md", "txt", "vtt", "srt"].indexOf(ext) >= 0) {
      acts += '<a class="lnk quiet-act" href="/api/library/resources/' + esc(it.id) + '/file">Αρχικό</a>';
    }
    acts += '<button type="button" class="lnk del quiet-act" data-del="' + esc(it.id) + '" aria-label="Διαγραφή: ' + esc(it.title) + '">Διαγραφή</button>';
    return '<li data-title="' + esc(((it.title || "") + " " + (it.filename || "")).toLowerCase()) + '"><span class="ico" aria-hidden="true">' + icon + "</span>" +
      '<div><div class="it-t">' + esc(it.title) + '</div><div class="it-m">' + esc(meta) + "</div></div>" +
      '<div class="acts">' + acts + "</div>" +
      (it.note ? '<div class="note-r">' + esc(it.note) + "</div>" : "") +
      '<div class="job" id="job-' + esc(it.id) + '" aria-live="polite"></div></li>';
  }

  function groupCourseItems(items) {
    var groups = {};
    (items || []).forEach(function (it) {
      var name = it.section || "Γενικό υλικό";
      (groups[name] = groups[name] || []).push(it);
    });
    return Object.keys(groups).sort().map(function (name) {
      return {name: name, items: groups[name]};
    });
  }

  function renderFoldersHtml(items) {
    var folders = groupCourseItems(items);
    if (!folders.length) return '<p class="hint">Δεν υπάρχει ακόμα υλικό σε αυτό το μάθημα.</p>';
    var single = folders.length === 1;
    return '<div class="mat-group"><h3 class="sec-h">Υλικό</h3>' +
      folders.map(function (f) {
        var countLabel = f.items.length === 1 ? "1 αρχείο" : f.items.length + " αρχεία";
        return '<details class="folder"' + (single ? " open" : "") + ' data-default-open="' + (single ? "1" : "0") + '">' +
          '<summary><span class="folder-name">' + esc(f.name) + '</span><span class="badge folder-count">' + esc(countLabel) + "</span></summary>" +
          '<ul class="items">' + f.items.map(itemRow).join("") + "</ul></details>";
      }).join("") + "</div>";
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      itemRow: itemRow,
      groupCourseItems: groupCourseItems,
      renderFoldersHtml: renderFoldersHtml,
    };
  }

  if (typeof document === "undefined" || typeof window === "undefined") return;

  var $ = function (id) { return document.getElementById(id); };
  var initCourse = new URLSearchParams(location.search).get("course") || "";
  var state = {courses: [], open: /^[A-Za-z0-9_-]{1,64}$/.test(initCourse) ? initCourse : null, detail: null, loadedOnce: false};

  function api(path, opts) {
    return fetch(path, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (b) {
        if (!r.ok) throw new Error(b.detail || ("Σφάλμα " + r.status));
        return b;
      });
    });
  }

  function when(ts) {
    return ts ? new Date(ts * 1000).toLocaleDateString("el-GR", {day: "numeric", month: "short", year: "numeric"}) : "";
  }

  function load() {
    if (!state.loadedOnce) $("lib-loading").hidden = false;
    $("lib-err").hidden = true;
    return api("/api/library").then(function (d) {
      state.loadedOnce = true;
      $("lib-loading").hidden = true;
      state.courses = d.courses;
      $("connected").textContent = d.connected ? "Η επέκταση είναι συνδεδεμένη." : "";
      $("connected-pill").hidden = !d.connected;
      if (d.connected && $("way-eclass")) $("way-eclass").open = false;
      $("course-names").innerHTML = d.courses.filter(function (c) { return c.source === "upload"; })
        .map(function (c) { return '<option value="' + esc(c.title) + '">'; }).join("");
      drawCourses();
      if (state.open) openCourse(state.open, true);
    }).catch(function (e) {
      $("lib-loading").hidden = true;
      $("lib-err-msg").textContent = e.message || "Δεν υπάρχει απάντηση από τον τοπικό διακομιστή του StudentBridge.";
      $("lib-err").hidden = false;
    });
  }
  $("lib-retry").onclick = load;

  function drawCourses() {
    $("empty").hidden = state.courses.length > 0;
    $("courses").innerHTML = state.courses.map(function (c) {
      var isOpen = state.open === c.id;
      return '<button type="button" class="ccard" data-sb-target data-id="' + esc(c.id) + '" aria-pressed="' + isOpen +
        '" aria-expanded="' + isOpen + '">' +
        '<span class="src src-' + esc(c.source) + '">' + esc(c.source_label) + "</span>" +
        '<span class="t">' + esc(c.title) + "</span>" +
        '<span class="m">' + [c.resources === 1 ? "1 στοιχείο" : c.resources + " στοιχεία",
          c.external_id !== c.title.toLowerCase() ? esc(c.external_id) : "",
          "ενημέρωση " + when(c.updated)].filter(Boolean).join(" · ") + "</span></button>";
    }).join("");
    Array.prototype.forEach.call(document.querySelectorAll(".ccard"), function (b) {
      b.onclick = function () { openCourse(b.dataset.id); };
    });
  }

  function openCourse(id, quiet) {
    // UX6: clicking the already-open course toggles it closed
    if (!quiet && state.open === id) {
      state.open = null;
      state.detail = null;
      var panel = $("course");
      var calm = window.StudentBridge && window.StudentBridge.collapse;
      if (calm) calm(panel, function () { if (state.open === null) panel.innerHTML = ""; });
      else { panel.hidden = true; panel.innerHTML = ""; }
      drawCourses();
      var closedBtn = $("courses").querySelector('.ccard[data-id="' + id.replace(/"/g, '\\"') + '"]');
      if (closedBtn) closedBtn.focus();
      return;
    }
    state.open = id;
    drawCourses();
    $("course").hidden = false;
    if (!quiet) {
      $("course").innerHTML = '<div class="state-box is-loading" role="status"><p class="state-t">Φόρτωση υλικού μαθήματος…</p></div>';
    }
    api("/api/library/courses/" + id).then(function (c) {
      if (state.open !== id) return;
      state.detail = c;
      drawCourse();
      if (!quiet) {
        $("course").scrollIntoView({behavior: "smooth", block: "start"});
        var h = $("course").querySelector("h2");
        if (h) { h.setAttribute("tabindex", "-1"); h.focus({preventScroll: true}); }
      }
    }).catch(function (e) {
      $("course").innerHTML = '<div class="state-box is-error" role="alert"><p class="state-t">Δεν φορτώθηκε το μάθημα</p>' +
        '<p class="state-d">' + esc(e.message) + '</p><div class="state-acts"><button type="button" class="small-btn primary" id="retry-c">Επανάληψη</button></div></div>';
      var rb = $("retry-c");
      if (rb) rb.onclick = function () { openCourse(id, false); };
    });
  }

  function drawCourse() {
    var c = state.detail;
    var body = renderFoldersHtml(c.items);
    var hasStudy = c.items.some(function (it) { return it.kind === "file" && /\.(vtt|srt|pptx|docx|pdf|md|txt)$/i.test(it.filename); });
    $("course").hidden = false;
    $("course").innerHTML = '<div class="course-h"><div><span class="src src-' + esc(c.source) + '">' + esc(c.source_label) +
      "</span><h2>" + esc(c.title) + '</h2><p class="it-m">' + esc(c.institution) + (c.url ? ' · <a href="' + esc(c.url) +
      '" target="_blank" rel="noopener">Άνοιγμα στο eClass ↗</a>' : "") + "</p></div>" +
      '<div class="course-h-acts">' +
      (hasStudy ? '<button type="button" class="btn primary" id="study" data-sb-target>Άνοιγμα χώρου μελέτης</button>' : "") +
      '<button type="button" class="btn small" id="close-course" aria-label="Κλείσιμο μαθήματος">Κλείσιμο</button></div></div>' +
      '<p id="course-err" class="formmsg" role="alert"></p>' +
      (c.source !== "demo" ? '<section class="ufx" id="ufx" aria-label="Βιντεοδιαλέξεις"></section>' : "") +
      body +
      '<div class="course-foot"><button type="button" class="lnk del small-btn" id="del-course">Αφαίρεση μαθήματος από το StudentBridge</button></div>';
    if ($("ufx") && window.StudentBridge.uniflix) window.StudentBridge.uniflix.mount($("ufx"), c);
    if ($("close-course")) $("close-course").onclick = function () { openCourse(c.id, false); };
    if ($("study")) $("study").onclick = function () {
      $("study").disabled = true;
      $("study").textContent = "Άνοιγμα χώρου μελέτης…";
      $("course-err").textContent = "";
      api("/api/lessons/from-course/" + encodeURIComponent(c.id), {method: "POST"})
        .then(function (l) { location.href = "/workspace/" + l.id; })
        .catch(function (e) {
          $("study").disabled = false;
          $("study").textContent = "Άνοιγμα χώρου μελέτης";
          $("course-err").textContent = e.message || "Δεν άνοιξε ο χώρος μελέτης.";
        });
    };
    $("del-course").onclick = function () {
      if (!confirm("Να αφαιρεθεί το «" + c.title + "» και όλα τα αρχεία του από αυτόν τον υπολογιστή; Στο eClass δεν αλλάζει τίποτα.")) return;
      api("/api/library/courses/" + c.id, {method: "DELETE"}).then(function () { state.open = null; $("course").hidden = true; load(); })
        .catch(function (e) { $("course-err").textContent = e.message; });
    };
    filter();
  }

  $("course").addEventListener("click", function (e) {
    var t = e.target;
    // Same tab, inside the platform (UX5): ClearNotes opens with this file chosen; pass course context for breadcrumb/back.
    if (t.dataset.open) {
      var q = new URLSearchParams({resource: t.dataset.open, name: t.dataset.name || ""});
      if (state.detail && state.detail.id) {
        q.set("course", state.detail.id);
        if (state.detail.title) q.set("course_title", state.detail.title);
      }
      location.href = "/clearnotes?" + q.toString();
    }
    if (t.dataset.del) {
      if (!confirm("Να διαγραφεί αυτό το στοιχείο από το StudentBridge;")) return;
      api("/api/library/resources/" + t.dataset.del, {method: "DELETE"}).then(load);
    }
  });

  function filter() {
    var q = $("q").value.trim().toLowerCase();
    var folders = document.querySelectorAll("#course details.folder");
    Array.prototype.forEach.call(folders, function (det) {
      var rows = det.querySelectorAll(".items li");
      var hits = 0;
      Array.prototype.forEach.call(rows, function (li) {
        var match = !q || (li.dataset.title || "").indexOf(q) >= 0;
        li.hidden = !match;
        if (match) hits++;
      });
      if (q) {
        det.hidden = hits === 0;
        if (hits > 0) det.open = true;
      } else {
        det.hidden = false;
        det.open = det.getAttribute("data-default-open") === "1";
      }
    });
  }
  $("q").oninput = filter;

  $("pair").onclick = function () {
    api("/api/connect/code", {method: "POST"}).then(function (d) {
      $("paircode").hidden = false;
      $("paircode").textContent = d.code.slice(0, 4) + " " + d.code.slice(4);
      $("paircode").title = "Ισχύει 10 λεπτά, για μία σύνδεση";
    }).catch(function (e) { $("paircode").hidden = false; $("paircode").textContent = e.message; });
  };

  function loadDemoCourses(btn) {
    if (btn) btn.disabled = true;
    api("/api/library/demo", {method: "POST"}).then(function () {
      return load().then(function () {
        var demos = state.courses.filter(function (c) { return c.source === "demo"; });
        if (demos.length) {
          demos.sort(function (a, b) { return (b.resources || 0) - (a.resources || 0); });
          openCourse(demos[0].id, false);
        }
      });
    }).catch(function () {}).finally(function () { if (btn) btn.disabled = false; });
  }
  $("demo").onclick = function () { loadDemoCourses($("demo")); };
  if ($("demo-empty")) $("demo-empty").onclick = function () { loadDemoCourses($("demo-empty")); };
  if ($("upload-empty")) $("upload-empty").onclick = function () {
    if ($("way-upload")) $("way-upload").open = true;
    if ($("up-file")) { $("up-file").scrollIntoView({block: "center"}); $("up-file").focus(); }
  };

  $("up").onsubmit = function (e) {
    e.preventDefault();
    var f = $("up-file").files[0];
    if (!f) return;
    var fd = new FormData();
    fd.append("file", f);
    fd.append("course", $("up-course").value || "Τα αρχεία μου");
    $("up-msg").textContent = "Ανέβασμα…";
    api("/api/library/upload", {method: "POST", body: fd}).then(function (r) {
      $("up-msg").textContent = r.outcome === "same" ? "Υπάρχει ήδη στη βιβλιοθήκη." : "Προστέθηκε στη βιβλιοθήκη.";
      $("up-file").value = "";
      state.open = r.course;
      load();
    }).catch(function (e) { $("up-msg").textContent = e.message; });
  };

  api("/api/status").then(function (s) {
    $("profile").innerHTML = s.profiles.map(function (p) {
      return '<option value="' + esc(p.id) + '">' + esc(p.name) + "</option>";
    }).join("");
    window.StudentBridge.ready.then(function (p) { if (p.reading_profile) $("profile").value = p.reading_profile; });
  }).catch(function () {
    $("profile").innerHTML = '<option value="clean">Καθαρή μορφή</option>';
  });
  $("profile").onchange = function () { window.StudentBridge.saveProfile({reading_profile: $("profile").value}); };

  load();
})();
