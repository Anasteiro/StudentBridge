/* "Ρώτα τη διάλεξη" (Wave 2.1/2.3): pure citation parser + workspace Q&A controller.
   Contract: POST /api/lessons/{id}/ask {"question": "..."}
   -> {"answer": str, "mode": "answer"|"passages"|"none",
       "citations": [{"n", "kind": "cue"|"block", "ref", "text", "score", "start"?, "end"?, "material"?}],
       "note": str, "ms": int} */
(function () {
  "use strict";

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c];
    });
  }

  function fmtTime(sec) {
    var s = Math.max(0, Math.floor(Number(sec) || 0));
    var h = Math.floor(s / 3600);
    var m = Math.floor((s % 3600) / 60);
    var r = s % 60;
    if (h > 0) return h + ":" + String(m).padStart(2, "0") + ":" + String(r).padStart(2, "0");
    return m + ":" + String(r).padStart(2, "0");
  }

  /**
   * Turns answer text containing [1], [2] markers into safe HTML with interactive citation buttons.
   */
  function renderAnswerHtml(answer, citations) {
    var byN = {};
    (citations || []).forEach(function (c) { byN[String(c.n)] = c; });
    var raw = String(answer || "");
    var out = "";
    var re = /\[(\d+)\]/g;
    var last = 0, m;
    while ((m = re.exec(raw)) !== null) {
      out += esc(raw.slice(last, m.index));
      var n = m[1];
      var c = byN[n];
      if (c) {
        var label = c.kind === "cue" && c.start != null
          ? n + " · " + fmtTime(c.start)
          : n + " · Σημειώσεις";
        var aria = c.kind === "cue" && c.start != null
          ? "Πηγή " + n + ", μετάβαση στο " + fmtTime(c.start)
          : "Πηγή " + n + ", μετάβαση στις σημειώσεις";
        out += '<button type="button" class="cite-chip" data-cite-n="' + esc(n) + '" aria-label="' + esc(aria) + '">' + esc(label) + "</button>";
      } else {
        out += esc(m[0]);
      }
      last = m.index + m[0].length;
    }
    out += esc(raw.slice(last));
    return out.replace(/\n/g, "<br>");
  }

  function renderCitationsHtml(citations) {
    if (!citations || !citations.length) return "";
    return '<ol class="ask-cites">' + citations.map(function (c) {
      var isCue = c.kind === "cue" && c.start != null;
      var badge = isCue ? fmtTime(c.start) : (c.material || "Σημειώσεις");
      var actLabel = isCue ? "Στο " + fmtTime(c.start) : "Εμφάνιση στις σημειώσεις";
      return '<li><button type="button" class="ask-cite-card" data-cite-n="' + esc(c.n) + '">' +
        '<span class="ask-cite-top"><span class="badge ok">[' + esc(c.n) + "] " + esc(badge) + '</span>' +
        '<span class="ask-cite-go">' + esc(actLabel) + "</span></span>" +
        '<span class="ask-cite-tx">' + esc(c.text || "") + "</span></button></li>";
    }).join("") + "</ol>";
  }

  function renderAskResponse(res) {
    var mode = res && res.mode || "none";
    var cites = (res && res.citations) || [];
    var note = res && res.note ? '<p class="ask-note">' + esc(res.note) + "</p>" : "";
    var ms = res && typeof res.ms === "number" && res.ms > 0 ? '<p class="ask-ms">Τοπική απάντηση σε ' + (res.ms / 1000).toFixed(1) + " δ.</p>" : "";

    if (mode === "answer") {
      return '<div class="ask-answer">' +
        '<div class="ask-answer-tx">' + renderAnswerHtml(res.answer, cites) + "</div>" +
        note +
        (cites.length ? '<div class="ask-cites-head">Πηγές από τη διάλεξη</div>' + renderCitationsHtml(cites) : "") +
        ms + "</div>";
    }
    if (mode === "general") {   // not from the lecture: always labelled (owner)
      return '<div class="ask-answer ask-general">' +
        '<p class="ask-lead"><span class="badge warn">Γενική απάντηση</span></p>' +
        '<div class="ask-answer-tx">' + String(res.answer || "").split(/\n{2,}/).map(function (p) {
          return "<p>" + esc(p) + "</p>"; }).join("") + "</div>" +
        note + ms + "</div>";
    }
    if (mode === "passages") {
      return '<div class="ask-answer ask-passages">' +
        (res && res.note ? '<p class="ask-lead">' + esc(res.note) + "</p>" : '<p class="ask-lead">Δεν βγήκε επιβεβαιωμένη σύνοψη. Δες τα σχετικά αποσπάσματα από τη διάλεξη:</p>') +
        '<div class="ask-cites-head">Τι λέει η διάλεξη</div>' +
        (cites.length ? renderCitationsHtml(cites) : '<p class="muted small">Δεν βρέθηκαν σχετικά αποσπάσματα.</p>') +
        ms + "</div>";
    }
    return '<div class="ask-answer ask-none">' +
      '<p class="ask-lead">' + esc((res && res.answer) || "Δεν το βρίσκω σε αυτή τη διάλεξη.") + "</p>" +
      note +
      (cites.length ? '<div class="ask-cites-head">Δες τα παρακάτω αποσπάσματα</div>' + renderCitationsHtml(cites) : "") +
      ms + "</div>";
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      fmtTime: fmtTime,
      renderAnswerHtml: renderAnswerHtml,
      renderCitationsHtml: renderCitationsHtml,
      renderAskResponse: renderAskResponse,
    };
  }

  if (typeof document === "undefined" || typeof window === "undefined") return;

  window.StudentBridge = window.StudentBridge || {};
  window.StudentBridge.mountAsk = function (opts) {
    var lessonId = opts.lessonId;
    var pane = opts.pane;
    var toggleBtn = opts.toggleBtn;
    var onToggle = opts.onToggle;
    var onJumpCue = opts.onJumpCue;
    var onJumpBlock = opts.onJumpBlock;

    var form = pane.querySelector("#ask-form");
    var input = pane.querySelector("#ask-input");
    var sendBtn = pane.querySelector("#ask-send");
    var cancelBtn = pane.querySelector("#ask-cancel");
    var out = pane.querySelector("#ask-out");
    var working = pane.querySelector("#ask-working");
    var errBox = pane.querySelector("#ask-err");

    var open = false;
    var ctrl = null;
    var lastCitations = [];

    function setOpen(on) {
      open = !!on;
      pane.hidden = !open;
      if (toggleBtn) toggleBtn.setAttribute("aria-pressed", String(open));
      if (onToggle) onToggle(open);
      if (open) setTimeout(function () { input.focus(); }, 0);
    }

    function abortInFlight() {
      if (ctrl) {
        ctrl.abort();
        ctrl = null;
      }
      working.hidden = true;
      sendBtn.disabled = false;
    }

    function setWorking(on) {
      working.hidden = !on;
      sendBtn.disabled = on;
    }

    function jumpToCitation(n) {
      var c = lastCitations.filter(function (x) { return String(x.n) === String(n); })[0];
      if (!c) return;
      if (c.kind === "cue" && c.start != null && onJumpCue) onJumpCue(c.start);
      else if (c.kind === "block" && c.ref && onJumpBlock) onJumpBlock(c.ref);
    }

    out.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-cite-n]");
      if (btn) jumpToCitation(btn.getAttribute("data-cite-n"));
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var q = input.value.trim();
      errBox.textContent = "";
      if (!q) {
        errBox.textContent = "Γράψε πρώτα μια ερώτηση για τη διάλεξη.";
        input.focus();
        return;
      }
      abortInFlight();
      ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
      setWorking(true);

      fetch("/api/lessons/" + encodeURIComponent(lessonId) + "/ask", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({question: q}),
        signal: ctrl ? ctrl.signal : undefined,
      }).then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (b) {
          if (!r.ok) {
            var msg = r.status === 404
              ? "Η λειτουργία «Ρώτα τη διάλεξη» δεν είναι ακόμα διαθέσιμη σε αυτόν τον διακομιστή."
              : (b.detail || ("Σφάλμα " + r.status + ". Δοκίμασε ξανά."));
            throw new Error(msg);
          }
          return b;
        });
      }).then(function (res) {
        ctrl = null;
        setWorking(false);
        lastCitations = res.citations || [];
        out.innerHTML = renderAskResponse(res);
      }).catch(function (err) {
        ctrl = null;
        setWorking(false);
        if (err && err.name === "AbortError") {
          errBox.textContent = "Η αναζήτηση ακυρώθηκε.";
          return;
        }
        errBox.textContent = (err && err.message) || "Δεν ήταν δυνατή η απάντηση. Δοκίμασε ξανά.";
      });
    });

    cancelBtn.addEventListener("click", function () {
      abortInFlight();
      errBox.textContent = "Η αναζήτηση ακυρώθηκε.";
      input.focus();
    });

    input.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        if (ctrl) {
          e.preventDefault();
          abortInFlight();
          errBox.textContent = "Η αναζήτηση ακυρώθηκε.";
        } else {
          input.blur();
        }
      }
    });

    if (toggleBtn) {
      toggleBtn.addEventListener("click", function () { setOpen(!open); });
    }

    document.addEventListener("keydown", function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented) return;
      if (document.querySelector("dialog[open]")) return;
      var t = e.target && e.target.tagName;
      var inField = e.target && (e.target.isContentEditable || t === "TEXTAREA" || t === "SELECT" ||
        (t === "INPUT" && !/^(checkbox|radio|button|submit|range)$/.test(e.target.type)));
      if (e.key === "Escape" && ctrl) {
        e.preventDefault();
        abortInFlight();
        errBox.textContent = "Η αναζήτηση ακυρώθηκε.";
        return;
      }
      if (!inField && e.key.toLowerCase() === "q") {
        e.preventDefault();
        setOpen(true);
      }
    });

    return {setOpen: setOpen, isOpen: function () { return open; }};
  };
})();
