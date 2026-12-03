/* Home: the reading specimen. One real lecture paragraph, set the way each reading profile sets it.
   The picker is a radio group with a sliding thumb: roving tabindex, arrow keys and Home/End move and select, the
   thumb glides with transform only and holds still when motion is off. It previews; it never changes the student's profile. */
(function () {
  "use strict";

  var CAPS = {
    clean: "Noto Sans, διάστιχο 1,55. Οι σημειώσεις μένουν όπως τις έγραψε ο διδάσκων.",
    dyslexia: "Didact Gothic, διάστιχο 1,75, αραιότερα γράμματα, κρεμ χαρτί. Το ClearNotes κάνει πιο σύντομες τις προτάσεις.",
    adhd: "Ίδια γραμματοσειρά. Το ClearNotes βάζει τα βασικά σημεία πρώτα, σε μικρά κομμάτια.",
    easy: "Didact Gothic, διάστιχο 1,8. Το ClearNotes ξαναγράφει το κείμενο σε απλά ελληνικά.",
    lowvision: "Fira Sans, κείμενο 130%, υψηλή αντίθεση. Οι εικόνες παίρνουν περιγραφή."
  };

  function segmented(group, onChange) {
    var buttons = Array.prototype.slice.call(group.querySelectorAll("[role=radio]"));
    var count = buttons.length;
    group.style.setProperty("--n", String(count));

    function index() {
      for (var i = 0; i < count; i++) if (buttons[i].getAttribute("aria-checked") === "true") return i;
      return 0;
    }
    function select(i, focus) {
      buttons.forEach(function (b, k) {
        b.setAttribute("aria-checked", k === i ? "true" : "false");
        b.tabIndex = k === i ? 0 : -1;
      });
      group.style.setProperty("--i", String(i));
      if (focus) buttons[i].focus();
      onChange(buttons[i].getAttribute("data-value"));
    }
    buttons.forEach(function (b, i) {
      b.addEventListener("click", function () { if (i !== index()) select(i, false); });
      b.addEventListener("keydown", function (e) {
        var next = null;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") next = (i + 1) % count;
        else if (e.key === "ArrowLeft" || e.key === "ArrowUp") next = (i - 1 + count) % count;
        else if (e.key === "Home") next = 0;
        else if (e.key === "End") next = count - 1;
        if (next === null) return;
        e.preventDefault();
        e.stopPropagation();          // the shell's J/K/Space commands stay out of the radio group
        select(next, true);
      });
    });
    return {
      set: function (value) {
        for (var i = 0; i < count; i++) if (buttons[i].getAttribute("data-value") === value) { select(i, false); return; }
      }
    };
  }

  var group = document.getElementById("spec-pick");
  var page = document.getElementById("spec-page");
  var cap = document.getElementById("spec-cap");
  if (!group || !page) return;

  var control = segmented(group, function (value) {
    page.setAttribute("data-reading", value);
    if (cap) cap.textContent = CAPS[value] || CAPS.clean;
  });

  // open on the student's own format, so the first thing they see is how their notes already look
  var SB = window.StudentBridge;
  if (SB && SB.ready) SB.ready.then(function (p) { if (p && p.reading_profile) control.set(p.reading_profile); });
})();
