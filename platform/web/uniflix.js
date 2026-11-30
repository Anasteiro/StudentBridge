/* Recorded lectures from Uniflix on a course page: the matched Uniflix course (with why we think it's the right one),
   the lecture list, and one click into the study space. StudentBridge.uniflix.mount(element, course). */
(function () {
  "use strict";
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
    return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]; }); };
  var DAYS = ["Κυριακή", "Δευτέρα", "Τρίτη", "Τετάρτη", "Πέμπτη", "Παρασκευή", "Σάββατο"];
  var MONTHS = ["Ιανουαρίου", "Φεβρουαρίου", "Μαρτίου", "Απριλίου", "Μαΐου", "Ιουνίου", "Ιουλίου", "Αυγούστου",
                "Σεπτεμβρίου", "Οκτωβρίου", "Νοεμβρίου", "Δεκεμβρίου"];

  function api(path, opts) {
    return fetch(path, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (b) {
        if (!r.ok) { var e = new Error(b.detail || ("Σφάλμα " + r.status)); e.status = r.status; throw e; }
        return b;
      });
    });
  }
  function day(iso) {
    if (!iso) return "Χωρίς ημερομηνία";
    var d = new Date(iso + "T12:00:00");
    return DAYS[d.getDay()] + " " + d.getDate() + " " + MONTHS[d.getMonth()] + (d.getFullYear() !== new Date().getFullYear() ? " " + d.getFullYear() : "");
  }
  function length(s) {
    if (!s) return "";
    var m = Math.round(s / 60);
    return m >= 55 && m <= 65 ? "1 ώρα" : m > 65 ? Math.floor(m / 60) + " ώρ. " + (m % 60) + " λ." : m + " λεπτά";
  }
  function surname(n) { return String(n || "").split(/\s+/)[0]; }   // Uniflix writes the surname first
  function list(names) {
    return names.length <= 1 ? names.join("") : names.slice(0, -1).join(", ") + " και " + names[names.length - 1];
  }

  function mount(el, course) {
    var st = {showAll: false, onlyMine: true, data: null};
    el.innerHTML = '<h3 class="sec-h">Βιντεοδιαλέξεις</h3><p class="status">Αναζήτηση διαλέξεων στο Uniflix…</p>';

    function why(link) {
      if (link.how === "linked") return "Ο σύνδεσμος υπάρχει μέσα στο μάθημα στο eClass.";
      if (link.how === "student") return "Το διάλεξες εσύ.";
      var m = (link.matched || []).map(function (x) { return surname(x.uniflix); });
      return m.length ? "Ταιριάζουν ο τίτλος και " + (m.length > 1 ? "οι διδάσκοντες " : "ο διδάσκων ") + list(m) + "." : "Ταιριάζει ο τίτλος.";
    }

    function drawCandidates(info) {
      var c = info.candidates || [];
      var rows = c.map(function (x) {
        var ev = x.verdict === "other-lecturers" ? "Άλλοι διδάσκοντες: " + esc(list(x.lecturers.slice(0, 3).map(surname)))
          : x.matched.length ? "Κοινός διδάσκων: " + esc(list(x.matched.map(function (m) { return surname(m.uniflix); })))
          : x.lecturers.length ? "Διδάσκοντες: " + esc(list(x.lecturers.slice(0, 3).map(surname))) : "";
        return '<li><span class="ico">UFX</span><div><div class="it-t">' + esc(x.title) + '</div><div class="it-m">' +
          [x.department || "Τμήμα άγνωστο", x.lectures ? x.lectures + "+ διαλέξεις" : ""].filter(Boolean).map(esc).join(" · ") + "</div>" +
          (ev ? '<div class="it-m">' + ev + "</div>" : "") + '</div><div class="acts"><button type="button" class="btn small" data-pick="' +
          esc(x.id) + '">Επιλογή</button></div></li>';
      }).join("");
      el.innerHTML = '<h3 class="sec-h">Βιντεοδιαλέξεις</h3>' +
        (c.length ? '<p class="hint">Βρέθηκαν μαθήματα με αυτόν τον τίτλο στο Uniflix, αλλά ' +
          (info.instructors.length ? "κανένα με τους διδάσκοντές σου με βεβαιότητα" : "δεν ξέρουμε τους διδάσκοντές σου για να το επιβεβαιώσουμε") +
          '. Ποιο είναι το δικό σου;</p><ul class="items">' + rows + "</ul>"
          : '<p class="hint">Δεν βρέθηκαν βιντεοδιαλέξεις για αυτό το μάθημα στο Uniflix. Δεν τις προσφέρουν όλα τα τμήματα.</p>') +
        '<form class="ufx-paste" id="ufx-paste"><label for="ufx-url">Έχεις τη διεύθυνση του μαθήματος στο Uniflix;</label>' +
        '<div class="row-in"><input id="ufx-url" type="url" placeholder="https://uniflix.uoa.gr/vod/search?c=…">' +
        '<button type="submit" class="btn small">Σύνδεση</button></div><p class="formmsg" id="ufx-msg" role="alert"></p></form>' +
        (c.length ? '<button type="button" class="quiet small-btn" id="ufx-none">Αυτό το μάθημα δεν έχει βιντεοδιαλέξεις</button>' : "");
      el.querySelectorAll("[data-pick]").forEach(function (b) {
        b.onclick = function () { b.disabled = true; save({id: b.getAttribute("data-pick")}); };
      });
      el.querySelector("#ufx-paste").onsubmit = function (e) { e.preventDefault(); save({url: el.querySelector("#ufx-url").value}); };
      var none = el.querySelector("#ufx-none");
      if (none) none.onclick = function () { api(base(), {method: "DELETE"}).then(start); };
    }

    function save(body) {
      api(base(), {method: "PUT", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)})
        .then(start).catch(function (e) { var m = el.querySelector("#ufx-msg"); if (m) m.textContent = e.message; });
    }
    function base() { return "/api/library/courses/" + encodeURIComponent(course.id) + "/uniflix"; }

    function drawLectures() {
      var d = st.data, link = d.link;
      var anyOther = d.lectures.some(function (x) { return !x.mine; });
      var shown = d.lectures.filter(function (x) { return x.mine || !st.onlyMine || !anyOther; });
      var total = shown.length;
      if (!st.showAll) shown = shown.slice(0, 8);
      var byDay = [];
      shown.forEach(function (x) {
        var g = byDay[byDay.length - 1];
        if (!g || g.date !== x.date) byDay.push(g = {date: x.date, items: []});
        g.items.push(x);
      });
      el.innerHTML = '<div class="ufx-h"><h3 class="sec-h">Βιντεοδιαλέξεις</h3><span class="src">Uniflix</span></div>' +
        '<p class="hint">«' + esc(link.title) + "»" + (link.department ? " · " + esc(link.department) : "") + ". " + esc(why(link)) +
        ' <button type="button" class="quiet small-btn" id="ufx-change">Δεν είναι αυτό</button></p>' +
        '<p class="formmsg" id="ufx-err" role="alert"></p>' +
        (anyOther ? '<label class="inline small"><input type="checkbox" id="ufx-mine"' + (st.onlyMine ? " checked" : "") +
          "> Μόνο οι διαλέξεις των διδασκόντων μου</label>" : "") +
        (byDay.length ? byDay.map(function (g) {
          return '<h4 class="day-h">' + esc(day(g.date)) + '</h4><ul class="items lectures">' + g.items.map(function (x) {
            var cap = x.captions === "ready" ? '<span class="badge ok">Νοηματική έτοιμη</span>' :
              x.captions === "working" ? '<span class="badge">Νοηματική σε εξέλιξη</span>' : "";
            var meta = [
              x.lecturers && x.lecturers.length ? x.lecturers.join(", ") : "",
              x.seconds ? length(x.seconds) : "",
              x.room || "",
            ].filter(Boolean).join(" · ");
            return '<li><span class="ico">' + (x.part ? "Μ" + x.part : "ΒΙΝΤ") + '</span><div><div class="it-t">' +
              esc(x.part ? "Μέρος " + x.part : x.title) + '</div><div class="it-m">' + esc(meta) + "</div></div>" +
              '<div class="acts">' + cap + '<button type="button" class="btn small ghost" data-lecture="' + esc(x.id) +
              '" data-sb-target>Παρακολούθηση</button></div></li>';
          }).join("") + "</ul>";
        }).join("") : '<p class="hint">Δεν υπάρχουν ακόμα διαλέξεις.</p>') +
        (total > shown.length ? '<button type="button" class="btn small" id="ufx-more">Όλες οι διαλέξεις (' + total + ")</button>" : "");
      el.querySelectorAll("[data-lecture]").forEach(function (b) {
        b.onclick = function () {
          b.disabled = true; b.textContent = "Άνοιγμα…";
          var err = el.querySelector("#ufx-err");
          if (err) err.textContent = "";
          api("/api/uniflix/lectures/" + b.getAttribute("data-lecture") + "/open?course_id=" + encodeURIComponent(course.id), {method: "POST"})
            .then(function (l) { location.href = "/workspace/" + l.id; })
            .catch(function (e) {
              b.disabled = false; b.textContent = "Παρακολούθηση";
              if (err) err.textContent = e.message || "Δεν άνοιξε η διάλεξη.";
            });
        };
      });
      var more = el.querySelector("#ufx-more");
      if (more) more.onclick = function () { st.showAll = true; drawLectures(); };
      var mine = el.querySelector("#ufx-mine");
      if (mine) mine.onchange = function () { st.onlyMine = mine.checked; drawLectures(); };
      el.querySelector("#ufx-change").onclick = function () {
        api(base() + "?refresh=1").then(function (info) { drawCandidates(info); });
      };
    }

    function start() {
      api(base()).then(function (info) {
        if (!info.enabled && !info.link) {
          el.innerHTML = '<h3 class="sec-h">Βιντεοδιαλέξεις</h3><p class="hint">Η σύνδεση με το Uniflix είναι κλειστή. ' +
            '<a href="/settings#conn-h">Ενεργοποίηση στις Ρυθμίσεις</a> για να βρούμε τις διαλέξεις του μαθήματος.</p>';
          return;
        }
        if (info.link && info.link.how === "none") {
          el.innerHTML = '<h3 class="sec-h">Βιντεοδιαλέξεις</h3><p class="hint">Σημείωσες ότι αυτό το μάθημα δεν έχει βιντεοδιαλέξεις. ' +
            '<button type="button" class="quiet small-btn" id="ufx-again">Νέα αναζήτηση</button></p>';
          el.querySelector("#ufx-again").onclick = function () { api(base() + "?refresh=1").then(drawCandidates); };
          return;
        }
        if (!info.link || !info.link.id) { drawCandidates(info); return; }
        return api("/api/library/courses/" + encodeURIComponent(course.id) + "/lectures").then(function (d) {
          st.data = d; drawLectures();
        });
      }).catch(function (e) {
        el.innerHTML = '<h3 class="sec-h">Βιντεοδιαλέξεις</h3><p class="formmsg">' + esc(e.message) +
          '</p><button type="button" class="btn small" id="ufx-retry">Επανάληψη</button>';
        el.querySelector("#ufx-retry").onclick = start;
      });
    }
    start();
  }

  window.StudentBridge = window.StudentBridge || {};
  window.StudentBridge.uniflix = {mount: mount};
})();
