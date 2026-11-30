// Motion maths for sign transitions. Kept in its own file with no dependency beyond three.js
// so it can be unit-tested in plain Node (see tests/motion.test.mjs).
import * as THREE from "three";

// ---- Transitions between signs (co-articulation) -------------------------------------
// A sentence is not a playlist. Between two signs the hand has to TRAVEL, and the way it
// travels is part of the language ("co-articulation"). Cross-fading the two poses is what
// most signing avatars do and it looks wrong: during the fade the hand keeps performing
// the tail of the old sign while sliding into the new one.
// Instead we use the technique game engines use for exactly this problem - inertialization
// (Bollo, GDC 2018), in the "dead blending" form (Holden, 2023): remember where the previous
// motion was HEADING, let it carry on and decay, and cross-fade that extrapolation into the
// new sign. The hand leaves the old sign with its own momentum and arrives settled.

// A joint turning faster than this is not moving, it JUMPED (a stalled frame, a pose reset): there is no
// momentum to carry. Fast human wrist/forearm rotation stays well under 15 rad/s.
export const MAX_JOINT_SPEED = 20;
// The momentum carried into a transition adds at most this much rotation (rad, ~29 deg). Without a cap a
// one-frame jump read as 16 rad/s became up to ~215 deg of extra turn: the hand whipped round mid-transition.
export const MAX_CARRY = 0.5;

// Angular velocity between two orientations, as an axis and a speed in rad/s.
export const qVelocity = (prev, cur, dt) => {
  if (!prev || !cur || !(dt > 1e-4)) return null;
  const d = cur.clone().multiply(prev.clone().invert());
  if (d.w < 0) { d.x = -d.x; d.y = -d.y; d.z = -d.z; d.w = -d.w; } // take the short way round
  const s = Math.hypot(d.x, d.y, d.z);
  if (s < 1e-7) return null;
  const ang = 2 * Math.atan2(s, Math.min(1, Math.abs(d.w)));
  const speed = ang / dt;
  if (!(speed > 1e-3) || speed > MAX_JOINT_SPEED) return null;   // still, or a jump rather than motion
  return { axis: new THREE.Vector3(d.x / s, d.y / s, d.z / s), speed: Math.min(speed, 16) };
};

// Where that motion would have got to after t seconds, slowing down with time constant tau.
export const qExtrapolate = (q0, v, t, tau) => {
  if (!v) return q0;
  const ang = Math.min(MAX_CARRY, v.speed * tau * (1 - Math.exp(-t / tau)));
  return new THREE.Quaternion().setFromAxisAngle(v.axis, ang).multiply(q0);
};

export const smoothstep = (x) => { const a = Math.min(1, Math.max(0, x)); return a * a * (3 - 2 * a); };
// Quintic C2 ease (zero velocity AND zero acceleration at both ends): removes start/end kick in sign transitions.
export const smootherstep = (x) => { const a = Math.min(1, Math.max(0, x)); return a * a * a * (a * (6 * a - 15) + 10); };

// How far the hands have to travel from one sign's last pose to the next sign's first pose,
// in arm-lengths. A sign that ends where the next begins needs no journey; one that ends at
// the hip and starts at the forehead needs a real one.
// Shortest angle between two [x, y, z, w] rotations, in radians.
export const quatAngle = (a, b) => {
  const d = Math.abs(a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]);
  return 2 * Math.acos(Math.min(1, d));
};

// Interpolating two recorded rotations. Normalized lerp rather than slerp: between two frames
// 1/25 s apart the angle is small, where the two agree to well under a degree, and this needs
// no trigonometry at 60 frames a second across 60 bones.
export const mixQuat = (a, b, w) => {
  const s = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -1 : 1;
  const o = [a[0] + (b[0] * s - a[0]) * w, a[1] + (b[1] * s - a[1]) * w,
             a[2] + (b[2] * s - a[2]) * w, a[3] + (b[3] * s - a[3]) * w];
  const n = Math.hypot(o[0], o[1], o[2], o[3]) || 1;
  return [o[0] / n, o[1] / n, o[2] / n, o[3] / n];
};

// Arm bones, for judging how big a journey a transition is when a clip carries rotations
// instead of wrist targets.
const ARM_BONES = ["leftUpperArm", "rightUpperArm", "leftLowerArm", "rightLowerArm"];

/**
 * How far apart two frames are, as a number around 0..1, whichever way they store the pose.
 * Clips recorded through tracking carry wrist targets (`a`); clips imported from SMPL-X
 * carry joint rotations (`q`). Both need a transition whose length fits the distance.
 */
export const transitionNeed = (from, to) => {
  if (!from || !to) return null;
  const byTarget = travelDistance(from.a, to.a);
  if (byTarget !== null) {
    // Also account for large handshape / palm flips when wrists happen to end and start nearby.
    const handDiff = from.h && to.h ? 0.35 * shapeChange({ h: from.h }, { h: to.h }) : 0;
    return Math.max(byTarget, handDiff);
  }
  if (!from.q || !to.q) return null;
  let worst = 0;
  for (const bone of ARM_BONES) {
    const a = from.q[bone], b = to.q[bone];
    if (a && b) worst = Math.max(worst, quatAngle(a, b));
  }
  return Math.min(1, worst / 2.0);
};

export const travelDistance = (from, to) => {
  if (!from || !to) return null;
  let d = 0;
  for (const side of ["Right", "Left"]) {
    const a = from[side], b = to[side];
    if (!a || !b || !a.t || !b.t) continue;
    d = Math.max(d, Math.hypot(a.t[0] - b.t[0], a.t[1] - b.t[1], a.t[2] - b.t[2]));
  }
  return d;
};

// SA9: Natural inter-sign transition duration & front-of-chest C2 wrist arc.
// Peak derivative of smootherstep(u) is 15/8 = 1.875, so dur >= 1.875 * d / maxSpeed keeps large
// (>1.2 sw) cross-space wrist jumps under comfortable human signing speed (~3.2 sw/s) instead of
// saturating at 0.52 s and whipping the arm at 5-6+ sw/s, while short/medium jumps stay brisk.
export const TRANSITION_MAX_SPEED = 3.2; // shoulder-widths / s
export const transitionDuration = (d, { maxSpeed = TRANSITION_MAX_SPEED, minDur = 0.12, maxDur = 0.68 } = {}) => {
  if (d === null || d === undefined || !(d >= 0)) return 0.34;
  const base = Math.max(minDur, 0.12 + 0.28 * d);
  const speedBound = maxSpeed > 0 ? (1.875 * d) / maxSpeed : base;
  return Math.min(maxDur, Math.max(base, speedBound));
};

// Smooth Cartesian wrist + elbow arc during inter-sign lead-in (u in [0, 1]).
// Uses C2 smootherstep timing and adds a gentle outward (+Z) clearance bow on large (>0.8 sw) jumps
// so the hand glides cleanly in front of the torso instead of plowing through the chest or swinging wide.
export const transitionWristArc = (fromFrame, toFrame, u) => {
  if (!fromFrame || !toFrame || !fromFrame.a || !toFrame.a) return toFrame;
  const w = smootherstep(u);
  const aOut = { ...toFrame.a };
  let changed = false;
  for (const side of ["Right", "Left"]) {
    const fa = fromFrame.a[side], ta = toFrame.a[side];
    if (!fa || !ta || !fa.t || !ta.t) continue;
    const d = Math.hypot(ta.t[0] - fa.t[0], ta.t[1] - fa.t[1], ta.t[2] - fa.t[2]);
    if (d < 0.02) continue;
    const bow = d > 0.8 ? 0.18 * Math.min(1, (d - 0.8) / 0.8) : 0;
    const mx = 0.5 * (fa.t[0] + ta.t[0]);
    const my = 0.5 * (fa.t[1] + ta.t[1]);
    const mz = (bow > 0 ? Math.max(fa.t[2], ta.t[2]) : 0.5 * (fa.t[2] + ta.t[2])) + bow;
    const m = [mx, my, mz];
    const omt = 1 - w;
    const t = [0, 1, 2].map((i) => omt * omt * fa.t[i] + 2 * w * omt * m[i] + w * w * ta.t[i]);
    const e = fa.e && ta.e ? [0, 1, 2].map((i) => fa.e[i] + (ta.e[i] - fa.e[i]) * w) : ta.e;
    const l = fa.l != null && ta.l != null ? fa.l + (ta.l - fa.l) * w : ta.l;
    aOut[side] = { ...ta, t, ...(e ? { e } : {}), ...(l != null ? { l } : {}) };
    changed = true;
  }
  return changed ? { ...toFrame, a: aOut } : toFrame;
};

// Non-manual markers: eyebrows, and a head that shakes, nods, tilts or leans in.
// In sign languages these are grammar, not decoration - a raised brow is what makes a
// sentence a question. DRAFT: strengths and shapes still to be checked by a Deaf signer.
// The head offset a marker asks for at time t, as an angle in radians. Deliberately a pure
// function of time with a hard ceiling: the first version of this built the offset up frame by
// frame on top of the previous frame's result, and a steady marker like a tilt turned into a
// full spin within a second. An absolute angle cannot do that.
export const HEAD_LIMIT = 0.35;   // rad, about 20 degrees. A head is not a turret.
export const headAngle = (move, t, amp) => {
  if (!move) return 0;
  const phase = move.hz ? Math.sin(t * move.hz * 2 * Math.PI) : 1;
  const a = move.amp * phase * amp;
  return Math.max(-HEAD_LIMIT, Math.min(HEAD_LIMIT, a));
};

export const HEAD_MOVES = {
  shake:   { axis: "y", amp: 0.14, hz: 2.0 },
  nod:     { axis: "x", amp: 0.11, hz: 1.7 },
  tilt:    { axis: "z", amp: 0.09, hz: 0 },
  forward: { axis: "x", amp: 0.08, hz: 0 },
};

// Idle micro-motion when waiting between utterances: subtle breathing, gentle head sway, and varied-interval blinks.
// Pure functions of time (applied via delta-removal in avatar.js so they can never drift), disabled under reducedMotion.
const BLINK_CYCLE = 11.4;
const BLINK_AT = [2.6, 6.1, 9.8]; // intervals 3.5 s, 3.7 s, 4.2 s (non-metronomic)
const BLINK_DUR = 0.16;

export const idleBlink = (t) => {
  const m = ((t % BLINK_CYCLE) + BLINK_CYCLE) % BLINK_CYCLE;
  for (const at of BLINK_AT) {
    const d = m - at;
    if (d >= 0 && d < BLINK_DUR) {
      const s = Math.sin((d / BLINK_DUR) * Math.PI);
      return s * s;
    }
  }
  return 0;
};

export const idleMotion = (t, { reducedMotion = false } = {}) => {
  if (reducedMotion) return { spineX: 0, chestX: 0, shoulderZ: 0, headY: 0, headZ: 0, blink: 0 };
  return {
    spineX: 0.014 * Math.sin(t * 1.45),
    chestX: 0.010 * Math.sin(t * 1.45 - 0.35),
    shoulderZ: 0.008 * Math.sin(t * 1.45 - 0.2),
    headY: 0.024 * Math.sin(t * 0.43) + 0.010 * Math.sin(t * 0.97),
    headZ: 0.014 * Math.sin(t * 0.37 + 0.8),
    blink: idleBlink(t),
  };
};


// ---- Physical plausibility for imported motion ------------------------------------------
// Motion fitted to video (SMPL-X) is right about where the signer's hands were, but it was
// fitted to a different body. Played on our character, the same joint angles can put a hand
// inside the chest, palms through each other, or a finger bent sideways. Research systems
// handle this with joint-angle limits and interpenetration terms (SMPLify-X, SignAvatars,
// DexAvatar); we do the same, cheaply, at playback time.

// Human finger ranges in radians, per joint. "flex" = curl towards the palm, "back" = bend
// backwards, "spread" = sideways, "twist" = roll about the finger itself (almost none in a
// real finger; video fitting adds plenty of it, which is what makes fingers look broken).
export const FINGER_LIMITS = {
  Proximal:     { flex: 1.65, back: 0.3,  spread: 0.38, twist: 0.25 },
  Intermediate: { flex: 1.80, back: 0.08, spread: 0.24, twist: 0.18 },
  Distal:       { flex: 1.55, back: 0.15, spread: 0.24, twist: 0.18 },
};
const THUMB_MAX = 1.7; // the thumb moves in a cone; only its total turn is limited

/**
 * Keep one finger joint inside a human range. `q` is a THREE.Quaternion in VRM 1.0 bone space
 * (fingers point along +X on the left hand, -X on the right, palm facing -Y in the rest pose).
 * Returns a new quaternion; bones that are not fingers are returned unchanged.
 */
export const limitFinger = (q, bone) => {
  const m = /^(left|right)(Index|Middle|Ring|Little|Thumb)(Metacarpal|Proximal|Intermediate|Distal)$/.exec(bone);
  if (!m) return q;
  const r = q.clone();
  if (r.w < 0) { r.x = -r.x; r.y = -r.y; r.z = -r.z; r.w = -r.w; }
  if (m[2] === "Thumb") {
    const ang = 2 * Math.atan2(Math.hypot(r.x, r.y, r.z), r.w);
    if (ang <= THUMB_MAX) return r;
    const s = Math.sin(THUMB_MAX / 2) / Math.hypot(r.x, r.y, r.z);
    return new THREE.Quaternion(r.x * s, r.y * s, r.z * s, Math.cos(THUMB_MAX / 2));
  }
  const L = FINGER_LIMITS[m[3]];
  // swing-twist split about the finger's own axis (X): q = swing * twist
  let tw = 2 * Math.atan2(r.x, r.w);
  const twist = new THREE.Quaternion(r.x, 0, 0, r.w).normalize();
  const swing = r.clone().multiply(twist.clone().invert());
  if (swing.w < 0) { swing.x = -swing.x; swing.y = -swing.y; swing.z = -swing.z; swing.w = -swing.w; }
  const sv = Math.hypot(swing.y, swing.z);
  const sa = 2 * Math.atan2(sv, swing.w);
  let ay = sv > 1e-9 ? (swing.y / sv) * sa : 0;
  let az = sv > 1e-9 ? (swing.z / sv) * sa : 0;
  const curl = m[1] === "left" ? -1 : 1; // which way round Z bends this hand's fingers into the palm
  const c = az * curl;
  // A tracked finger bent past ~100 deg "backwards" (c < -1.75) wrapped across +-PI from a deep curl:
  // clamp to max flexion (curled into the palm), not -back (which snaps closed fists flat open).
  let f = c < -1.75 ? L.flex : Math.max(-L.back, Math.min(L.flex, c));
  const ayClamped = Math.max(-L.spread, Math.min(L.spread, ay));
  // When edge-on monocular palm roll projects a curled finger sideways past L.spread, trimming ay alone
  // flattens fists/C/O shapes into FLAT_B. Redirect the trimmed bend magnitude into palmar flexion instead.
  if (f > 0.15 && Math.abs(ay) > L.spread) {
    const excess = Math.abs(ay) - L.spread;
    f = Math.min(L.flex, Math.hypot(f, excess));
  }
  az = f * curl;
  ay = ayClamped;
  tw = Math.max(-L.twist, Math.min(L.twist, tw));
  const a = Math.hypot(ay, az);
  const sw = a > 1e-9
    ? new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, ay / a, az / a), a)
    : new THREE.Quaternion();
  return sw.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), tw));
};

/**
 * A torso cross-section as an egg: half-width W to each side, depth F in front of the spine
 * line and B behind it. If the point (x across, z forward) is inside, return where it has to
 * go to sit on the surface plus `margin`, moving straight out from the spine; else null.
 */
export const pushOutOfSection = (x, z, W, F, B, margin = 0) => {
  const D = z >= 0 ? F : B;
  if (!(W > 0) || !(D > 0)) return null;
  const k = Math.hypot(x / (W + margin), z / (D + margin));
  if (k >= 1) return null;
  if (k < 1e-6) return [0, F + margin]; // dead centre: out through the front
  return [x / k, z / k];
};

/** Same idea for a sphere-ish head or a palm: push p out of a ball of radius r around c. */
export const pushOutOfBall = (p, c, r) => {
  const d = p.clone().sub(c);
  const L = d.length();
  if (L >= r) return null;
  if (L < 1e-6) return null;
  return c.clone().addScaledVector(d, r / L);
};

/** Look up a measured profile (sorted by y) at height y, linearly between samples. */
export const profileAt = (prof, y) => {
  if (!prof || !prof.length) return null;
  if (y <= prof[0].y) return prof[0];
  for (let i = 1; i < prof.length; i++) {
    if (y <= prof[i].y) {
      const a = prof[i - 1], b = prof[i], w = (y - a.y) / ((b.y - a.y) || 1);
      return { y, W: a.W + (b.W - a.W) * w, F: a.F + (b.F - a.F) * w, B: a.B + (b.B - a.B) * w };
    }
  }
  return prof[prof.length - 1];
};

// Collar bones: video fitting often shrugs them far more than a signer really does, and on clothed
// characters a raised collar bone pulls the shirt sleeve out through the vest. Keep them small.
/**
 * A human wrist, not a ball joint (owner: ΠΡΟΓΡΑΜΜΑΤΙΣΜΟΣ "out of this world"). The old cap allowed 75 deg in ANY
 * direction, so tracking noise could fold the hand 75 deg sideways (real: ~20-30) or back onto the forearm.
 * F = forearm direction (elbow -> wrist), H = wanted hand direction (wrist -> middle knuckle), N = wanted palm normal;
 * all unit THREE.Vector3 in the same space. Bending about the palm (flexion/extension) and sideways (radial/ulnar
 * deviation) are limited separately; the limit is symmetric because the palm normal's sign flips between hands.
 * Returns the corrected hand direction (H itself when already inside the range).
 */
export const WRIST_LIMITS = { bend: 1.05, side: 0.45 };   // rad: ~60 deg towards/away from the palm, ~26 deg sideways
export const clampWristDir = (F, H, N, lim = WRIST_LIMITS) => {
  const np = N.clone().sub(F.clone().multiplyScalar(N.dot(F)));
  if (np.lengthSq() < 1e-10) return H.clone();
  np.normalize();
  const sd = F.clone().cross(np).normalize();
  const along = H.dot(F), bend = Math.atan2(H.dot(np), along), side = Math.atan2(H.dot(sd), along);
  const b = Math.max(-lim.bend, Math.min(lim.bend, bend)), s = Math.max(-lim.side, Math.min(lim.side, side));
  if (b === bend && s === side && along > 0) return H.clone();
  return F.clone().add(np.multiplyScalar(Math.tan(b))).add(sd.multiplyScalar(Math.tan(s))).normalize();
};

export const SHOULDER_MAX = 0.22; // rad, about 13 degrees (fitted data reaches 0.42)
export const limitJoint = (q, bone) => {
  if (bone === "leftShoulder" || bone === "rightShoulder") {
    const r = q.w < 0 ? new THREE.Quaternion(-q.x, -q.y, -q.z, -q.w) : q.clone();
    const v = Math.hypot(r.x, r.y, r.z), ang = 2 * Math.atan2(v, r.w);
    if (ang <= SHOULDER_MAX || v < 1e-9) return r;
    const s = Math.sin(SHOULDER_MAX / 2) / v;
    return new THREE.Quaternion(r.x * s, r.y * s, r.z * s, Math.cos(SHOULDER_MAX / 2));
  }
  return limitFinger(q, bone);
};


/**
 * The shortest way OUT of a torso cross-section for a hand that is inside it: forwards through the chest
 * surface, or out through the nearer side - never backwards. (A hand has no business behind the body; a
 * straight "away from the spine" push once sent an arm round the back.) Same arguments as pushOutOfSection.
 */
export const exitSection = (x, z, W, F, B, margin = 0) => {
  const D = z >= 0 ? F : B;
  if (!(W > 0) || !(D > 0)) return null;
  if (Math.hypot(x / (W + margin), z / (D + margin)) >= 1) return null;
  const fx = Math.min(1, Math.abs(x) / (W + margin));
  const zFront = (F + margin) * Math.sqrt(1 - fx * fx);                 // straight forwards, same x
  const fz = Math.min(1, Math.abs(z) / (D + margin));
  const xSide = (x >= 0 ? 1 : -1) * (W + margin) * Math.sqrt(1 - fz * fz); // straight sideways, same z
  return zFront - z <= Math.abs(xSide - x) ? [x, zFront] : [xSide, z];
};

/**
 * How different two frames' hands are: 0 = the same shape in the same place, ~1 = a completely different
 * hand. Used to decide how long the glide between two fingerspelled letters should be - Α to Π turns the
 * whole hand over and needs time, Α to Σ barely moves and must not dawdle.
 */
export const shapeChange = (from, to) => {
  let worst = 0;
  for (const side of ["Right", "Left"]) {
    const a = from && from.h && from.h[side], b = to && to.h && to.h[side];
    if (a && b && a.length === b.length && a.length >= 63) {
      let s = 0;
      for (let i = 0; i < a.length; i += 3) s += Math.hypot(a[i] - b[i], a[i + 1] - b[i + 1], a[i + 2] - b[i + 2]);
      worst = Math.max(worst, (s / (a.length / 3)) * 1.1);    // mean point distance, in palm lengths
    }
    const u = from && from.a && from.a[side], v = to && to.a && to.a[side];
    if (u && v && u.t && v.t) {
      worst = Math.max(worst, Math.hypot(u.t[0] - v.t[0], u.t[1] - v.t[1], u.t[2] - v.t[2]) * 1.6);
    }
    // The elbow counts too, and separately from the wrist. Several letters are drawn by the forearm
    // rather than by the hand - Γ, Λ, Π and Τ all raise the elbow to make the letter's level top bar -
    // so the wrist can be in almost the same place while the forearm swings right through. Measuring
    // only the wrist gave those changes the glide of a letter that barely moves, and the forearm
    // whipped round to catch up.
    if (u && v && u.e && v.e) {
      worst = Math.max(worst, Math.hypot(u.e[0] - v.e[0], u.e[1] - v.e[1], u.e[2] - v.e[2]) * 1.6);
    }
    if (u && v && u.o && v.o) {                                // older hand-authored frames
      for (const k of ["f", "p"]) {
        const x = new THREE.Vector3(...u[k] || u.o[k]).normalize(), y = new THREE.Vector3(...v[k] || v.o[k]).normalize();
        worst = Math.max(worst, Math.acos(Math.max(-1, Math.min(1, x.dot(y)))) / 2);
      }
    }
  }
  return worst;
};

// ---- Two arms in the same space ------------------------------------------------------
// A sign where one hand rests on the other forearm (ΥΠΟΛΟΓΙΣΤΗΣ, ΒΟΗΘΑΩ, ΜΑΘΑΙΝΩ ...) is only
// right when the hand sits ON the arm. The character's proportions are not the signer's, so the
// tracked hand usually ends up a few centimetres INSIDE the other arm, which reads as a blur of
// fingers. These helpers undo exactly that penetration - never more, because pushing the hands
// apart would destroy the contact, which carries meaning.

// Closest point to p on the segment a-b (Ericson, Real-Time Collision Detection).
export const closestOnSegment = (p, a, b) => {
  const ab = b.clone().sub(a);
  const len = ab.lengthSq();
  const t = len < 1e-12 ? 0 : Math.min(1, Math.max(0, p.clone().sub(a).dot(ab) / len));
  return { q: a.clone().addScaledVector(ab, t), t };
};

// Closest pair of points between two segments.
export const closestOnSegments = (a0, a1, b0, b1) => {
  let best = null;
  for (const [p, c, d, flip] of [[a0, b0, b1, false], [a1, b0, b1, false], [b0, a0, a1, true], [b1, a0, a1, true]]) {
    const { q } = closestOnSegment(p, c, d);
    const pair = flip ? { p: q, q: p } : { p, q };
    const dist = p.distanceTo(q);
    if (!best || dist < best.d) best = { ...pair, d: dist };
  }
  // one refinement from the better end point: enough for two short limbs, and always stable
  const r1 = closestOnSegment(best.q, a0, a1);
  const r2 = closestOnSegment(r1.q, b0, b1);
  const d = r1.q.distanceTo(r2.q);
  return d < best.d ? { p: r1.q, q: r2.q, d } : best;
};

// How far, and which way, p must move to be at least `min` from the segment a-b. null when it is fine.
export const separate = (p, a, b, min) => {
  const { q } = closestOnSegment(p, a, b);
  const away = p.clone().sub(q);
  const d = away.length();
  if (d >= min) return null;
  if (d < 1e-6) return null;            // exactly on the bone: no safe direction, leave it to the body rules
  return away.multiplyScalar((min - d) / d);
};
