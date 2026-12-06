// The signer's face. In a sign language the face is grammar and lexicon, not decoration: the brows mark questions,
// the head shakes a negation, and many signs carry a mouth pattern (Antzakas 2006 for ΕΝΓ negation; "Towards
// AI-driven Sign Language Generation with Non-manual Markers", CHI 2025: adding facial expressions raised user
// acceptance). Pure functions, no three.js: unit-tested in plain Node (tests/face.test.mjs).
//
// One channel space for everything: the 52 ARKit blendshape names (MediaPipe Face Landmarker gives the same names).
//   recorded face  - frames carry "f" (values in clip.face_keys order), extracted from the source video
//   legacy face    - older frames carry "e" (7 Kalidokit values: blink, aa, ih, ee, oh, ou, surprised)
//   grammar        - prosody markers { brow: -1..1 } from the GSL plan ([RULE] unless a source says otherwise)
// Layers (McDonald 2025; "Challenges ... portraying emotion in generated sign language", 2025): the mouth, jaw and
// cheeks always come from the sign itself (lexical); while a grammatical marker is held, the BROWS are the grammar's,
// otherwise the sign's own. Nothing here invents a facial expression a sign did not have.
//
// Output, picked per character (faceRig):
//   "arkit" - the model has ARKit-named morph targets ("perfect sync"): every channel drives its own target
//   "vroid" - a VRoid model (Fcl_* morph targets): brows, eyes and mouth are separate, so a question's raised brows
//             no longer drag the "surprised" whole-face preset (gaping mouth, wide eyes) along with them
//   "presets" - only the VRM expression presets: the old behaviour, approximated from the channels

export const ARKIT = [
  "browDownLeft", "browDownRight", "browInnerUp", "browOuterUpLeft", "browOuterUpRight",
  "cheekPuff", "cheekSquintLeft", "cheekSquintRight", "eyeBlinkLeft", "eyeBlinkRight",
  "eyeSquintLeft", "eyeSquintRight", "eyeWideLeft", "eyeWideRight",
  "jawForward", "jawLeft", "jawOpen", "jawRight",
  "mouthClose", "mouthDimpleLeft", "mouthDimpleRight", "mouthFrownLeft", "mouthFrownRight", "mouthFunnel",
  "mouthLeft", "mouthLowerDownLeft", "mouthLowerDownRight", "mouthPressLeft", "mouthPressRight", "mouthPucker",
  "mouthRight", "mouthRollLower", "mouthRollUpper", "mouthShrugLower", "mouthShrugUpper",
  "mouthSmileLeft", "mouthSmileRight", "mouthStretchLeft", "mouthStretchRight",
  "mouthUpperUpLeft", "mouthUpperUpRight", "noseSneerLeft", "noseSneerRight", "tongueOut",
];
const BROWS = new Set(["browDownLeft", "browDownRight", "browInnerUp", "browOuterUpLeft", "browOuterUpRight"]);
const clamp01 = (x) => (x > 1 ? 1 : x > 0 ? x : 0);
const avg = (c, a, b) => ((c[a] || 0) + (c[b] || 0)) / 2;

// MediaPipe's blendshapes on a small, compressed dictionary video are weaker than ARKit's on a phone: a clearly open
// mouth scores ~0.4-0.6 jawOpen. A modest gain makes the mouthing visible without exaggerating it.
export const RECORDED_GAIN = { jawOpen: 1.5, mouthFunnel: 1.4, mouthPucker: 1.3, browInnerUp: 1.2, browOuterUpLeft: 1.2,
  browOuterUpRight: 1.2, browDownLeft: 1.3, browDownRight: 1.3, cheekPuff: 1.4 };

/** A frame's face as ARKit channels, or null if the frame carries none. */
export function frameChannels(frame, keys) {
  if (frame && Array.isArray(frame.f) && Array.isArray(keys) && frame.f.length === keys.length) {
    const c = {};
    keys.forEach((k, i) => { const v = frame.f[i]; if (typeof v === "number") c[k] = clamp01(v * (RECORDED_GAIN[k] || 1)); });
    return c;
  }
  const e = frame && frame.e;
  if (e && typeof e === "object") {                      // legacy Kalidokit values
    const s = clamp01(e.surprised || 0);
    return {
      eyeBlinkLeft: clamp01(e.blink || 0), eyeBlinkRight: clamp01(e.blink || 0),
      jawOpen: clamp01(e.aa || 0), mouthFunnel: clamp01(e.oh || 0), mouthPucker: clamp01(e.ou || 0),
      mouthStretchLeft: clamp01(e.ih || 0), mouthStretchRight: clamp01(e.ih || 0),
      mouthSmileLeft: clamp01((e.ee || 0) * 0.6), mouthSmileRight: clamp01((e.ee || 0) * 0.6),
      browInnerUp: s, browOuterUpLeft: s, browOuterUpRight: s,
    };
  }
  return null;
}

/**
 * Grammar on the brows: brow > 0 raises them (yes/no questions, topics), brow < 0 draws them together and down
 * (wh-questions). Small eye changes go with them, as in signers' faces. Strength of the cue = |brow|.
 */
export function grammarChannels(nm) {
  if (!nm || !nm.brow) return null;
  const b = Math.max(-1, Math.min(1, nm.brow));
  if (b > 0) {
    return { browInnerUp: 0.85 * b, browOuterUpLeft: 0.85 * b, browOuterUpRight: 0.85 * b,
      eyeWideLeft: 0.25 * b, eyeWideRight: 0.25 * b, browDownLeft: 0, browDownRight: 0 };
  }
  return { browDownLeft: -0.8 * b, browDownRight: -0.8 * b, browInnerUp: -0.25 * b, browOuterUpLeft: 0, browOuterUpRight: 0,
    eyeSquintLeft: -0.3 * b, eyeSquintRight: -0.3 * b };
}

/** Lexical face + grammar brows (grammar wins on the brows while it is held) + blink. */
export function composeFace({ lexical = null, grammar = null, blink = 0 } = {}) {
  const out = {};
  if (lexical) for (const [k, v] of Object.entries(lexical)) if (!(grammar && BROWS.has(k))) out[k] = v;
  if (grammar) for (const [k, v] of Object.entries(grammar)) out[k] = BROWS.has(k) ? v : Math.max(out[k] || 0, v);
  if (!(out.eyeBlinkLeft > 0.05 || out.eyeBlinkRight > 0.05) && blink > 0) {
    out.eyeBlinkLeft = Math.max(out.eyeBlinkLeft || 0, blink);
    out.eyeBlinkRight = Math.max(out.eyeBlinkRight || 0, blink);
  }
  return out;
}

/** Ease every channel towards its target (frame-rate independent `k` = 1 - exp(-dt/tau)). Missing = back to 0. */
export function easeChannels(cur, want, k) {
  const out = {};
  const keys = new Set([...Object.keys(cur || {}), ...Object.keys(want || {})]);
  for (const key of keys) {
    const a = (cur && cur[key]) || 0, b = (want && want[key]) || 0;
    const v = a + (b - a) * k;
    if (v > 1e-3 || b > 0) out[key] = v;
  }
  return out;
}

// ---- mouth shapes from ARKit channels (shared by the VRoid and preset outputs) -------------------------------
// Viseme-like decomposition: how open, how round (O vs U), how spread (I vs E).
export function mouthShapes(c) {
  const open = c.jawOpen || 0;
  const funnel = c.mouthFunnel || 0, pucker = c.mouthPucker || 0;
  const round = Math.max(funnel, pucker);
  const stretch = avg(c, "mouthStretchLeft", "mouthStretchRight");
  const smile = avg(c, "mouthSmileLeft", "mouthSmileRight");
  return {
    A: clamp01(open * (1 - 0.7 * round)),
    O: clamp01(Math.min(1, funnel * 1.1) * (0.4 + 0.6 * Math.min(1, open * 2))),
    U: clamp01(pucker * (1 - 0.6 * open)),
    I: clamp01(stretch * (1 - round)),
    E: clamp01(Math.max(0, smile - 0.15) * 0.7 * (1 - round) + 0.3 * stretch * open),
    smile: clamp01(smile),
    frown: clamp01(avg(c, "mouthFrownLeft", "mouthFrownRight")),
    close: clamp01(Math.max(c.mouthClose || 0, avg(c, "mouthPressLeft", "mouthPressRight"), (c.mouthRollLower || 0) * 0.8)),
  };
}

/** Channels -> VRoid Fcl_* morph targets (names without the mesh prefix). */
export function toVroid(c) {
  const m = mouthShapes(c);
  const up = Math.max(c.browInnerUp || 0, avg(c, "browOuterUpLeft", "browOuterUpRight"));
  const outer = avg(c, "browOuterUpLeft", "browOuterUpRight");
  return {
    Fcl_BRW_Surprised: clamp01(up),
    Fcl_BRW_Angry: clamp01(avg(c, "browDownLeft", "browDownRight")),
    Fcl_BRW_Sorrow: clamp01((c.browInnerUp || 0) - outer),          // inner brows only: concern
    Fcl_EYE_Close_L: clamp01(c.eyeBlinkLeft || 0),
    Fcl_EYE_Close_R: clamp01(c.eyeBlinkRight || 0),
    Fcl_EYE_Surprised: clamp01(avg(c, "eyeWideLeft", "eyeWideRight") * 0.8),
    Fcl_EYE_Angry: clamp01(avg(c, "eyeSquintLeft", "eyeSquintRight") * 0.6),
    Fcl_MTH_A: m.A, Fcl_MTH_O: m.O, Fcl_MTH_U: m.U, Fcl_MTH_I: m.I, Fcl_MTH_E: m.E,
    Fcl_MTH_Joy: clamp01(m.smile * 0.7), Fcl_MTH_Sorrow: clamp01(m.frown * 0.8), Fcl_MTH_Close: clamp01(m.close * 0.7),
    Fcl_MTH_Large: clamp01((c.cheekPuff || 0) * 0.6),
  };
}

/** Channels -> VRM 1.0 expression presets (three-vrm maps VRM 0 names onto these). The fallback. */
export function toPresets(c) {
  const m = mouthShapes(c);
  const up = Math.max(c.browInnerUp || 0, avg(c, "browOuterUpLeft", "browOuterUpRight"));
  return {
    aa: m.A, oh: m.O, ou: m.U, ih: m.I, ee: m.E,
    blinkLeft: clamp01(c.eyeBlinkLeft || 0), blinkRight: clamp01(c.eyeBlinkRight || 0),
    happy: clamp01(m.smile * 0.5),
    surprised: clamp01(up * 0.6),                                    // whole-face presets: kept mild
    angry: clamp01(avg(c, "browDownLeft", "browDownRight") * 0.6),
    sad: clamp01(((c.browInnerUp || 0) - avg(c, "browOuterUpLeft", "browOuterUpRight")) * 0.6),
  };
}

const lower = (s) => s.toLowerCase();

/**
 * Which output a character supports, from the morph target names on its meshes (`names`: array of strings, with or
 * without a "Mesh." prefix). Returns { mode, resolve(name) -> canonical target name or null }.
 */
export function faceRig(names) {
  const bare = new Map();
  for (const n of names || []) {
    const b = n.includes(".") ? n.slice(n.lastIndexOf(".") + 1) : n;
    if (!bare.has(lower(b))) bare.set(lower(b), n);
  }
  const arkitHits = ARKIT.filter((k) => bare.has(lower(k))).length;
  if (arkitHits >= 20) return { mode: "arkit", resolve: (k) => bare.get(lower(k)) || null };
  if (bare.has("fcl_brw_surprised") && bare.has("fcl_mth_a")) return { mode: "vroid", resolve: (k) => bare.get(lower(k)) || null };
  return { mode: "presets", resolve: () => null };
}

/** Channels -> { targetName: weight } for a rig mode ("presets" returns preset names for the expression manager). */
export function faceOutput(mode, c) {
  if (mode === "arkit") {
    const out = {};
    for (const k of ARKIT) out[k] = clamp01(c[k] || 0);
    return out;
  }
  return mode === "vroid" ? toVroid(c) : toPresets(c);
}
