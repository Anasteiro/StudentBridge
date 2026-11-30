/* Settings › SignFlow › Χαρακτήρας: choose, preview, upload, replace and remove the signing character (VRM).
   Talks to the local SignFlow service (127.0.0.1:8000, SPEC §3: GET|POST /api/avatars, DELETE /api/avatars/{id})
   and previews through its /embed player (postMessage sb.settings{avatar} → sb.avatar{ok}). The choice is saved in
   the shared profile (sign.avatar). Files never leave this computer. */
(function () {
  "use strict";

  var MAX_MB = 64;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c];
    });
  }

  /* Check what can be checked before uploading (the service checks the inside of the file). */
  function checkLocalFile(f) {
    if (!f) return "Διάλεξε ένα αρχείο.";
    var name = String(f.name || "").toLowerCase();
    if (/\.(glb|gltf)$/.test(name)) return "Τα .glb/.gltf χωρίς VRM δεν μπορούν να κάνουν νοηματική. Χρειάζεται αρχείο .vrm.";
    if (!/\.vrm$/.test(name)) return "Υποστηρίζονται μόνο αρχεία .vrm (VRM 0.x ή 1.0).";
    if (f.size > MAX_MB * 1024 * 1024) return "Το αρχείο είναι πάνω από " + MAX_MB + " MB.";
    if (!f.size) return "Το αρχείο είναι άδειο.";
    return "";
  }

  /* value saved in the profile for a list entry */
  function valueOf(a) { return a ? a.url : ""; }

  function selectedValue(list, saved) {
    if (saved === "none") return "none";
    if (saved && list.some(function (a) { return a.url === saved; })) return saved;
    var def = list.filter(function (a) { return !a.custom; })[0];   // "" or a removed character: the default,
    return def ? def.url : "none";                                    // and with no default installed: no character
  }

  function renderList(list, saved) {
    var cur = selectedValue(list, saved);
    var rows = list.map(function (a, i) {
      var id = "av-" + i;
      var meta = [a.custom ? "δικός σου" : "προεπιλογή", a.vrm ? "VRM " + a.vrm : "", a.author ? "δημιουργός: " + a.author : "",
        a.licence ? "άδεια: " + a.licence : "", a.mb ? a.mb + " MB" : ""].filter(Boolean).join(" · ");
      var warn = (a.warnings || []).map(function (w) { return '<p class="avatar-warn">' + esc(w) + "</p>"; }).join("");
      return '<li class="avatar-row' + (cur === a.url ? " is-current" : "") + '">' +
        '<label class="check" for="' + id + '"><input type="radio" name="sign_avatar" id="' + id + '" value="' + esc(valueOf(a)) + '"' +
        (cur === a.url ? " checked" : "") + '><span><strong>' + esc(a.name) + "</strong><small>" + esc(meta) + "</small></span></label>" +
        warn +
        '<span class="avatar-acts">' +
          '<button type="button" class="small-btn" data-av-act="preview" data-url="' + esc(a.url) + '" aria-label="Προεπισκόπηση: ' + esc(a.name) + '">Προεπισκόπηση</button>' +
          (a.custom ? '<button type="button" class="small-btn" data-av-act="replace" data-id="' + esc(a.id) + '" aria-label="Αντικατάσταση: ' + esc(a.name) + '">Αντικατάσταση…</button>' +
            '<button type="button" class="small-btn danger" data-av-act="remove" data-id="' + esc(a.id) + '" aria-label="Διαγραφή: ' + esc(a.name) + '">Διαγραφή</button>' : "") +
        "</span></li>";
    });
    rows.push('<li class="avatar-row' + (cur === "none" ? " is-current" : "") + '"><label class="check" for="av-none">' +
      '<input type="radio" name="sign_avatar" id="av-none" value="none"' + (cur === "none" ? " checked" : "") + ">" +
      "<span><strong>Χωρίς χαρακτήρα</strong><small>Κάρτες με τις λέξεις αντί για 3D χαρακτήρα (λιγότερος επεξεργαστής).</small></span></label></li>");
    return rows.join("");
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {checkLocalFile: checkLocalFile, selectedValue: selectedValue, renderList: renderList};
  }
  if (typeof document === "undefined" || typeof window === "undefined") return;

  var $ = function (id) { return document.getElementById(id); };
  var box = $("avatar-box");
  if (!box) return;
  var SB = window.StudentBridge;
  var base = "", list = [], replaceId = "", frame = null, frameReady = false, frameQueue = [], previewUrl = "";

  function msg(text, bad) { var m = $("avatar-msg"); m.textContent = text; m.className = "avatar-msg" + (bad ? " bad" : ""); }
  function pmsg(text, bad) { var m = $("avatar-pmsg"); m.textContent = text; m.className = "avatar-msg" + (bad ? " bad" : ""); }

  function load() {
    return SB.sign.then(function (s) {
      if (!s.available) {
        $("avatar-list").innerHTML = "";
        $("avatar-off").hidden = false; $("avatar-tools").hidden = true;
        return;
      }
      base = s.url; $("avatar-off").hidden = true; $("avatar-tools").hidden = false;
      return fetch(base + "/api/avatars").then(function (r) { if (!r.ok) throw new Error(); return r.json(); }).then(function (l) {
        list = l || [];
        var saved = SB.profile && SB.profile.sign ? SB.profile.sign.avatar : "";
        $("avatar-list").innerHTML = renderList(list, saved);
        if (!list.length) msg("Δεν βρέθηκε προεπιλεγμένος χαρακτήρας (έρχεται με το πακέτο δεδομένων). Μπορείς να προσθέσεις δικό σου.");
      });
    }).catch(function () { msg("Δεν φορτώθηκε η λίστα χαρακτήρων από το SignFlow.", true); });
  }

  /* ---- preview through the SignFlow player ---- */
  function post(m) { if (frameReady) frame.contentWindow.postMessage(m, new URL(base).origin); else frameQueue.push(m); }
  window.addEventListener("message", function (e) {
    if (!frame || e.source !== frame.contentWindow) return;
    var d = e.data || {};
    if (d.type === "sb.ready") { frameReady = true; frameQueue.splice(0).forEach(post); }
    else if (d.type === "sb.avatar" && d.avatar === previewUrl) {
      if (d.ok) { pmsg("Προεπισκόπηση: ο χαρακτήρας φόρτωσε και δείχνει «γεια σου»."); post({type: "sb.sign", id: "preview", text: "γεια σου"}); }
      else pmsg("Ο χαρακτήρας δεν φόρτωσε στο SignFlow (" + (d.message || "άγνωστο σφάλμα") + "). Μένει ο προηγούμενος.", true);
    }
  });
  function preview(url) {
    previewUrl = url;
    if (!frame) {
      frame = document.createElement("iframe");
      frame.title = "Προεπισκόπηση χαρακτήρα νοηματικής";
      frame.src = base + "/embed?honesty=host";
      $("avatar-stage").insertBefore(frame, $("avatar-pmsg"));
      $("avatar-stage").hidden = false;
    }
    var a = list.filter(function (x) { return x.url === url; })[0];
    pmsg("Φόρτωση του «" + (a ? a.name : "χαρακτήρα") + "» στην προεπισκόπηση…");
    post({type: "sb.settings", avatar: url});
  }

  /* ---- choose ---- */
  $("avatar-list").addEventListener("change", function (e) {
    if (e.target.name !== "sign_avatar") return;
    var v = e.target.value;
    SB.saveProfile({sign: {avatar: v}}).then(function () {
      msg(v === "none" ? "Η νοηματική θα δείχνει κάρτες χωρίς χαρακτήρα." : "Επιλέχθηκε. Θα χρησιμοποιηθεί στον χώρο μελέτης.");
      Array.prototype.forEach.call(document.querySelectorAll(".avatar-row"), function (li) {
        li.classList.toggle("is-current", !!li.querySelector("input:checked"));
      });
    }).catch(function () { msg("Δεν αποθηκεύτηκε η επιλογή.", true); });
  });

  /* ---- preview / replace / remove ---- */
  $("avatar-list").addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button[data-av-act]");
    if (!b) return;
    var act = b.getAttribute("data-av-act");
    if (act === "preview") preview(b.getAttribute("data-url"));
    else if (act === "replace") { replaceId = b.getAttribute("data-id"); $("avatar-file").click(); }
    else if (act === "remove") {
      var a = list.filter(function (x) { return x.id === b.getAttribute("data-id"); })[0];
      if (!a || !window.confirm("Διαγραφή του χαρακτήρα «" + a.name + "» από αυτόν τον υπολογιστή;")) return;
      fetch(base + "/api/avatars/" + encodeURIComponent(a.id), {method: "DELETE"}).then(function (r) {
        if (!r.ok) return r.json().then(function (j) { throw new Error(j.detail); });
        var wasCurrent = SB.profile && SB.profile.sign && SB.profile.sign.avatar === a.url;
        return (wasCurrent ? SB.saveProfile({sign: {avatar: ""}}) : Promise.resolve()).then(load).then(function () {
          msg("Διαγράφηκε." + (wasCurrent ? " Επιστροφή στον προεπιλεγμένο χαρακτήρα." : ""));
          var first = document.querySelector("#avatar-list input"); if (first) first.focus();
        });
      }).catch(function (err) { msg("Δεν διαγράφηκε: " + (err.message || ""), true); });
    }
  });

  /* ---- upload (new or replacement) ---- */
  $("avatar-add").addEventListener("click", function () { replaceId = ""; $("avatar-file").click(); });
  $("avatar-file").addEventListener("change", function () {
    var f = this.files[0], input = this;
    var problem = checkLocalFile(f);
    if (problem) { msg(problem, true); input.value = ""; return; }
    var fd = new FormData();
    fd.append("file", f, f.name);
    if (replaceId) fd.append("replace", replaceId);
    msg((replaceId ? "Αντικατάσταση" : "Έλεγχος και αποθήκευση") + " του «" + f.name + "»…");
    var replacing = replaceId; replaceId = "";
    fetch(base + "/api/avatars", {method: "POST", body: fd}).then(function (r) {
      return r.json().then(function (j) { if (!r.ok) throw new Error(j.detail || "HTTP " + r.status); return j; });
    }).then(function (a) {
      var old = replacing && list.filter(function (x) { return x.id === replacing; })[0];
      var keep = old && SB.profile && SB.profile.sign && SB.profile.sign.avatar === old.url;
      return (keep ? SB.saveProfile({sign: {avatar: a.url}}) : Promise.resolve()).then(load).then(function () {
        msg("Προστέθηκε ο «" + a.name + "»" + ((a.warnings || []).length ? " (δες την προειδοποίηση)" : "") +
          ". Δες την προεπισκόπηση και διάλεξέ τον αν σου αρέσει.");
        preview(a.url);
      });
    }).catch(function (err) { msg("Δεν προστέθηκε: " + (err.message || "άγνωστο σφάλμα"), true); })
      .then(function () { input.value = ""; });
  });

  $("avatar-retry").addEventListener("click", function () { SB.sign = SB.checkSign(); load(); });
  SB.ready.then(load);
})();
