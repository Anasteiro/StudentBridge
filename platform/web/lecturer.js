/* Wave 2.5 Lecturer view: "Έλεγξε τις διαφάνειές μου" (POST /api/lecturer/check & GET /api/lecturer/check/{rid}),
   honest k>=5 anonymity notice, and local ClearNotes AI quality metrics. */
(function () {
  "use strict";

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c];
    });
  }

  function sevClass(sev) {
    if (sev === 0 || sev === 1) return "high";
    if (sev === 2 || sev === 3) return "medium";
    return "low";
  }

  function sevLabel(sev) {
    if (sev === 0 || sev === 1) return "Υψηλή προτεραιότητα";
    if (sev === 2 || sev === 3) return "Μέτρια προτεραιότητα";
    return "Χαμηλή προτεραιότητα";
  }

  function groupFindingsByPage(findings) {
    var byPage = {};
    (findings || []).forEach(function (f) {
      var p = Number(f.page) || 0;
      if (!byPage[p]) byPage[p] = [];
      byPage[p].push(f);
    });
    return Object.keys(byPage).map(Number).sort(function (a, b) { return a - b; }).map(function (page) {
      return {page: page, items: byPage[page]};
    });
  }

  function renderSlideReport(rep) {
    if (!rep) return "";
    var findings = rep.findings || [];
    var first = rep.first || [];
    var groups = groupFindingsByPage(findings);
    var totalCount = Object.keys(rep.counts || {}).reduce(function (acc, k) { return acc + (Number(rep.counts[k]) || 0); }, 0) || findings.length;
    var readingBits = [];
    if (rep.pages) readingBits.push(rep.pages === 1 ? "1 σελίδα" : rep.pages + " σελίδες");
    readingBits.push(totalCount === 0 ? "0 ευρήματα" : totalCount === 1 ? "1 εύρημα" : totalCount + " ευρήματα");
    if (rep.reading && rep.reading.words_per_sentence) {
      readingBits.push("μέσος όρος " + rep.reading.words_per_sentence + " λέξεις/πρόταση");
    }

    var methodBox = '<div class="lec-method ' + (rep.images_checked === false ? "is-warn" : "") + '" role="note">' +
      '<strong>Όρια του ελέγχου:</strong> ' + esc(rep.method || "Έλεγχος με κώδικα σε αυτόν τον υπολογιστή.") + "</div>";

    var todoHtml = "";
    if (first.length) {
      todoHtml = '<div class="lec-block"><h3>Τι να διορθώσεις πρώτα</h3><ol class="lec-todo">' +
        first.map(function (item) {
          var pages = (item.pages || []).map(function (p) {
            return '<button type="button" class="cite-chip lec-page-chip" data-lec-page="' + esc(p) + '">Σελ. ' + esc(p) + "</button>";
          }).join("");
          var more = item.count > (item.pages || []).length && (item.pages || []).length >= 12
            ? '<span class="muted xs">…</span>' : "";
          return '<li class="lec-todo-item">' +
            '<div class="lec-todo-h"><strong>' + esc(item.title) + '</strong>' +
            '<span class="badge ' + (item.kind === "scanned" || item.kind === "image_no_alt" ? "bad" : "warn") + '">' +
            esc(item.count === 1 ? "1 σημείο" : item.count + " σημεία") + "</span></div>" +
            '<p class="lec-todo-fix">' + esc(item.fix) + "</p>" +
            (pages ? '<div class="lec-chips" aria-label="Σελίδες">' + pages + more + "</div>" : "") +
            "</li>";
        }).join("") + "</ol></div>";
    } else {
      todoHtml = '<div class="state-box lec-ok"><p class="state-t">Δεν βρέθηκαν προβλήματα στους αυτόματους ελέγχους</p>' +
        '<p class="state-d">Δες παραπάνω τα όρια του ελέγχου (π.χ. αντίθεση χρωμάτων ή εικόνες σε PDF).</p></div>';
    }

    var byPageHtml = "";
    if (groups.length) {
      byPageHtml = '<div class="lec-block"><h3>Ευρήματα ανά σελίδα</h3><div class="lec-pages">' +
        groups.map(function (g) {
          var label = g.page === 0 ? "Όλο το αρχείο" : "Σελίδα " + g.page;
          var countLabel = g.items.length === 1 ? "1 εύρημα" : g.items.length + " ευρήματα";
          return '<details class="lec-page" id="lec-page-' + esc(g.page) + '"' + (g.page === 0 || groups.length <= 4 ? " open" : "") + ">" +
            '<summary><span class="lec-page-t">' + esc(label) + '</span><span class="badge">' + esc(countLabel) + "</span></summary>" +
            '<ul class="findings">' + g.items.map(function (f) {
              return '<li class="' + sevClass(f.severity) + '"><strong>' + esc(f.title) + "</strong>" +
                ' <span class="muted xs">(' + esc(sevLabel(f.severity)) + ")</span>" +
                (f.detail ? '<div class="lec-detail">«' + esc(f.detail) + "»</div>" : "") +
                '<div class="lec-fix">' + esc(f.fix) + "</div></li>";
            }).join("") + "</ul></details>";
        }).join("") + "</div></div>";
    }

    return '<div class="lec-report">' +
      '<div class="lec-rep-head"><div><h3>' + esc(rep.name || "Αρχείο") + '</h3>' +
      '<p class="muted small">' + esc(readingBits.join(" · ")) + "</p></div></div>" +
      methodBox + todoHtml + byPageHtml + "</div>";
  }

  var SIMULATED_COHORT = {
    simulated: true,
    total: 42,
    kMin: 5,
    groups: [
      {id: "dyslexia", label: "Δυσλεξία / άνετη ανάγνωση", count: 9},
      {id: "adhd", label: "ΔΕΠΥ / βοήθεια συγκέντρωσης", count: 7},
      {id: "deaf", label: "Κώφωση / βαρηκοΐα (Ελληνική Νοηματική)", count: 5},
      {id: "lowvision", label: "Χαμηλή όραση / μεγάλη γραμματοσειρά", count: 3},
      {id: "motor", label: "Κινητικά / χρήση χωρίς χέρια (FacePilot)", count: 2},
    ],
  };

  function renderSimulatedCohort(cohort, kMin) {
    var c = cohort || SIMULATED_COHORT;
    var minK = Number(kMin || c.kMin) || 5;
    var total = Math.max(1, Number(c.total) || 1);
    var rows = (c.groups || []).map(function (g) {
      var n = Number(g.count) || 0;
      var shown = n >= minK;
      if (shown) {
        var pct = Math.min(100, Math.max(8, Math.round((n / total) * 100)));
        return '<div class="lec-sim-row" role="listitem">' +
          '<span class="lec-sim-lbl">' + esc(g.label) + '</span>' +
          '<div class="lec-sim-track" aria-hidden="true"><div class="lec-sim-fill" style="width:' + pct + '%"></div></div>' +
          '<span class="lec-sim-val">' + esc(n) + ' φοιτητές</span>' +
          '</div>';
      }
      return '<div class="lec-sim-row is-hidden" role="listitem">' +
        '<span class="lec-sim-lbl">' + esc(g.label) + '</span>' +
        '<div class="lec-sim-track" aria-hidden="true"></div>' +
        '<span class="lec-sim-val">Κρύβεται (&lt; ' + esc(minK) + ')</span>' +
        '</div>';
    }).join("");
    return '<div class="lec-sim-grid" role="list" aria-label="Ενδεικτική προσομοίωση αναγκών τάξης (όχι πραγματικοί φοιτητές)">' +
      rows + '</div>' +
      '<p class="hint">Ενδεικτική προσομοίωση (' + esc(total) + ' φοιτητές, κατώφλι k ≥ ' + esc(minK) +
      '). Εμφανίζονται μόνο ομάδες με τουλάχιστον ' + esc(minK) + ' φοιτητές · κανένα όνομα, κανένα ατομικό προφίλ.</p>';
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      groupFindingsByPage: groupFindingsByPage,
      renderSlideReport: renderSlideReport,
      SIMULATED_COHORT: SIMULATED_COHORT,
      renderSimulatedCohort: renderSimulatedCohort,
    };
  }

  if (typeof document === "undefined" || typeof window === "undefined") return;

  var $ = function (id) { return document.getElementById(id); };
  var reduced = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)");

  /* ------------------------------------------------------------------ 1. Slide checker */
  var drop = $("lec-drop");
  var fileIn = $("lec-file");
  var resBox = $("lec-result");
  var errBox = $("lec-err");

  function setChecking(name) {
    errBox.textContent = "";
    resBox.hidden = false;
    resBox.innerHTML = '<div class="state-box is-loading" role="status">' +
      '<p class="state-t">Έλεγχος αρχείου «' + esc(name) + '»…</p>' +
      '<p class="state-d">Εκτελείται τοπικά σε αυτόν τον υπολογιστή (χωρίς AI, συνήθως ~1 δευτερόλεπτο).</p>' +
      '<div class="skel-stack" aria-hidden="true"><div class="skel w-60"></div><div class="skel w-80"></div></div></div>';
  }

  function showCheckResult(data) {
    resBox.hidden = false;
    resBox.innerHTML = renderSlideReport(data);
    resBox.scrollIntoView({behavior: reduced && reduced.matches ? "auto" : "smooth", block: "nearest"});
    var h = resBox.querySelector(".lec-rep-head h3");
    if (h) { h.setAttribute("tabindex", "-1"); h.focus({preventScroll: true}); }
  }

  function showCheckError(msg, retryFn) {
    resBox.hidden = false;
    resBox.innerHTML = '<div class="state-box is-error" role="alert">' +
      '<p class="state-t">Ο έλεγχος δεν ολοκληρώθηκε</p>' +
      '<p class="state-d">' + esc(msg || "Δεν ήταν δυνατή η ανάγνωση του αρχείου.") + "</p>" +
      (retryFn ? '<div class="state-acts"><button type="button" class="primary small-btn" id="lec-retry">Επανάληψη</button></div>' : "") +
      "</div>";
    var rb = $("lec-retry");
    if (rb && retryFn) rb.onclick = retryFn;
  }

  function checkUploadedFile(file) {
    if (!file) return;
    $("lec-filename").textContent = "Επιλέχθηκε: " + file.name;
    drop.classList.add("has");
    setChecking(file.name);
    var fd = new FormData();
    fd.append("file", file, file.name);
    fetch("/api/lecturer/check", {method: "POST", body: fd}).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (b) {
        if (!r.ok) throw new Error(b.detail || ("Σφάλμα διακομιστή (" + r.status + ")."));
        return b;
      });
    }).then(showCheckResult).catch(function (e) {
      showCheckError(e.message, function () { checkUploadedFile(file); });
    });
  }

  function checkResource(rid, name) {
    setChecking(name || "αρχείο μαθήματος");
    fetch("/api/lecturer/check/" + encodeURIComponent(rid)).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (b) {
        if (!r.ok) throw new Error(b.detail || ("Σφάλμα διακομιστή (" + r.status + ")."));
        return b;
      });
    }).then(showCheckResult).catch(function (e) {
      showCheckError(e.message, function () { checkResource(rid, name); });
    });
  }

  fileIn.addEventListener("change", function () {
    if (this.files && this.files[0]) checkUploadedFile(this.files[0]);
  });
  ["dragenter", "dragover"].forEach(function (ev) {
    drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add("over"); });
  });
  ["dragleave", "drop"].forEach(function (ev) {
    drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.remove("over"); });
  });
  drop.addEventListener("drop", function (e) {
    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]) checkUploadedFile(e.dataTransfer.files[0]);
  });

  resBox.addEventListener("click", function (e) {
    var chip = e.target.closest("[data-lec-page]");
    if (!chip) return;
    var pg = chip.getAttribute("data-lec-page");
    var el = $("lec-page-" + pg);
    if (el) {
      el.open = true;
      el.scrollIntoView({behavior: reduced && reduced.matches ? "auto" : "smooth", block: "start"});
      var sum = el.querySelector("summary");
      if (sum) sum.focus();
    }
  });

  /* Load checkable course files from library */
  function loadCourseFiles() {
    var box = $("lec-lib-files");
    box.innerHTML = '<p class="muted small">Φόρτωση αρχείων μαθημάτων…</p>';
    fetch("/api/library").then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (lib) {
      var courses = (lib && lib.courses) || [];
      if (!courses.length) {
        box.innerHTML = '<p class="muted small">Δεν υπάρχουν ακόμα μαθήματα στη βιβλιοθήκη. Ανέβασε ένα αρχείο αριστερά.</p>';
        return;
      }
      return Promise.all(courses.slice(0, 8).map(function (c) {
        return fetch("/api/library/courses/" + encodeURIComponent(c.id))
          .then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
      })).then(function (details) {
        var files = [];
        details.filter(Boolean).forEach(function (c) {
          (c.items || []).forEach(function (it) {
            if (it.kind === "file" && /\.(pptx|pdf|docx)$/i.test(it.filename || "")) {
              files.push({id: it.id, title: it.title || it.filename, filename: it.filename, course: c.title});
            }
          });
        });
        if (!files.length) {
          box.innerHTML = '<p class="muted small">Δεν βρέθηκαν αρχεία .pptx, .pdf ή .docx στα μαθήματα.</p>';
          return;
        }
        var shownLimit = 20;
        var allFiles = files;
        function renderList(query) {
          var q = String(query || "").trim().toLowerCase();
          var filtered = q ? allFiles.filter(function (f) {
            return (f.title + " " + f.filename + " " + f.course).toLowerCase().indexOf(q) >= 0;
          }) : allFiles;
          var list = filtered.slice(0, shownLimit);
          var ul = box.querySelector(".lec-file-list");
          var note = box.querySelector(".lec-file-note");
          ul.innerHTML = list.length ? list.map(function (f) {
            var ext = (f.filename.split(".").pop() || "").toUpperCase();
            return '<li><span class="ico" aria-hidden="true">' + esc(ext) + '</span>' +
              '<div class="lec-file-meta"><span class="it-t">' + esc(f.title) + '</span><span class="it-m">' + esc(f.course) + "</span></div>" +
              '<button type="button" class="btn small" data-sb-target data-check-rid="' + esc(f.id) + '" data-check-name="' + esc(f.filename) + '">Έλεγχος</button></li>';
          }).join("") : '<li class="muted small">Κανένα αρχείο δεν ταιριάζει με το φίλτρο.</li>';
          note.textContent = filtered.length > list.length
            ? "Εμφανίζονται τα πρώτα " + list.length + " από " + filtered.length + " αρχεία."
            : "";
        }
        box.innerHTML = (allFiles.length > 6
          ? '<label class="sr-only" for="lec-file-q">Αναζήτηση αρχείου</label><input type="search" id="lec-file-q" class="lec-file-q" placeholder="Φιλτράρισμα αρχείων…">'
          : "") + '<ul class="lec-file-list"></ul><p class="hint lec-file-note"></p>';
        renderList("");
        var qIn = box.querySelector("#lec-file-q");
        if (qIn) qIn.oninput = function () { renderList(qIn.value); };
      });
    }).catch(function () {
      box.innerHTML = '<p class="muted small">Δεν φορτώθηκαν τα αρχεία μαθημάτων. Μπορείς να ανεβάσεις αρχείο αριστερά.</p>';
    });
  }

  $("lec-lib-files").addEventListener("click", function (e) {
    var b = e.target.closest("[data-check-rid]");
    if (b) checkResource(b.getAttribute("data-check-rid"), b.getAttribute("data-check-name"));
  });
  var simEl = $("lec-sim-cohort");
  if (simEl) simEl.innerHTML = renderSimulatedCohort(SIMULATED_COHORT, 5);
  loadCourseFiles();
})();
