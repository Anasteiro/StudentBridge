// Drop-in for any StudentBridge page: <script type="module" src="/facepilot/src/loader.js"></script>
// Starts FacePilot ONLY if the student turned it on in their profile; never asks for the camera otherwise.
// Listens to `sb:profile` (SPEC §4) so turning it on/off in settings or via one-key stop takes effect immediately.
let fp = null, starting = false;

export async function apply(profile, { importer = (p) => import(p), doc = globalThis.document, win = globalThis.window } = {}) {
  const f = (profile && profile.facepilot) || {};
  if (!f.enabled) {
    if (fp) { fp.stop(true); fp = null; }
    if (win) win.StudentBridgeFacePilot = null;
    return null;
  }
  const settings = { sensitivity: f.sensitivity ?? 0.5, select: f.select === "blink" ? "wink" : (f.select || "wink"),
    dwellMs: f.dwell_ms || 1200, thresholds: f.thresholds || null };
  if (fp) { fp.update(settings); return fp; }
  if (starting) return null;
  starting = true;
  try {
    const { FacePilot } = await importer("./facepilot.js");
    fp = await FacePilot.start({
      settings, doc, win,
      onSettings: (s) => win.dispatchEvent(new win.CustomEvent("sb:profile-patch", { detail: { facepilot: s } })),
      onStop: () => {
        fp = null;
        if (win) {
          win.StudentBridgeFacePilot = null;
          win.dispatchEvent(new win.CustomEvent("sb:profile-patch", { detail: { facepilot: { enabled: false } } }));
        }
      },
    });
    if (win) win.StudentBridgeFacePilot = fp;
    return fp;
  } catch (e) {
    console.warn("FacePilot did not start:", e && e.message);
    return null;
  } finally { starting = false; }
}

if (typeof window !== "undefined" && typeof document !== "undefined" && !globalThis.__FP_NO_AUTOSTART__) {
  window.addEventListener("sb:profile", (e) => apply(e.detail));
  if (window.StudentBridgeProfile) apply(window.StudentBridgeProfile);
}
