// FacePilot public API (SPEC §7).
//   const fp = await FacePilot.start({ settings, onSettings, onStop });  // asks for the camera
//   fp.update(settings); fp.pause(); fp.resume(); fp.calibrate(); fp.stop();
// Actions go out as `sb:command` events; pages decide what they mean (targets.js has sensible defaults).
// One-key stop: Esc (outside modal dialogs and text inputs) or Alt+X, plus the visible Stop button on the HUD.
import { GestureEngine } from "./engine.js";
import { Camera } from "./camera.js";
import { Hud } from "./hud.js";
import { dispatch } from "./targets.js";
import { calibrate } from "./calibrate.js";

function isTypingTarget(el) {
  if (!el) return false;
  const t = el.tagName;
  return Boolean(el.isContentEditable || t === "TEXTAREA" || t === "SELECT" ||
    (t === "INPUT" && !/^(checkbox|radio|button|submit|range)$/.test(el.type)));
}

function hasOpenModal(doc) {
  return Boolean(doc && doc.querySelector && doc.querySelector("dialog[open]"));
}

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

export const FacePilot = {
  async start({ settings = {}, video, onState, onSettings, onStop, makeDetector, media, doc = document, win = window } = {}) {
    const engine = new GestureEngine(settings);
    let calib = null;
    let calibCancelled = false;
    let stopped = false;
    const fp = {};

    function doStop(silent = false) {
      if (stopped) return;
      stopped = true;
      calibCancelled = true;
      calib = null;
      cam.stop("stopped");
      hud.remove();
      win.removeEventListener && win.removeEventListener("keydown", keys);
      if (!silent && onStop) onStop();
    }

    const hud = new Hud(doc, {
      onPause: () => (cam.paused ? fp.resume() : fp.pause()),
      onStop: () => doStop(false),
    });

    const cam = new Camera({
      makeDetector, media, doc,
      onState: (s) => { hud.state(s); onState && onState(s); },
      onFrame: (frame) => {
        if (calib) { calib.push(frame.blendshapes); return; }
        const out = engine.step(frame);
        hud.progress(Math.max(out.progress.hold, out.progress.eyes, out.progress.dwell));
        for (const a of out.actions) { hud.action(a); dispatch(a, doc, win); }
      },
    });

    const keys = (e) => {
      if (!e || e._fpSynthetic) return;
      if (e.altKey && (e.key === "p" || e.key === "P" || e.code === "KeyP")) {
        e.preventDefault && e.preventDefault();
        cam.paused ? fp.resume() : fp.pause();
        return;
      }
      if (e.altKey && (e.key === "x" || e.key === "X" || e.code === "KeyX")) {
        e.preventDefault && e.preventDefault();
        doStop(false);
        return;
      }
      if (e.key === "Escape" && !e.ctrlKey && !e.metaKey && !e.altKey) {
        if (calib) {
          e.preventDefault && e.preventDefault();
          calibCancelled = true;
          return;
        }
        if (cam.running && !hasOpenModal(doc) && !isTypingTarget(e.target || (doc && doc.activeElement))) {
          e.preventDefault && e.preventDefault();
          doStop(false);
        }
      }
    };
    win.addEventListener && win.addEventListener("keydown", keys);

    Object.assign(fp, {
      engine, camera: cam, hud,
      update(s) { engine.update(s); },
      pause() { cam.pause(); engine.reset(); },
      resume() { cam.resume(); },
      stop(silent = false) { doStop(silent); },
      async calibrate(opts = {}) {
        const cfg = typeof opts === "number" ? { sampleMs: opts * 1000 } : (opts || {});
        const prepMs = cfg.prepMs ?? 2500;
        const sampleMs = cfg.sampleMs ?? 5000;
        const doneMs = cfg.doneMs ?? 2500;
        const minSamples = cfg.minSamples ?? 45;
        calibCancelled = false;
        const cancel = () => { calibCancelled = true; };

        hud.state("calibrating");
        hud.overlay("Κάθισε άνετα, 50–70 εκ. από την κάμερα, με καλό φως στο πρόσωπο.", {
          step: 1, total: 3, note: "Ξεκινά η μέτρηση στάσης ηρεμίας…", onCancel: cancel,
        });
        if (prepMs > 0) await wait(prepMs);
        if (calibCancelled || stopped) {
          hud.overlay(null);
          if (!stopped) hud.state(cam.paused ? "paused" : "on");
          return null;
        }

        calib = [];
        const secs = Math.max(1, Math.round(sampleMs / 1000));
        const slices = Math.min(secs, 5);
        const sliceMs = sampleMs / slices;
        for (let i = 0; i < slices; i++) {
          if (calibCancelled || stopped) break;
          const rem = Math.max(1, Math.ceil(((slices - i) * sliceMs) / 1000));
          hud.overlay("Κοίτα χαλαρά την οθόνη, χωρίς να μιλάς ή να κουνιέσαι.", {
            step: 2, total: 3, note: `Απομένουν ${rem} δευτ.`, onCancel: cancel,
          });
          await wait(sliceMs);
        }

        const collected = calib || [];
        calib = null;
        if (calibCancelled || stopped) {
          hud.overlay(null);
          if (!stopped) hud.state(cam.paused ? "paused" : "on");
          return null;
        }

        const res = calibrate(collected, { minSamples });
        if (res) {
          engine.update({ thresholds: res.thresholds });
          onSettings && onSettings({ thresholds: res.thresholds });
          hud.overlay("Έτοιμο! Τα όρια προσαρμόστηκαν στο πρόσωπό σου.", {
            step: 3, total: 3,
            note: "Στόμα δεξιά/αριστερά: επόμενο/προηγούμενο · κλείσιμο ματιών 0,5 δ.: αναπαραγωγή/παύση.",
          });
        } else {
          hud.overlay("Δεν φάνηκε καθαρά το πρόσωπο. Έλεγξε τον φωτισμό και δοκίμασε ξανά.", {
            step: 3, total: 3, note: "Η κάμερα δεν αποθηκεύει εικόνα.",
          });
        }
        if (doneMs > 0) await wait(doneMs);
        hud.overlay(null);
        if (!stopped) hud.state(cam.paused ? "paused" : "on");
        return res;
      },
    });
    try { await cam.start(video); }
    catch (e) { hud.state("error"); throw e; }
    return fp;
  },
};
export default FacePilot;
