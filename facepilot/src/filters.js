// One Euro filter (Casiez, Roussel & Vogel, CHI 2012): smooths noisy signals without adding lag when they move fast.
// Used on blendshape scores so jitter around a threshold doesn't flicker gestures on and off.
export class OneEuro {
  constructor({ minCutoff = 1.5, beta = 0.3, dCutoff = 1.0 } = {}) {
    // minCutoff 1.5 Hz / beta 0.3: tuned on the fixtures (30 fps blendshapes); keeps a 0.12 s wink visible.
    this.minCutoff = minCutoff; this.beta = beta; this.dCutoff = dCutoff;
    this.x = null; this.dx = 0; this.t = null;
  }
  static alpha(cutoff, dt) { const tau = 1 / (2 * Math.PI * cutoff); return 1 / (1 + tau / dt); }
  reset() { this.x = null; this.dx = 0; this.t = null; }
  filter(value, t) {
    if (this.x === null || this.t === null || t <= this.t) { this.x = value; this.t = t; return value; }
    const dt = t - this.t; this.t = t;
    const dx = (value - this.x) / dt;
    this.dx = this.dx + OneEuro.alpha(this.dCutoff, dt) * (dx - this.dx);
    const cutoff = this.minCutoff + this.beta * Math.abs(this.dx);
    this.x = this.x + OneEuro.alpha(cutoff, dt) * (value - this.x);
    return this.x;
  }
}

// Robust statistics for calibration.
export function median(xs) {
  if (!xs.length) return 0;
  const s = [...xs].sort((a, b) => a - b), m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}
export function mad(xs) { const m = median(xs); return median(xs.map((x) => Math.abs(x - m))); }
