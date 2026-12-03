/* Line figures (web/vendor/hairline). Any element with data-figure="<name>" gets that figure, drawn
   in the page's own tokens (sb.css sets --hairline-*), with its Greek description from data-label.
   A figure answers the pointer only; nothing plays on its own, so there is no loop to pause. Figures in a hidden
   state box are drawn when the box first shows. */
import * as hairline from "/static/vendor/hairline/hairline.js";

const mounted = new WeakSet();

function mount(el) {
  if (mounted.has(el) || el.closest("[hidden]")) return;
  const make = hairline[el.getAttribute("data-figure")];
  if (typeof make !== "function") return;
  mounted.add(el);
  make(el, { label: el.getAttribute("data-label") || undefined, intensity: 0.6 });
}

function scan() { document.querySelectorAll("[data-figure]").forEach(mount); }

scan();
// state boxes (offline, empty) are revealed by the page scripts; draw their figure the moment they appear
new MutationObserver(scan).observe(document.body, { subtree: true, attributes: true, attributeFilter: ["hidden"] });
