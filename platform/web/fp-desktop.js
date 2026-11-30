/* D5 «Κατέβασε το FacePilot»: renders the FacePilot Desktop download card on Settings › FacePilot
   using GET /api/facepilot/desktop; download actions lead to the shared landing page.
   Gestures table mirrors facepilot/desktop/app.py GESTURES verbatim. */
(function () {
  "use strict";

  var GESTURES = [
    ["Στόμα δεξιά / αριστερά", "δείκτης δεξιά / αριστερά", "→ / ←"],
    ["Φρύδια πάνω", "δείκτης πάνω", "κύλιση πάνω"],
    ["Στόμα ανοιχτό", "δείκτης κάτω", "κύλιση κάτω"],
    ["Κλείσιμο αριστερού ματιού", "κλικ", "Enter"],
    ["Κλείσιμο δεξιού ματιού", "δεξί κλικ", "πίσω"],
    ["Και τα δύο μάτια 0,5 δευτ.", "διπλό κλικ", "Space"],
  ];

  var SMARTSCREEN_NOTE =
    'Η εφαρμογή δεν έχει ψηφιακή υπογραφή: τα Windows θα δείξουν προειδοποίηση SmartScreen → "Περισσότερες πληροφορίες" → "Εκτέλεση οπωσδήποτε".';

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c];
    });
  }

  function renderGesturesTable() {
    return '<table class="plain fp-gestures"><thead><tr>' +
      '<th scope="col">Κίνηση</th><th scope="col">Λειτουργία ποντικιού</th><th scope="col">Λειτουργία πλήκτρων</th>' +
      "</tr></thead><tbody>" +
      GESTURES.map(function (r) {
        return '<tr><th scope="row">' + esc(r[0]) + "</th><td>" + esc(r[1]) + "</td><td>" + esc(r[2]) + "</td></tr>";
      }).join("") + "</tbody></table>";
  }

  function renderDesktopStatus(info, downloadPageUrl) {
    if (!info || !info.available) {
      var how = (info && info.how) || "facepilot\\desktop\\build.bat";
      return '<div class="state-box" role="status">' +
        '<p class="state-t">Δεν υπάρχει ακόμα έτοιμο πακέτο για λήψη</p>' +
        '<p class="state-d">Το πακέτο φτιάχνεται τοπικά σε αυτόν τον υπολογιστή (δεν κατεβαίνει από το διαδίκτυο). ' +
        "Για να το δημιουργήσεις, τρέξε: <code>" + esc(how) + "</code> και έπειτα κάνε νέο έλεγχο.</p>" +
        '<div class="state-acts"><a class="btn small-btn primary" href="' + esc(downloadPageUrl) + '" data-sb-target>Επιλογές λήψης</a>' +
        '<button type="button" class="small-btn" id="fp-dl-retry" data-sb-target>Νέος έλεγχος</button></div>' +
        "</div>";
    }
    var metaBits = [
      info.version ? "έκδοση " + info.version : "",
      info.mb != null ? info.mb + " MB" : "",
      info.platform || "",
      info.built ? "δημιουργία " + info.built : "",
    ].filter(Boolean).join(" · ");
    var smartNote = info.unsigned !== false
      ? '<p class="fp-dl-warn" role="note"><strong>Σημείωση Windows:</strong> ' + esc(SMARTSCREEN_NOTE) + "</p>"
      : "";
    return '<div class="fp-dl-ready">' +
      '<div class="fp-dl-top">' +
        '<a class="btn primary" href="' + esc(downloadPageUrl) + '" data-sb-target>' +
          "Επιλογές λήψης FacePilot</a>" +
        '<span class="muted small">' + esc(metaBits) + "</span>" +
      "</div>" +
      (info.sha256 ? '<p class="fp-dl-sha"><span class="muted xs">SHA-256:</span> <code>' + esc(info.sha256) + "</code></p>" : "") +
      smartNote +
      "</div>";
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      GESTURES: GESTURES,
      SMARTSCREEN_NOTE: SMARTSCREEN_NOTE,
      renderGesturesTable: renderGesturesTable,
      renderDesktopStatus: renderDesktopStatus,
    };
  }

  if (typeof document === "undefined" || typeof window === "undefined") return;

  var box = document.getElementById("fp-desktop-dl");
  var gBox = document.getElementById("fp-desktop-gestures");
  var SB = window.StudentBridge;
  var downloadPageUrl = SB && SB.routes && SB.routes.facepilotDownload;
  if (gBox) gBox.innerHTML = renderGesturesTable();
  if (!box) return;
  if (!downloadPageUrl) throw new Error("FacePilot download route is not configured");

  function load() {
    box.innerHTML = '<div class="state-box is-loading" role="status"><p class="state-t">Έλεγχος τοπικού πακέτου FacePilot…</p></div>';
    fetch("/api/facepilot/desktop").then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (info) {
      box.innerHTML = renderDesktopStatus(info, downloadPageUrl);
      var rb = document.getElementById("fp-dl-retry");
      if (rb) rb.onclick = load;
    }).catch(function () {
      box.innerHTML = renderDesktopStatus({available: false, how: "facepilot\\desktop\\build.bat"}, downloadPageUrl);
      var rb = document.getElementById("fp-dl-retry");
      if (rb) rb.onclick = load;
    });
  }

  load();
})();
