// Small always-visible camera indicator & hands-free HUD: camera state ("Κάμερα ενεργή"), last action,
// progress ring for holds/dwell, pause button, and prominent one-click Stop button.
// Announces actions to screen readers (aria-live). Respects reduced motion and StudentBridge theme tokens.
export const LABELS = {
  next: "Επόμενο", prev: "Προηγούμενο", "scroll-down": "Κύλιση κάτω", "scroll-up": "Κύλιση πάνω",
  "play-pause": "Αναπαραγωγή / παύση", select: "Επιλογή", back: "Πίσω",
  "toggle-sign": "Νοηματική", "toggle-adapted": "Μορφή ανάγνωσης",
};

export const STATES = {
  starting: "Άνοιγμα κάμερας…",
  on: "Κάμερα ενεργή · FacePilot",
  paused: "Κάμερα ενεργή · Παύση (Alt+P)",
  hidden: "Κάμερα κλειστή (κρυφή καρτέλα)",
  stopped: "Κάμερα κλειστή",
  calibrating: "Κάμερα ενεργή · Βαθμονόμηση…",
  error: "Η κάμερα δεν ξεκίνησε",
};

const CSS = `
#fp-hud{position:fixed;right:16px;bottom:16px;z-index:2147483000;display:flex;align-items:center;gap:10px;flex-wrap:wrap;
  max-width:calc(100vw - 32px);padding:8px 14px;border-radius:14px;font:500 14px/1.3 var(--font,system-ui,sans-serif);
  background:var(--surface,#fff);color:var(--ink,#1c1d22);border:1px solid var(--rule-strong,#bcc5d4);
  border-left:4px solid var(--laurel,#1f5fbf);box-shadow:0 6px 22px rgba(24,39,75,.14)}
@media (max-width:640px){#fp-hud{left:12px;right:12px;bottom:12px;max-width:none}}
[data-theme=contrast] #fp-hud{border:2px solid #fff;border-left:4px solid var(--ochre,#ffd400);box-shadow:none}
#fp-hud .dot{width:10px;height:10px;border-radius:50%;background:var(--rule-strong,#9aa3b2);flex:none}
#fp-hud[data-state=on] .dot{background:var(--bad,#b42318)}
#fp-hud[data-state=paused] .dot,#fp-hud[data-state=calibrating] .dot,#fp-hud[data-state=starting] .dot{background:var(--warn,#9a5b00)}
[data-theme=dark] #fp-hud[data-state=paused] .dot,[data-theme=contrast] #fp-hud[data-state=paused] .dot,
[data-theme=dark] #fp-hud[data-state=calibrating] .dot,[data-theme=contrast] #fp-hud[data-state=calibrating] .dot{background:var(--ochre,#ffd400)}
#fp-hud .state{font-weight:700}
#fp-hud svg{flex:none}#fp-hud circle.p{transition:stroke-dashoffset .1s linear}
@media (prefers-reduced-motion:reduce){#fp-hud circle.p{transition:none}}
#fp-hud button{font:inherit;font-weight:700;min-height:2.2rem;border:1px solid var(--rule-strong,#bcc5d4);
  background:var(--surface,#fff);color:var(--ink,#1c1d22);border-radius:10px;padding:4px 12px;cursor:pointer}
#fp-hud button:hover{border-color:var(--laurel,#1f5fbf);color:var(--laurel,#1f5fbf)}
#fp-hud button.fp-stop{background:var(--bad,#b42318);border-color:var(--bad,#b42318);color:#fff;padding:4px 14px}
#fp-hud button.fp-stop:hover{opacity:.92;color:#fff}
[data-theme=dark] #fp-hud button.fp-stop,[data-theme=contrast] #fp-hud button.fp-stop{background:var(--bad,#ff9a8f);border-color:var(--bad,#ff9a8f);color:#000}
#fp-hud button:focus-visible,#fp-cal .fp-cal-cancel:focus-visible{outline:3px solid var(--ochre,#ffbf00);outline-offset:2px}
#fp-hud .last{min-width:6.5em;color:var(--slate,#525866)}
.fp-focus{outline:4px solid var(--ochre,#ffbf00)!important;outline-offset:3px!important}
#fp-cal{position:fixed;inset:0;z-index:2147483001;display:grid;place-items:center;padding:16px;background:rgba(17,19,24,.6)}
#fp-cal .fp-cal-box{background:var(--surface,#fff);color:var(--ink,#1c1d22);border:1px solid var(--rule-strong,#bcc5d4);
  border-top:4px solid var(--laurel,#1f5fbf);padding:24px 28px;border-radius:14px;max-width:30rem;width:100%;display:grid;gap:12px;text-align:center;
  font:400 16px/1.5 var(--font,system-ui,sans-serif);box-shadow:0 16px 48px rgba(0,0,0,.22)}
[data-theme=contrast] #fp-cal .fp-cal-box{border:2px solid #fff}
#fp-cal .fp-cal-step{font-size:13px;font-weight:700;color:var(--laurel,#1f5fbf);margin:0}
#fp-cal .fp-cal-text{font-size:18px;font-weight:700;margin:0}
#fp-cal .fp-cal-count{font-size:14px;color:var(--slate,#525866);margin:0;font-variant-numeric:tabular-nums}
#fp-cal .fp-cal-cancel{justify-self:center;min-height:2.2rem;padding:4px 14px;border-radius:10px;font:700 14px/1.2 var(--font,system-ui,sans-serif);
  border:1px solid var(--rule-strong,#bcc5d4);background:var(--surface,#fff);color:var(--ink,#1c1d22);cursor:pointer}
`;

export class Hud {
  constructor(doc = document, { onPause, onStop } = {}) {
    this.doc = doc;
    if (!doc.getElementById("fp-hud-css")) {
      const s = doc.createElement("style"); s.id = "fp-hud-css"; s.textContent = CSS; doc.head.appendChild(s);
    }
    const el = doc.createElement("div");
    el.id = "fp-hud"; el.setAttribute("role", "status"); el.setAttribute("lang", "el");
    el.innerHTML = `<span class="dot" aria-hidden="true"></span><span class="state"></span>
      <svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><circle cx="11" cy="11" r="9" fill="none"
      stroke="var(--rule-strong,#d8dde6)" stroke-width="3"/><circle class="p" cx="11" cy="11" r="9" fill="none"
      stroke="var(--laurel,#1f5fbf)" stroke-width="3" stroke-dasharray="56.5" stroke-dashoffset="56.5"
      transform="rotate(-90 11 11)"/></svg><span class="last" aria-live="polite"></span>
      <button type="button" class="pause" aria-label="Παύση FacePilot (Alt+P)">Παύση</button>
      <button type="button" class="fp-stop" aria-label="Διακοπή FacePilot και κλείσιμο κάμερας (Esc)">Διακοπή</button>`;
    doc.body.appendChild(el);
    this.el = el;
    el.querySelector(".pause").addEventListener("click", () => onPause && onPause());
    el.querySelector(".fp-stop").addEventListener("click", () => onStop && onStop());
    this.state("starting");
  }
  state(s) {
    this.el.dataset.state = s;
    this.el.querySelector(".state").textContent = STATES[s] || s;
    const pb = this.el.querySelector(".pause");
    if (pb) {
      pb.textContent = s === "paused" ? "Συνέχεια" : "Παύση";
      pb.setAttribute("aria-label", s === "paused" ? "Συνέχεια FacePilot (Alt+P)" : "Παύση FacePilot (Alt+P)");
    }
  }
  progress(p) {
    const c = this.el.querySelector("circle.p");
    if (c) c.setAttribute("stroke-dashoffset", (56.5 * (1 - Math.max(0, Math.min(1, p)))).toFixed(1));
  }
  action(a) {
    const l = this.el.querySelector(".last");
    if (l) l.textContent = LABELS[a] || a;
  }
  overlay(text, opts = {}) {
    let o = this.doc.getElementById("fp-cal");
    if (!text) { o && o.remove(); return; }
    if (!o) {
      o = this.doc.createElement("div");
      o.id = "fp-cal";
      o.innerHTML = `<div class="fp-cal-box" role="alertdialog" aria-modal="true" aria-live="assertive">
        <p class="fp-cal-step"></p><p class="fp-cal-text"></p><p class="fp-cal-count"></p>
        <button type="button" class="fp-cal-cancel">Ακύρωση (Esc)</button></div>`;
      this.doc.body.appendChild(o);
    }
    const stepEl = o.querySelector(".fp-cal-step");
    const textEl = o.querySelector(".fp-cal-text");
    const countEl = o.querySelector(".fp-cal-count");
    const cancelBtn = o.querySelector(".fp-cal-cancel");
    if (stepEl) stepEl.textContent = opts.step && opts.total ? `Βαθμονόμηση · Βήμα ${opts.step} από ${opts.total}` : "Βαθμονόμηση FacePilot";
    if (textEl) textEl.textContent = text;
    if (countEl) countEl.textContent = opts.note || "";
    if (cancelBtn) {
      cancelBtn.hidden = !opts.onCancel;
      cancelBtn.onclick = opts.onCancel || null;
    }
  }
  remove() { this.el.remove(); this.overlay(null); }
}
