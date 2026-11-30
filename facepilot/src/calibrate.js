// 5-second calibration: the student looks at the screen relaxed; we measure how their face sits at rest.
// Thresholds then start above each person's own resting level, so faces that rest with raised brows or a slightly
// open mouth don't trigger gestures, and people with small movements get lower thresholds.
import { BASE } from "./engine.js";
import { median, mad } from "./filters.js";

const GROUPS = {
  mouth: (b) => Math.max(b.mouthLeft || 0, b.mouthRight || 0),
  brow: (b) => Math.max(b.browInnerUp || 0, ((b.browOuterUpLeft || 0) + (b.browOuterUpRight || 0)) / 2),
  jaw: (b) => b.jawOpen || 0,
  eye: (b) => Math.max(b.eyeBlinkLeft || 0, b.eyeBlinkRight || 0),
};

// samples: blendshape objects from the neutral period. Returns {thresholds, report} or null if too few samples.
export function calibrate(samples, { minSamples = 45 } = {}) {
  const ok = samples.filter(Boolean);
  if (ok.length < minSamples) return null;          // < 1.5 s of face at 30 fps: not enough to trust
  const thresholds = { eyeOpen: BASE.eyeOpen }, report = {};
  for (const [k, f] of Object.entries(GROUPS)) {
    const xs = ok.map(f), m = median(xs), spread = mad(xs);
    // rest + margin: 0.15 above the resting median plus 4 robust deviations (MAD), never below 60 % or above
    // 130 % of the original threshold (so calibration can't make FacePilot hair-trigger or unusable).
    const t = Math.min(BASE[k] * 1.3, Math.max(BASE[k] * 0.6, m + 0.15 + 4 * spread));
    thresholds[k] = +t.toFixed(3);
    report[k] = { rest: +m.toFixed(3), noise: +spread.toFixed(3), threshold: thresholds[k] };
  }
  return { thresholds, report };
}
