// FacePilot gesture engine for StudentBridge: the team's original gestures (legacy.js), made safe for real use.
//
// Same face movements and the same base thresholds as the original desktop app:
//   mouth pulled (mouthLeft / mouthRight)  -> next / prev        (original: cursor right / left)
//   eyebrows up                            -> scroll-up          (original: cursor up)
//   jaw open                               -> scroll-down        (original: cursor down)
//   left wink                              -> select             (original: left click)
//   right wink                             -> back               (original: right click)
//   both eyes closed 0.5 s                 -> play-pause         (original: double click)
// What changes, and why (each measured on tests/fixtures):
//   * a wink must last >= 120 ms with the other eye open: normal blinks start one eye a frame early, and the
//     original turned 4 of 10 normal blinks into clicks;
//   * talking is detected (the jaw opens and closes several times a second) and mouth/jaw gestures are ignored
//     while it lasts: the original moved down while the user spoke;
//   * a gesture must be held >= 250 ms before it counts, and next/prev fire once per gesture;
//   * the both-eyes timer restarts every time the eyes open (the original could carry an old start time over);
//   * thresholds scale with `sensitivity` and can be personalised by calibration (calibrate.js).
import { OneEuro } from "./filters.js";

export const ACTIONS = ["next", "prev", "scroll-down", "scroll-up", "play-pause", "select", "back"];
export const BASE = { mouth: 0.35, brow: 0.50, jaw: 0.45, eye: 0.55, eyeOpen: 0.30 };   // legacy/src/gesture_detector.py
const NAMES = ["mouthLeft", "mouthRight", "jawOpen", "browInnerUp", "browOuterUpLeft", "browOuterUpRight",
  "eyeBlinkLeft", "eyeBlinkRight"];

export const DEFAULTS = {
  sensitivity: 0.5,        // 0 = needs big movements, 1 = small movements are enough
  select: "wink",          // "wink" | "dwell" | "both"
  dwellMs: 1200,           // dwell: stay still this long on a target to select it
  holdMs: 250,             // a direction must be held this long (original: 2 frames ≈ 67 ms at 30 fps; too twitchy)
  repeatMs: 400,           // scroll repeats while brows/jaw are held
  winkMs: 120,             // shortest wink that counts; natural blinks of one eye are shorter in the fixtures
  bothEyesMs: 500,         // original double_click_hold
  cooldownMs: 800,         // original cooldown between eye events
  talkWindowMs: 1000,      // look this far back to decide if the user is talking
  talkSwings: 3,           // jaw open/close swings in the window that mean "talking"
  talkSwing: 0.12,         // smallest jaw movement that counts as a swing
  talkHoldMs: 800,         // keep ignoring mouth/jaw this long after talking stops
  thresholds: null,        // calibrated thresholds {mouth, brow, jaw, eye, eyeOpen}, else BASE scaled by sensitivity
  map: { RIGHT: "next", LEFT: "prev", UP: "scroll-up", DOWN: "scroll-down",
         LEFT_WINK: "select", RIGHT_WINK: "back", BOTH_EYES: "play-pause" },
};

export function scaledThresholds(sensitivity, base = BASE) {
  // sensitivity 0.5 -> exactly the original thresholds; 0 -> 30 % higher; 1 -> 30 % lower (eyeOpen unchanged).
  const s = Math.min(1, Math.max(0, sensitivity));
  const f = 1.3 - 0.6 * s;
  return { mouth: base.mouth * f, brow: base.brow * f, jaw: base.jaw * f, eye: base.eye * f, eyeOpen: base.eyeOpen };
}

export class GestureEngine {
  constructor(settings = {}) {
    this.update(settings);
    this.filters = Object.fromEntries(NAMES.map((n) => [n, new OneEuro()]));
    this.reset();
  }

  update(settings = {}) {
    this.s = { ...DEFAULTS, ...(this.s || {}), ...settings, map: { ...DEFAULTS.map, ...((this.s || {}).map || {}), ...(settings.map || {}) } };
    this.th = this.s.thresholds ? { ...BASE, ...this.s.thresholds } : scaledThresholds(this.s.sensitivity);
  }

  reset() {
    this.dir = "CENTER"; this.candidate = "CENTER"; this.candidateSince = null; this.firedFor = null; this.lastRepeat = 0;
    this.eye = { leftSince: null, rightSince: null, bothSince: null, fired: false, lastEvent: -1e9 };
    this.jawHist = []; this.jawRaw = []; this.talkingUntil = -1e9;
    this.lastMove = null; this.dwellFired = false;
    if (this.filters) Object.values(this.filters).forEach((f) => f.reset());
  }

  // frame: {t: seconds, blendshapes: {name: 0..1} | null (no face)}
  // returns {direction, actions: [...], talking, progress: {hold, eyes, dwell}}
  step(frame) {
    const t = frame.t, ms = t * 1000;
    const out = { direction: "CENTER", actions: [], talking: false, progress: { hold: 0, eyes: 0, dwell: 0 } };
    if (!frame.blendshapes) { this.reset(); return out; }            // face lost: forget everything, do nothing
    const raw = frame.blendshapes, v = {};
    for (const n of NAMES) v[n] = this.filters[n].filter(raw[n] || 0, t);
    // Eyes use the raw values: smoothing would stretch short blinks into "winks".
    const lb = raw.eyeBlinkLeft || 0, rb = raw.eyeBlinkRight || 0;

    this.jawRaw = [...(this.jawRaw || []).slice(-2), raw.jawOpen || 0];
    const jawMed = [...this.jawRaw].sort((a, b) => a - b)[this.jawRaw.length >> 1];   // median of 3: drops one-frame spikes
    const talking = this.#talking(jawMed, ms);
    out.talking = talking;

    // ---- direction (mouth / brows / jaw) ----
    const brow = Math.max(v.browInnerUp, (v.browOuterUpLeft + v.browOuterUpRight) / 2);
    let d = "CENTER";
    if (!talking && v.mouthLeft > this.th.mouth && v.mouthLeft > v.mouthRight) d = "RIGHT";
    else if (!talking && v.mouthRight > this.th.mouth && v.mouthRight > v.mouthLeft) d = "LEFT";
    else if (brow > this.th.brow) d = "UP";
    else if (!talking && v.jawOpen > this.th.jaw) d = "DOWN";
    if (d !== this.candidate) { this.candidate = d; this.candidateSince = ms; this.firedFor = null; }
    const held = ms - (this.candidateSince ?? ms);
    if (d !== "CENTER") {
      out.progress.hold = Math.min(1, held / this.s.holdMs);
      if (held >= this.s.holdMs) {
        this.dir = d;
        const action = this.s.map[d];
        if (d === "UP" || d === "DOWN") {
          if (this.firedFor !== d || ms - this.lastRepeat >= this.s.repeatMs) {
            out.actions.push(action); this.firedFor = d; this.lastRepeat = ms;
          }
        } else if (this.firedFor !== d) { out.actions.push(action); this.firedFor = d; }
        this.lastMove = ms; this.dwellFired = false;
      }
    } else { this.dir = "CENTER"; }
    out.direction = this.dir;

    // ---- eyes ----
    const e = this.eye, th = this.th;
    const leftClosed = lb > th.eye, rightClosed = rb > th.eye;
    const both = leftClosed && rightClosed;
    const cool = ms - e.lastEvent >= this.s.cooldownMs;
    if (both) {
      e.leftSince = e.rightSince = null;
      if (e.bothSince === null) e.bothSince = ms;
      out.progress.eyes = Math.min(1, (ms - e.bothSince) / this.s.bothEyesMs);
      if (!e.fired && ms - e.bothSince >= this.s.bothEyesMs && cool) {
        out.actions.push(this.s.map.BOTH_EYES); e.fired = true; e.lastEvent = ms;
      }
    } else {
      e.bothSince = null; e.fired = false;
      const winkL = leftClosed && rb < th.eyeOpen, winkR = rightClosed && lb < th.eyeOpen;
      e.leftSince = winkL ? (e.leftSince ?? ms) : null;
      e.rightSince = winkR ? (e.rightSince ?? ms) : null;
      const allowWink = this.s.select !== "dwell";
      for (const [since, key] of [[e.leftSince, "LEFT_WINK"], [e.rightSince, "RIGHT_WINK"]]) {
        if (since === null || !allowWink || !cool) continue;
        if (ms - since >= this.s.winkMs) {
          out.actions.push(this.s.map[key]); e.lastEvent = ms;
          if (key === "LEFT_WINK") e.leftSince = Infinity; else e.rightSince = Infinity;   // once per wink
        }
      }
      if (e.leftSince === Infinity && !winkL) e.leftSince = null;
      if (e.rightSince === Infinity && !winkR) e.rightSince = null;
    }

    // ---- dwell select (for students who can't wink) ----
    if (this.s.select === "dwell" || this.s.select === "both") {
      const still = this.dir === "CENTER" && !both;
      if (still && this.lastMove !== null && !this.dwellFired) {
        const p = (ms - this.lastMove) / this.s.dwellMs;
        out.progress.dwell = Math.min(1, p);
        if (p >= 1) { out.actions.push("select"); this.dwellFired = true; }
      }
    }
    return out;
  }

  // Talking: the jaw swings open/closed several times a second. Count direction changes of jawOpen (median of the
  // last 3 frames, so single noisy frames don't count), ignoring moves under talkSwing = 0.12, in the last
  // talkWindowMs; >= talkSwings swings means talking. Tuned on the fixtures: speech swings ~0.3, noise stays below.
  #talking(jaw, ms) {
    const h = this.jawHist;
    h.push([ms, jaw]);
    while (h.length && ms - h[0][0] > this.s.talkWindowMs) h.shift();
    let swings = 0, dir = 0, anchor = h.length ? h[0][1] : 0;
    for (const [, y] of h) {
      const dy = y - anchor;
      if (Math.abs(dy) >= this.s.talkSwing) {
        const nd = Math.sign(dy);
        if (dir !== 0 && nd !== dir) swings++;
        dir = nd; anchor = y;
      }
    }
    if (swings >= this.s.talkSwings) this.talkingUntil = ms + this.s.talkHoldMs;
    return ms < this.talkingUntil;
  }
}
