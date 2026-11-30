// Greek Sign Language fingerspelling classifier (24 letters Α–Ω).
// Ported to plain JavaScript from Signo (https://github.com/seograth/signo, MIT,
// © 2026 Signo Contributors): same normalization, network forward pass,
// finger-shape rules and smoothing. Model weights: signo/gsl_model.json.

export const GREEK_LETTERS = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ".split("");

function normalize(lm) {
  const w = lm[0];
  const c = lm.map((p) => ({ x: p.x - w.x, y: p.y - w.y, z: (p.z || 0) - (w.z || 0) }));
  const m = c[9];
  const s = Math.hypot(m.x, m.y, m.z) || 1;
  return c.flatMap((p) => [p.x / s, p.y / s, p.z / s]);
}

function fingers(lm) {
  const d = (i, j) => Math.hypot(lm[i].x - lm[j].x, lm[i].y - lm[j].y, (lm[i].z || 0) - (lm[j].z || 0));
  const r = d(0, 9) || 0.2;
  const ext = (tip, pip) => d(tip, 0) > d(pip, 0) * 1.15 && lm[tip].y < lm[pip].y;
  const f = {
    thumbExt: d(4, 2) > 0.45 * r && d(4, 9) > 0.5 * r,
    indexExt: ext(8, 6), middleExt: ext(12, 10), ringExt: ext(16, 14), pinkyExt: ext(20, 18),
    tI: d(4, 8) < 0.35 * r, tP: d(4, 20) < 0.35 * r,
    imTogether: d(8, 12) < 0.3 * r, mrTogether: d(12, 16) < 0.3 * r,
  };
  f.curl = [f.indexExt, f.middleExt, f.ringExt, f.pinkyExt].filter((x) => !x).length;
  return f;
}

export class GslClassifier {
  constructor(model) {
    this.model = model;
    this.history = [];
  }

  reset() {
    this.history = [];
  }

  forward(input) {
    let a = Float32Array.from(input);
    for (const L of this.model.layers) {
      if (L.type === "Dense") {
        const out = new Float32Array(L.biases.length);
        for (let j = 0; j < out.length; j++) {
          let s = L.biases[j];
          for (let i = 0; i < a.length; i++) s += a[i] * L.weights[i][j];
          out[j] = s;
        }
        a = out;
      } else if (L.type === "BatchNormalization") {
        const eps = L.epsilon || 1e-3;
        for (let i = 0; i < a.length; i++) a[i] = L.gamma[i] * ((a[i] - L.mean[i]) / Math.sqrt(L.variance[i] + eps)) + L.beta[i];
      } else if (L.type === "Activation" && L.activation === "relu") {
        for (let i = 0; i < a.length; i++) a[i] = Math.max(0, a[i]);
      }
    }
    const mx = Math.max(...a);
    const e = Array.from(a, (v) => Math.exp(v - mx));
    const sum = e.reduce((x, y) => x + y, 0);
    return e.map((v) => v / sum);
  }

  /** landmarks: 21 points {x,y,z}, in the "left-looking" frame Signo was trained on. */
  predict(landmarks) {
    if (!landmarks || landmarks.length < 21) return null;
    const p = this.forward(normalize(landmarks));
    const f = fingers(landmarks);
    const boost = (i, k, min) => (p[i] = Math.max(p[i] * k, min));
    // Finger-shape rules from Signo, to separate letters that look alike.
    if (f.curl >= 3 && f.thumbExt) boost(0, 2.2, 0.5); // Α
    if (f.indexExt && f.middleExt && f.ringExt && f.pinkyExt) boost(1, 2.5, 0.55); // Β
    if (f.indexExt && f.thumbExt && !f.middleExt && !f.ringExt && !f.pinkyExt) { boost(2, 2, 0.45); boost(10, 2, 0.45); } // Γ, Λ
    if (f.indexExt && !f.middleExt && !f.ringExt && !f.pinkyExt) boost(3, 2.2, 0.5); // Δ
    if (f.curl === 4 && f.tI && f.tP) boost(4, 2.2, 0.5); // Ε
    if (f.indexExt && f.middleExt && f.imTogether && !f.ringExt && !f.pinkyExt) boost(6, 2.5, 0.55); // Η
    if (f.pinkyExt && !f.indexExt && !f.middleExt && !f.ringExt && !f.thumbExt) boost(8, 2.5, 0.55); // Ι
    if (f.imTogether && f.mrTogether && !f.tP) { boost(11, 3.5, 0.65); p[12] *= 0.2; p[4] *= 0.2; } // Μ
    else if (f.imTogether && !f.mrTogether && !f.tP) { boost(12, 3.5, 0.65); p[11] *= 0.2; p[4] *= 0.2; } // Ν
    if (f.tI && f.curl >= 3) boost(14, 2.2, 0.5); // Ο
    if (f.curl === 4 && !f.thumbExt) boost(17, 2.2, 0.5); // Σ
    if (f.thumbExt && f.pinkyExt && !f.indexExt && !f.middleExt && !f.ringExt) boost(19, 2.5, 0.6); // Υ
    if (f.tI && f.middleExt && f.ringExt && f.pinkyExt) boost(20, 2.5, 0.6); // Φ
    if (f.indexExt && f.middleExt && f.ringExt && !f.pinkyExt) boost(22, 2.5, 0.6); // Ψ
    const sum = p.reduce((x, y) => x + y, 0);
    const probs = p.map((v) => v / sum);
    this.history.push(probs);
    if (this.history.length > 3) this.history.shift();
    const smooth = probs.map((_, i) => this.history.reduce((s, h) => s + h[i], 0) / this.history.length);
    const ranked = smooth.map((c, i) => ({ letter: GREEK_LETTERS[i], confidence: c })).sort((a, b) => b.confidence - a.confidence);
    return { letter: ranked[0].letter, confidence: ranked[0].confidence, top: ranked.slice(0, 3) };
  }
}
