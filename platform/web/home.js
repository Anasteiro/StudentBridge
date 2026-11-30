/* Home: continue where you left off, study spaces, and the state of the three tools. */
(function () {
  "use strict";

  function fmtLessonDate(iso) {
    if (!iso) return "";
    var d = new Date(iso + "T12:00:00");
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleDateString("el-GR", {day: "numeric", month: "short", year: "numeric"});
  }

  function cleanLessonTitle(l) {
    if (!l) return "";
    return String(l.title || "").replace(/\s*\(μέρος \d+\)\s*$/, "") || l.title || l.course_title || "";
  }

  function lessonByline(l) {
    if (!l) return "";
    var bits = [];
    if (l.lecturers && l.lecturers.length) bits.push(l.lecturers.join(", "));
    if (l.date) bits.push(fmtLessonDate(l.date));
    if (l.part) bits.push("μέρος " + l.part);
    return bits.join(" · ");
  }

  function lessonSubline(l) {
    var shown = cleanLessonTitle(l);
    var by = lessonByline(l);
    var course = (l && l.course_title) || "";
    if (course && course !== shown && by) return course + " · " + by;
    return by || course;
  }

  function lessonBits(l) {
    var bits = [];
    if (l && l.captions_resource_id) bits.push("νοηματική");
    var mats = (l && l.material_resource_ids) || [];
    if (mats.length) bits.push(mats.length === 1 ? "1 αρχείο" : mats.length + " αρχεία");
    if (l && l.video && l.video.kind === "uniflix") bits.push("βίντεο Uniflix");
    else if (l && l.video && (l.video.kind === "delos" || l.video.kind === "url")) bits.push("βίντεο στην πηγή");
    return bits.join(" · ");
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      fmtLessonDate: fmtLessonDate,
      cleanLessonTitle: cleanLessonTitle,
      lessonByline: lessonByline,
      lessonSubline: lessonSubline,
      lessonBits: lessonBits,
    };
  }

  if (typeof document === "undefined" || typeof window === "undefined") return;

  var $ = function (id) { return document.getElementById(id); };
  var SB = window.StudentBridge, esc = SB.esc;
  var NAMES = {clean: "Καθαρή μορφή", dyslexia: "Δυσλεξία", adhd: "Συγκέντρωση", easy: "Εύκολη ανάγνωση", lowvision: "Χαμηλή όραση"};
  var LAST = "sb.lastLesson";

  var h = new Date().getHours();
  $("hello").textContent = h < 5 ? "Καλό βράδυ" : h < 12 ? "Καλημέρα" : h < 20 ? "Καλησπέρα" : "Καλό βράδυ";

  function updateTools(p) {
    if (!p) return;
    var cn = $("t-cn");
    cn.textContent = NAMES[p.reading_profile] || "Καθαρή μορφή";
    cn.className = "s badge" + (p.reading_profile && p.reading_profile !== "clean" ? " ok" : "");
    var fpOn = !!(p.facepilot && p.facepilot.enabled);
    var fp = $("t-fp");
    fp.textContent = fpOn ? "Ενεργό" : "Ανενεργό";
    fp.className = "s badge" + (fpOn ? " ok" : "");
  }
  SB.ready.then(updateTools);
  window.addEventListener("sb:profile", function (e) { updateTools(e.detail); });

  SB.sign.then(function (s) {
    SB.ready.then(function (p) {
      var el = $("t-sign");
      var on = s.available && p.sign && p.sign.enabled;
      el.textContent = !s.available ? "Δεν τρέχει" : on ? "Ενεργή" : "Διαθέσιμη";
      el.className = "s badge" + (on ? " ok" : "");
    });
  });

  $("open-onb").onclick = function () {
    if (SB.openOnboarding) SB.openOnboarding();
    else location.href = "/settings#needs-h";
  };

  function draw(list) {
    var empty = !list || !list.length;
    $("lessons-loading").hidden = true;
    $("lessons-err").hidden = true;
    $("lessons").hidden = empty;
    if ($("lessons-card")) $("lessons-card").hidden = empty;
    if ($("welcome-first")) $("welcome-first").hidden = !empty;
    if ($("home-cols")) $("home-cols").classList.toggle("is-empty", empty);
    $("lessons").innerHTML = (list || []).map(function (l) {
      var title = cleanLessonTitle(l);
      var sub = lessonSubline(l);
      return '<li><a class="row" data-sb-target href="/workspace/' + esc(l.id) + '"><span><span class="t">' + esc(title) +
        '</span>' + (sub ? '<br><span class="m">' + esc(sub) + '</span>' : "") +
        '</span><span class="m">' + esc(lessonBits(l)) + "</span></a></li>";
    }).join("");
    if (empty) { $("continue").hidden = true; return; }
    var lastId = null;
    try { lastId = localStorage.getItem(LAST); } catch (e) {}
    var last = list.filter(function (l) { return l.id === lastId; })[0] || list[0];
    var contTitle = cleanLessonTitle(last);
    var contBy = lessonByline(last);
    var contBits = lessonBits(last);
    var contMeta = [contBy, contBits].filter(Boolean).join(" · ");
    $("cont-course").textContent = (last.course_title && last.course_title !== contTitle) ? last.course_title : "Συνέχεια μελέτης";
    $("cont-h").textContent = contTitle;
    $("cont-go").href = "/workspace/" + last.id;
    $("cont-meta").textContent = contMeta;
    $("cont-meta").hidden = !contMeta;
    $("continue").hidden = false;
    $("cont-quote").textContent = "";
  }

  function loadLessons() {
    if ($("lessons-card")) $("lessons-card").hidden = false;
    if ($("welcome-first")) $("welcome-first").hidden = true;
    if ($("home-cols")) $("home-cols").classList.remove("is-empty");
    $("lessons-loading").hidden = false;
    $("lessons-err").hidden = true;
    $("lessons").hidden = true;
    fetch("/api/lessons").then(function (r) {
      if (!r.ok) throw new Error("Σφάλμα διακομιστή (" + r.status + "). Δοκίμασε ξανά.");
      return r.json();
    }).then(draw).catch(function (e) {
      $("lessons-loading").hidden = true;
      $("lessons-err-msg").textContent = e.message || "Δεν υπάρχει απάντηση από τον τοπικό διακομιστή του StudentBridge.";
      $("lessons-err").hidden = false;
    });
  }
  $("lessons-retry").onclick = loadLessons;
  loadLessons();

  $("demo").onclick = function () {
    var b = $("demo");
    b.disabled = true;
    b.textContent = "Προετοιμασία δοκιμαστικού…";
    $("demo-msg").textContent = "";
    fetch("/api/library/demo", {method: "POST"}).then(function () { return fetch("/api/library"); })
      .then(function (r) { return r.json(); })
      .then(function (lib) {
        var tries = lib.courses.filter(function (c) { return c.source === "demo"; });
        function next(i) {
          if (i >= tries.length) throw new Error("Δεν βρέθηκε δοκιμαστικό μάθημα με νοηματική.");
          return fetch("/api/library/courses/" + tries[i].id).then(function (r) { return r.json(); }).then(function (c) {
            var hasCaptions = c.items.some(function (it) { return /\.(vtt|srt)$/i.test(it.filename || ""); });
            if (!hasCaptions) return next(i + 1);
            return fetch("/api/lessons/from-course/" + c.id, {method: "POST"}).then(function (r) {
              if (!r.ok) throw new Error("Ο χώρος μελέτης δεν δημιουργήθηκε.");
              return r.json();
            });
          });
        }
        return next(0);
      })
      .then(function (l) { location.href = "/workspace/" + l.id; })
      .catch(function (e) { $("demo-msg").textContent = e.message; b.disabled = false; b.textContent = "Άνοιγμα δοκιμαστικού μαθήματος"; });
  };
})();
