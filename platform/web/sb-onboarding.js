/* First-run onboarding ("Τι σε βοηθά;") with live preview across the whole page.
   Pure mapping helper `computeOnboardingPatch` is exported for Node unit tests when `module.exports` exists. */
(function (root) {
  "use strict";

  var NEEDS_META = [
    {
      id: "dyslexia",
      title: "Δυσλεξία",
      desc: "Ευανάγνωστη γραμματοσειρά (Didact Gothic), άνετο διάστιχο, κρεμ χαρτί και πιο σύντομες προτάσεις.",
    },
    {
      id: "adhd",
      title: "ΔΕΠΥ / συγκέντρωση",
      desc: "Τα βασικά σημεία πρώτα, μικρά κομμάτια κειμένου και σύντομη περίληψη ανά ενότητα.",
    },
    {
      id: "deaf",
      title: "Κώφωση / βαρηκοΐα",
      desc: "Ενεργοποιεί το SignFlow: χαρακτήρας Ελληνικής Νοηματικής (ΕΝΓ) στον χώρο μελέτης.",
    },
    {
      id: "lowvision",
      title: "Χαμηλή όραση",
      desc: "Μεγαλύτερα γράμματα (130%), υψηλή αντίθεση σε όλες τις σελίδες και περιγραφές εικόνων.",
    },
    {
      id: "motor",
      title: "Κινητικά / χωρίς χέρια",
      desc: "Πρόταση ενεργοποίησης του FacePilot για χειρισμό με κινήσεις κεφαλιού και προσώπου.",
    },
  ];

  function computeOnboardingPatch(needs, opts) {
    var set = {};
    (needs || []).forEach(function (n) { set[n] = true; });
    var o = opts || {};
    var reading = set.lowvision ? "lowvision"
      : set.dyslexia ? "dyslexia"
      : set.adhd ? "adhd"
      : "clean";
    var theme = set.lowvision ? "contrast"
      : set.dyslexia ? "cream"
      : (o.baseTheme && o.baseTheme !== "contrast" && o.baseTheme !== "cream" ? o.baseTheme : "light");
    var fontScale = set.lowvision ? 1.3
      : set.dyslexia ? 1.1
      : 1.0;
    var signEnabled = !!set.deaf;
    var fpEnabled = !!(set.motor && o.enableFacePilot);

    var summary = [];
    if (theme === "contrast") summary.push("Θέμα υψηλής αντίθεσης (μαύρο φόντο, έντονα περιγράμματα)");
    else if (theme === "cream") summary.push("Θέμα «Κρεμ χαρτί» για πιο ξεκούραστη ανάγνωση");
    else summary.push("Καθαρή ανοιχτή εμφάνιση");

    if (reading === "dyslexia") summary.push("Γραμματοσειρά Didact Gothic, αυξημένο διάστιχο και ClearNotes για δυσλεξία");
    else if (reading === "lowvision") summary.push("Μέγεθος κειμένου 130% και ClearNotes για χαμηλή όραση");
    else if (reading === "adhd") summary.push("ClearNotes «Συγκέντρωση» (βασικά σημεία πρώτα, μικρά κομμάτια)");
    else summary.push("Καθαρή μορφή ανάγνωσης (χωρίς αλλαγή διατύπωσης)");

    if (fontScale === 1.1) summary.push("Μέγεθος κειμένου 110%");
    if (signEnabled) summary.push("Νοηματική (ΕΝΓ) ενεργή στον χώρο μελέτης (αυτόματο πρωτότυπο)");
    if (set.motor) {
      summary.push(fpEnabled
        ? "FacePilot ενεργό (η κάμερα επεξεργάζεται μόνο μέσα στη σελίδα)"
        : "FacePilot διαθέσιμο — μπορείς να το ενεργοποιήσεις εδώ ή στις Ρυθμίσεις");
    }

    return {
      patch: {
        needs: NEEDS_META.map(function (m) { return m.id; }).filter(function (id) { return !!set[id]; }),
        reading_profile: reading,
        theme: theme,
        font_scale: fontScale,
        sign: {enabled: signEnabled},
        facepilot: {enabled: fpEnabled},
        onboarded: true,
      },
      summary: summary,
      offerFacePilot: !!set.motor,
    };
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {NEEDS_META: NEEDS_META, computeOnboardingPatch: computeOnboardingPatch};
  }

  if (typeof document === "undefined" || typeof window === "undefined") return;

  var doc = document;
  var SB = window.StudentBridge = window.StudentBridge || {};
  var esc = SB.esc || function (s) { return String(s == null ? "" : s); };
  var dlg = null;
  var beforeProfile = null;
  var lastOpener = null;
  var saving = false;

  function restoreFocus() {
    if (lastOpener && doc.contains(lastOpener) && typeof lastOpener.focus === "function" && lastOpener !== doc.body) {
      lastOpener.focus();
    } else {
      var fallback = doc.getElementById("demo") || doc.getElementById("main");
      if (fallback && typeof fallback.focus === "function") fallback.focus();
    }
    lastOpener = null;
  }

  function buildDialog() {
    if (dlg) return dlg;
    dlg = doc.createElement("dialog");
    dlg.id = "sb-onboarding";
    dlg.className = "onb";
    dlg.setAttribute("aria-labelledby", "onb-title");
    dlg.setAttribute("aria-describedby", "onb-desc");
    dlg.innerHTML =
      '<div class="onb-in">' +
        '<div class="onb-head">' +
          '<h2 id="onb-title">Τι σε βοηθά;</h2>' +
          '<p id="onb-desc">Διάλεξε ό,τι σου ταιριάζει — η σελίδα αλλάζει ζωντανά καθώς επιλέγεις. Μπορείς να το παραλείψεις ή να αλλάξεις τα πάντα αργότερα στις Ρυθμίσεις.</p>' +
        "</div>" +
        '<div class="onb-body">' +
          '<fieldset><legend class="sr-only">Επιλογές προσβασιμότητας</legend>' +
            '<div class="onb-needs">' +
              NEEDS_META.map(function (m) {
                return '<label class="onb-need"><input type="checkbox" name="onb-need" value="' + esc(m.id) + '">' +
                  '<span><span class="nt">' + esc(m.title) + '</span><span class="nd">' + esc(m.desc) + "</span></span></label>";
              }).join("") +
            "</div>" +
          "</fieldset>" +
          '<div id="onb-fp-offer" class="state-box" hidden>' +
            '<p class="state-t">Χειρισμός χωρίς χέρια (FacePilot)</p>' +
            '<p class="state-d">Επιτρέπει πλοήγηση με κινήσεις κεφαλιού και προσώπου. Η εικόνα της κάμερας δεν φεύγει ποτέ από τον υπολογιστή σου. Παύση οποτεδήποτε με <kbd>Alt</kbd>+<kbd>P</kbd> ή διακοπή με <kbd>Esc</kbd>.</p>' +
            '<label class="check"><input type="checkbox" id="onb-fp-now"><span>Ενεργοποίηση FacePilot στον περιηγητή τώρα (θα ζητήσει άδεια κάμερας)</span></label>' +
            '<p class="hint">Χρειάζεσαι χειρισμό σε <strong>κάθε πρόγραμμα</strong> του υπολογιστή; <a href="' + esc(SB.routes.facepilotDownload) + '">Λήψη FacePilot Desktop</a>.</p>' +
          "</div>" +
          '<div class="onb-preview" aria-live="polite">' +
            "<strong>Τι αλλάζει τώρα στη σελίδα:</strong>" +
            '<ul id="onb-summary"></ul>' +
          "</div>" +
          '<p class="onb-privacy"><strong>Τι αποθηκεύεται:</strong> μόνο οι επιλογές σου για εμφάνιση, ανάγνωση και εργαλεία σε ένα τοπικό αρχείο σε αυτόν τον υπολογιστή. Δεν αποστέλλονται ποτέ στο διαδίκτυο, σε διδάσκοντες ή στο ίδρυμα. <a href="/privacy">Περισσότερα για το απόρρητο</a>.</p>' +
          '<p id="onb-err" class="formmsg" role="alert"></p>' +
        "</div>" +
        '<div class="onb-foot">' +
          '<button type="button" class="quiet" id="onb-skip">Παράλειψη</button>' +
          '<button type="button" class="primary" id="onb-save">Αποθήκευση και συνέχεια</button>' +
        "</div>" +
      "</div>";
    doc.body.appendChild(dlg);

    function currentSelection() {
      var needs = Array.prototype.slice.call(dlg.querySelectorAll("input[name=onb-need]:checked")).map(function (c) { return c.value; });
      var fpNow = dlg.querySelector("#onb-fp-now").checked;
      return computeOnboardingPatch(needs, {
        baseTheme: beforeProfile ? beforeProfile.theme : "light",
        enableFacePilot: fpNow,
      });
    }

    function updatePreview() {
      var res = currentSelection();
      var offer = dlg.querySelector("#onb-fp-offer");
      offer.hidden = !res.offerFacePilot;
      if (!res.offerFacePilot) dlg.querySelector("#onb-fp-now").checked = false;
      dlg.querySelector("#onb-summary").innerHTML = res.summary.map(function (s) { return "<li>" + esc(s) + "</li>"; }).join("");
      if (SB.applyLook) SB.applyLook(res.patch);
    }

    dlg.addEventListener("change", updatePreview);

    function cancelAndSkip() {
      if (saving) return;
      saving = true;
      if (beforeProfile && SB.applyLook) SB.applyLook(beforeProfile);
      SB.saveProfile({onboarded: true}).catch(function () {}).finally(function () {
        saving = false;
        if (dlg.open) dlg.close();
        restoreFocus();
      });
    }

    dlg.addEventListener("cancel", function (e) {
      e.preventDefault();
      cancelAndSkip();
    });

    dlg.querySelector("#onb-skip").onclick = cancelAndSkip;
    dlg.querySelector("#onb-save").onclick = function () {
      if (saving) return;
      saving = true;
      var btn = dlg.querySelector("#onb-save");
      var err = dlg.querySelector("#onb-err");
      err.textContent = "";
      btn.disabled = true;
      btn.textContent = "Αποθήκευση…";
      var res = currentSelection();
      SB.saveProfile(res.patch).then(function () {
        if (dlg.open) dlg.close();
        restoreFocus();
      }).catch(function () {
        err.textContent = "Δεν αποθηκεύτηκαν οι ρυθμίσεις. Δοκίμασε ξανά.";
      }).finally(function () {
        saving = false;
        btn.disabled = false;
        btn.textContent = "Αποθήκευση και συνέχεια";
      });
    };

    dlg._syncFromProfile = function (p) {
      beforeProfile = p ? JSON.parse(JSON.stringify(p)) : {theme: "auto", font_scale: 1, reading_profile: "clean", needs: []};
      var needs = (p && p.needs) || [];
      dlg.querySelectorAll("input[name=onb-need]").forEach(function (c) { c.checked = needs.indexOf(c.value) >= 0; });
      dlg.querySelector("#onb-fp-now").checked = !!(p && p.facepilot && p.facepilot.enabled);
      dlg.querySelector("#onb-err").textContent = "";
      updatePreview();
    };

    return dlg;
  }

  SB.openOnboarding = function () {
    lastOpener = doc.activeElement;
    var d = buildDialog();
    d._syncFromProfile(SB.profile);
    if (!d.open) d.showModal();
  };

  if (SB.ready) {
    SB.ready.then(function (p) {
      if (p && p.onboarded === false && !doc.body.classList.contains("ws")) {
        SB.openOnboarding();
      }
    });
  }
})(typeof window !== "undefined" ? window : globalThis);
