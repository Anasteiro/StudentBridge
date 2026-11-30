// What a FacePilot action does on a page that doesn't handle it itself.
// Pages can handle `sb:command` themselves and call preventDefault(); otherwise these defaults apply:
//   next / prev   move a visible focus ring through [data-sb-target] (or all focusable elements) in reading order
//   select        clicks the focused element
//   back          presses Escape (closes dialogs) and moves focus to the page's main heading
//   scroll-*      scrolls the page
//   play-pause    toggles the first <video>/<audio> on the page
const FOCUSABLE = "a[href],button:not([disabled]),input:not([disabled]),select,textarea,[tabindex]:not([tabindex='-1'])";

export function targetsIn(doc) {
  const marked = [...doc.querySelectorAll("[data-sb-target]")];
  const list = marked.length ? marked : [...doc.querySelectorAll(FOCUSABLE)];
  return list.filter((el) => !el.closest("[hidden],[aria-hidden='true'],[inert]") && !el.closest("#fp-hud"));
}

export function nextTarget(list, current, dir) {
  if (!list.length) return null;
  const i = list.indexOf(current);
  if (i < 0) return dir > 0 ? list[0] : list[list.length - 1];
  return list[(i + dir + list.length) % list.length];
}

export function runDefault(action, doc = document, win = window) {
  const active = doc.activeElement;
  switch (action) {
    case "next": case "prev": {
      const el = nextTarget(targetsIn(doc), active, action === "next" ? 1 : -1);
      if (el) {
        if (!el.matches(FOCUSABLE) && !el.hasAttribute("tabindex")) el.setAttribute("tabindex", "-1");
        el.focus();
        el.scrollIntoView && el.scrollIntoView({ block: "nearest", behavior: reduced(win) ? "auto" : "smooth" });
      }
      return el;
    }
    case "select":
      if (active && active !== doc.body) active.click();
      return active;
    case "back": {
      const ev = new win.KeyboardEvent("keydown", { key: "Escape", bubbles: true });
      ev._fpSynthetic = true;
      (active || doc).dispatchEvent(ev);
      const h = doc.querySelector("main h1, h1");
      if (h) { h.setAttribute("tabindex", "-1"); h.focus(); }
      return null;
    }
    case "scroll-down": case "scroll-up":
      win.scrollBy({ top: (action === "scroll-down" ? 1 : -1) * Math.round(win.innerHeight * 0.4), behavior: reduced(win) ? "auto" : "smooth" });
      return null;
    case "play-pause": {
      const m = doc.querySelector("video, audio");
      if (m) { if (m.paused) m.play(); else m.pause(); }
      return m;
    }
    default: return null;
  }
}

function reduced(win) {
  try { return win.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch { return false; }
}

// Fire the action as an sb:command event (SPEC §7); run the default only if no page handler took it.
export function dispatch(action, doc = document, win = window) {
  const ev = new win.CustomEvent("sb:command", { detail: { action, source: "facepilot" }, cancelable: true });
  win.dispatchEvent(ev);
  if (!ev.defaultPrevented) return runDefault(action, doc, win);
  return null;
}
