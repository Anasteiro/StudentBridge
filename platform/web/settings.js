/* Settings: every control writes straight into the shared profile (PUT /api/profile) and the whole page follows. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var SB = window.StudentBridge, esc = SB.esc;
  var form = $("f"), timer = null, pending = {};
  var PROFILES = [
    ["clean", "Καθαρή μορφή", "Ίδιο κείμενο, καθαρή διάταξη, χωρίς αλλαγές στη διατύπωση."],
    ["dyslexia", "Δυσλεξία", "Πιο κοντές προτάσεις, ευανάγνωστη γραμματοσειρά, περισσότερο διάστιχο."],
    ["adhd", "Συγκέντρωση", "Τα βασικά σημεία πρώτα, μικρά κομμάτια, περίληψη ανά ενότητα."],
    ["easy", "Εύκολη ανάγνωση", "Απλές λέξεις και εξηγήσεις για τους δύσκολους όρους."],
    ["lowvision", "Χαμηλή όραση", "Μεγάλα γράμματα, ισχυρή αντίθεση, περιγραφές εικόνων."],
  ];
  $("profiles").innerHTML = PROFILES.map(function (p) {
    return '<label class="profile"><input type="radio" name="reading_profile" value="' + p[0] + '"><span class="p-name">' +
      esc(p[1]) + '</span><span class="p-short">' + esc(p[2]) + "</span></label>";
  }).join("");

  var OUT = {
    font_scale: function (v) { return Math.round(v * 100) + "%"; },
    tts_rate: function (v) { return Number(v).toFixed(1) + "×"; },
    sign_speed: function (v) { return Number(v).toFixed(1) + "×"; },
    fp_sensitivity: function (v) { return v < 0.34 ? "χαμηλή" : v < 0.67 ? "μέτρια" : "υψηλή"; },
    fp_dwell: function (v) { return (v / 1000).toFixed(1) + " δ"; },
  };
  function out(id) { $(id + "-o").textContent = OUT[id]($(id).value); }

  function fill(p) {
    if (!p) return;
    form.querySelectorAll("input[name=theme]").forEach(function (r) { r.checked = r.value === p.theme; });
    form.querySelectorAll("input[name=reading_profile]").forEach(function (r) { r.checked = r.value === p.reading_profile; });
    form.querySelectorAll("input[name=fp_select]").forEach(function (r) {
      r.checked = r.value === ((p.facepilot && p.facepilot.select === "wink") ? "blink" : (p.facepilot && p.facepilot.select)); });
    form.querySelectorAll("input[name=needs]").forEach(function (c) { c.checked = (p.needs || []).indexOf(c.value) >= 0; });
    $("font_scale").value = p.font_scale || 1;
    $("reduce_motion").checked = !!p.reduce_motion;
    $("tts_rate").value = (p.tts && p.tts.rate) || 1;
    $("sign_enabled").checked = !!(p.sign && p.sign.enabled);
    $("sign_speed").value = (p.sign && p.sign.speed) || 1;
    $("sign_show_spelled").checked = !p.sign || p.sign.show_spelled !== false;
    $("fp_enabled").checked = !!(p.facepilot && p.facepilot.enabled);
    $("fp_sensitivity").value = (p.facepilot && p.facepilot.sensitivity != null) ? p.facepilot.sensitivity : 0.5;
    $("fp_dwell").value = (p.facepilot && p.facepilot.dwell_ms) || 1200;
    $("conn_uniflix").checked = !p.connections || p.connections.uniflix !== false;
    Object.keys(OUT).forEach(out);
  }

  function merge(a, b) {
    Object.keys(b).forEach(function (k) {
      if (b[k] && typeof b[k] === "object" && !Array.isArray(b[k])) a[k] = merge(a[k] || {}, b[k]); else a[k] = b[k];
    });
    return a;
  }
  function save(patch, now) {
    pending = merge(pending, patch);
    clearTimeout(timer);
    timer = setTimeout(function () {
      var send = pending; pending = {};
      $("saved").textContent = "Αποθήκευση…";
      SB.saveProfile(send).then(function () { $("saved").textContent = "Αποθηκεύτηκε"; })
        .catch(function () { $("saved").textContent = "Δεν αποθηκεύτηκε. Τρέχει το StudentBridge;"; });
    }, now ? 0 : 250);
  }

  form.addEventListener("input", function (e) {
    var t = e.target, id = t.id;
    if (OUT[id]) out(id);
    if (t.name === "theme" || t.name === "reading_profile") save(JSON.parse('{"' + t.name + '":"' + t.value + '"}'), true);
    else if (id === "font_scale") save({font_scale: Number(t.value)});
    else if (id === "reduce_motion") save({reduce_motion: t.checked}, true);
    else if (id === "tts_rate") save({tts: {rate: Number(t.value)}});
    else if (id === "sign_enabled") save({sign: {enabled: t.checked}}, true);
    else if (id === "sign_speed") save({sign: {speed: Number(t.value)}});
    else if (id === "sign_show_spelled") save({sign: {show_spelled: t.checked}}, true);
    else if (id === "conn_uniflix") save({connections: {uniflix: t.checked}}, true);
    else if (id === "fp_enabled") save({facepilot: {enabled: t.checked}}, true);
    else if (t.name === "fp_select") save({facepilot: {select: t.value}}, true);
    else if (id === "fp_sensitivity") save({facepilot: {sensitivity: Number(t.value)}});
    else if (id === "fp_dwell") save({facepilot: {dwell_ms: Number(t.value)}});
    else if (t.name === "needs") save({needs: Array.prototype.slice.call(form.querySelectorAll("input[name=needs]:checked"))
      .map(function (c) { return c.value; })}, true);
  });
  form.addEventListener("submit", function (e) { e.preventDefault(); });

  $("reopen-onb").onclick = function () {
    if (SB.openOnboarding) SB.openOnboarding();
  };

  $("reset").onclick = function () {
    fetch("/api/profile/reset", {method: "POST"}).then(function (r) { return r.json(); }).then(function (p) {
      fill(p);
      SB.saveProfile({onboarded: true}).then(function () { $("saved").textContent = "Οι ρυθμίσεις επανήλθαν στις αρχικές τιμές"; });
    }).catch(function () { $("saved").textContent = "Δεν έγινε επαναφορά. Δοκίμασε ξανά."; });
  };

  if ($("erase-open")) {
    $("erase-open").onclick = function () {
      $("erase-box").hidden = false;
      $("erase-msg").textContent = "";
      $("erase-confirm").value = "";
      $("erase-confirm").focus();
    };
    $("erase-cancel").onclick = function () {
      $("erase-box").hidden = true;
      $("erase-msg").textContent = "";
    };
    $("erase-go").onclick = function () {
      var word = $("erase-confirm").value.trim();
      $("erase-msg").textContent = "";
      if (word !== "ΔΙΑΓΡΑΦΗ") {
        $("erase-msg").textContent = "Γράψε ακριβώς «ΔΙΑΓΡΑΦΗ» για επιβεβαίωση.";
        $("erase-confirm").focus();
        return;
      }
      $("erase-go").disabled = true;
      fetch("/api/me/erase", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({confirm: word}),
      }).then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (b) {
          if (!r.ok) throw new Error(b.detail || ("Σφάλμα " + r.status));
          return b;
        });
      }).then(function () {
        try { localStorage.clear(); } catch (e) {}
        $("erase-box").hidden = true;
        $("erase-done").textContent = "Όλα τα προσωπικά σου δεδομένα διαγράφηκαν από αυτόν τον υπολογιστή.";
        return fetch("/api/profile").then(function (r) { return r.json(); }).then(fill);
      }).catch(function (e) {
        $("erase-msg").textContent = e.message || "Η διαγραφή δεν ολοκληρώθηκε. Δοκίμασε ξανά.";
      }).finally(function () {
        $("erase-go").disabled = false;
      });
    };
  }

  // calibration needs a running FacePilot
  function fpRunning() {
    var on = !!window.StudentBridgeFacePilot && $("fp_enabled").checked;
    $("calibrate").disabled = !on;
    $("cal-hint").textContent = on ? "Διαρκεί περίπου 10 δευτερόλεπτα, σε 3 απλά βήματα στα ελληνικά."
      : "Χρειάζεται ενεργό FacePilot. Διαρκεί περίπου 10 δευτερόλεπτα, με απλά βήματα στα ελληνικά.";
  }
  setInterval(fpRunning, 1000);
  $("calibrate").onclick = function () {
    var fp = window.StudentBridgeFacePilot;
    if (!fp) return;
    $("calibrate").disabled = true;
    fp.calibrate().then(function (res) {
      $("cal-hint").textContent = res ? "Έγινε. Τα όρια προσαρμόστηκαν στο πρόσωπό σου." :
        "Δεν φάνηκε καθαρά το πρόσωπο. Δοκίμασε με περισσότερο φως.";
    }).finally(fpRunning);
  };
  fetch("/facepilot/models/face_landmarker.task", {method: "HEAD"}).then(function (r) { $("fp-missing").hidden = r.ok; })
    .catch(function () { $("fp-missing").hidden = false; });

  /* ---- Private ClearNotes quality counts (collapsed by default, counts only — never feedback excerpts) ---- */
  var CNQ_NAMES = {clean: "Καθαρή μορφή", dyslexia: "Δυσλεξία", adhd: "Συγκέντρωση / ΔΕΠΥ", easy: "Εύκολη ανάγνωση", lowvision: "Χαμηλή όραση"};
  var cnqLoaded = false;
  function loadCnq() {
    if (!$("cnq-details")) return;
    $("cnq-loading").hidden = false;
    $("cnq-err").hidden = true;
    $("cnq-empty").hidden = true;
    $("cnq-content").hidden = true;
    fetch("/api/insights").then(function (r) {
      if (!r.ok) throw new Error("Σφάλμα διακομιστή (" + r.status + ").");
      return r.json();
    }).then(function (d) {
      cnqLoaded = true;
      $("cnq-loading").hidden = true;
      $("cnq-meta").textContent = d.runs + " εκτελέσεις · μοντέλο " + d.model + " · οδηγίες " + d.prompts +
        (d.avg_words_per_sentence ? " · μέσος όρος λέξεων/πρόταση " + d.avg_words_per_sentence[0] + " → " + d.avg_words_per_sentence[1] : "");
      var hasData = d.runs > 0 || Object.keys(d.profiles || {}).length > 0 || Object.keys(d.votes || {}).length > 0;
      if (!hasData) { $("cnq-empty").hidden = false; return; }
      $("cnq-content").hidden = false;
      var rows = Object.keys(d.profiles || {}).map(function (k) {
        var p = d.profiles[k], acc = p.accepted || 0, kept = p.kept || 0, tot = acc + kept;
        return '<tr><th scope="row">' + esc(CNQ_NAMES[k] || k) + "</th><td>" + p.runs + "</td><td>" + acc + "</td><td>" + kept +
          "</td><td>" + (tot ? Math.round(100 * acc / tot) + "%" : "–") + "</td></tr>";
      }).join("");
      $("cnq-profiles").innerHTML = rows ? '<table class="plain"><thead><tr><th scope="col">Προφίλ</th><th scope="col">Αρχεία</th>' +
        '<th scope="col">Δεκτά</th><th scope="col">Πρωτότυπο</th><th scope="col">Επιτυχία</th></tr></thead><tbody>' + rows + "</tbody></table>"
        : '<p class="muted small">Δεν υπάρχουν ακόμα δεδομένα ανά προφίλ.</p>';
      var reasons = d.reasons || [];
      $("cnq-reasons").className = "reasons-list" + (reasons.length ? "" : " is-empty");
      $("cnq-reasons").innerHTML = reasons.length ? reasons.map(function (r) {
        return "<li>" + esc(r[0]) + ' <span class="muted">(' + r[1] + ")</span></li>";
      }).join("") : '<li class="muted small">Καμία απόρριψη από τους ελέγχους ακρίβειας.</li>';
      var votes = Object.keys(d.votes || {}).map(function (k) {
        return '<div class="vote-row"><strong>' + esc(CNQ_NAMES[k] || k) + '</strong><span class="vote-counts">' +
          '<span class="vote-pos">Θετικές: ' + (d.votes[k].up || 0) + '</span>' +
          '<span class="vote-neg">Αρνητικές: ' + (d.votes[k].down || 0) + "</span></span></div>";
      }).join("");
      $("cnq-votes").innerHTML = votes || '<p class="muted small">Καμία αξιολόγηση ακόμα.</p>';
    }).catch(function (e) {
      $("cnq-loading").hidden = true;
      $("cnq-err-msg").textContent = e.message || "Δεν υπάρχει απάντηση από τον τοπικό διακομιστή.";
      $("cnq-err").hidden = false;
    });
  }
  if ($("cnq-details")) {
    $("cnq-details").addEventListener("toggle", function () {
      if (this.open && !cnqLoaded) loadCnq();
    });
    if ($("cnq-retry")) $("cnq-retry").onclick = loadCnq;
  }

  /* Auto-open the collapsible group that contains a deep-link hash (#sign-h, #fp-desktop, #conn-h, #erase-h…) */
  function openHashGroup() {
    var h = (location.hash || "").slice(1);
    if (!h) return;
    var target = $(h);
    var det = target && target.closest ? target.closest("details.set-group") : null;
    if (det) {
      det.open = true;
      setTimeout(function () { target.scrollIntoView({block: "start"}); }, 30);
    }
  }
  openHashGroup();
  window.addEventListener("hashchange", openHashGroup);

  SB.sign.then(function (s) {
    $("sign-state").textContent = s.available ? "" : "Το SignFlow δεν τρέχει τώρα σε αυτόν τον υπολογιστή.";
  });
  SB.ready.then(fill);
  window.addEventListener("sb:profile", function (e) { fill(e.detail); });
})();
