// Transition maths used for co-articulation between signs (see avatar.js).
// Run with:  node --test tests/
import test from "node:test";
import assert from "node:assert/strict";
import * as THREE from "three";
import { qVelocity, qExtrapolate, smoothstep, smootherstep, travelDistance, idleMotion, idleBlink, MAX_CARRY, MAX_JOINT_SPEED } from "../motion.js";

const axisAngle = (x, y, z, a) => new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(x, y, z), a);
// Angle between two orientations, measured the numerically stable way: acos() next to 1
// loses almost all of its precision, atan2() does not.
const angleBetween = (a, b) => {
  const d = b.clone().multiply(a.clone().invert());
  return 2 * Math.atan2(Math.hypot(d.x, d.y, d.z), Math.abs(d.w));
};

test("a bone that is not moving has no velocity", () => {
  const q = axisAngle(0, 1, 0, 0.4);
  assert.equal(qVelocity(q.clone(), q.clone(), 1 / 60), null);
  assert.equal(qVelocity(null, q, 1 / 60), null);
  assert.equal(qVelocity(q, q, 0), null);
});

test("velocity reads back the speed it was given", () => {
  const dt = 1 / 60, speed = 3; // rad/s about Y
  const prev = axisAngle(0, 1, 0, 0);
  const cur = axisAngle(0, 1, 0, speed * dt);
  const v = qVelocity(prev, cur, dt);
  assert.ok(v);
  assert.ok(Math.abs(v.speed - speed) < 1e-3, `speed ${v.speed}`);
  assert.ok(Math.abs(Math.abs(v.axis.y) - 1) < 1e-6);
});

test("a one-frame jump is not motion: no momentum is carried from it", () => {
  // 3 rad in 1/240 s (a stalled frame, a pose reset) used to read as 16 rad/s and throw the hand round
  assert.equal(qVelocity(axisAngle(0, 1, 0, 0), axisAngle(0, 1, 0, 3.0), 1 / 240), null);
  assert.equal(qVelocity(axisAngle(0, 1, 0, 0), axisAngle(0, 1, 0, 1.6), 1 / 60), null);   // 96 rad/s
  const ok = qVelocity(axisAngle(0, 1, 0, 0), axisAngle(0, 1, 0, 0.2), 1 / 60);              // 12 rad/s: real motion
  assert.ok(ok && ok.speed < MAX_JOINT_SPEED);
});

test("the momentum carried into a transition never adds more than MAX_CARRY of turn", () => {
  const q0 = axisAngle(0, 0, 1, 0.1);
  const v = { axis: new THREE.Vector3(0, 0, 1), speed: 16 };
  for (const tau of [0.06, 0.15, 0.234]) {
    for (const t of [0.05, 0.2, 0.52, 5]) {
      assert.ok(angleBetween(qExtrapolate(q0, v, t, tau), q0) <= MAX_CARRY + 1e-6, `tau ${tau} t ${t}`);
    }
  }
});

test("extrapolation starts at the source pose and settles, never runs away", () => {
  const q0 = axisAngle(0, 1, 0, 0.2);
  const v = { axis: new THREE.Vector3(0, 1, 0), speed: 2 };   // speed * tau below MAX_CARRY: the cap does not bite
  const tau = 0.2;
  assert.ok(angleBetween(qExtrapolate(q0, v, 0, tau), q0) < 1e-9, "t=0 is the source pose");
  const a = angleBetween(qExtrapolate(q0, v, 0.05, tau), q0);
  const b = angleBetween(qExtrapolate(q0, v, 0.2, tau), q0);
  const c = angleBetween(qExtrapolate(q0, v, 10, tau), q0);
  assert.ok(a < b && b < c, "keeps moving in the same direction");
  // total travel can never exceed speed * tau, so a fast exit cannot throw the arm away
  assert.ok(c <= v.speed * tau + 1e-6, `bounded, got ${c}`);
  assert.ok(Math.abs(c - angleBetween(qExtrapolate(q0, v, 60, tau), q0)) < 1e-6, "comes to a stop");
});

test("no velocity means the pose simply stays put", () => {
  const q0 = axisAngle(1, 0, 0, 0.3);
  assert.ok(angleBetween(qExtrapolate(q0, null, 0.3, 0.2), q0) < 1e-9);
});

test("the cross-fade curve is flat at both ends", () => {
  assert.equal(smoothstep(0), 0);
  assert.equal(smoothstep(1), 1);
  assert.equal(smoothstep(-5), 0);
  assert.equal(smoothstep(9), 1);
  assert.ok(Math.abs(smoothstep(0.5) - 0.5) < 1e-9);
  assert.ok(smoothstep(0.02) < 0.02, "eases in");     // starts slowly
  assert.ok(smoothstep(0.98) > 0.98, "eases out");
});

test("smootherstep has zero velocity and zero acceleration at both ends", () => {
  assert.equal(smootherstep(0), 0);
  assert.equal(smootherstep(1), 1);
  assert.equal(smootherstep(-1), 0);
  assert.equal(smootherstep(2), 1);
  assert.ok(Math.abs(smootherstep(0.5) - 0.5) < 1e-9);
  // Near 0, quintic grows as O(x^3), strictly gentler than cubic smoothstep's O(x^2)
  assert.ok(smootherstep(0.05) < smoothstep(0.05) * 0.2);
  assert.ok(1 - smootherstep(0.95) < (1 - smoothstep(0.95)) * 0.2);
});

test("idleMotion stays subtle and bounded, varies blinks, and turns off under reducedMotion", () => {
  let maxSpine = 0, maxHeadY = 0, maxHeadZ = 0, blinkPeaks = 0, wasBlink = false;
  for (let t = 0; t < 24; t += 0.04) {
    const m = idleMotion(t);
    maxSpine = Math.max(maxSpine, Math.abs(m.spineX));
    maxHeadY = Math.max(maxHeadY, Math.abs(m.headY));
    maxHeadZ = Math.max(maxHeadZ, Math.abs(m.headZ));
    assert.ok(m.blink >= 0 && m.blink <= 1);
    const inBlink = m.blink > 0.5;
    if (inBlink && !wasBlink) blinkPeaks++;
    wasBlink = inBlink;
  }
  assert.ok(maxSpine > 0.01 && maxSpine < 0.03);
  assert.ok(maxHeadY > 0.02 && maxHeadY < 0.05);
  assert.ok(maxHeadZ > 0.01 && maxHeadZ < 0.03);
  assert.ok(blinkPeaks >= 5 && blinkPeaks <= 8, `expected natural blink rate over 24s, got ${blinkPeaks}`);
  assert.deepEqual(idleMotion(3.2, { reducedMotion: true }), { spineX: 0, chestX: 0, shoulderZ: 0, headY: 0, headZ: 0, blink: 0 });
  assert.equal(idleBlink(0), 0);
});

test("transitionNeed accounts for large handshape flips even when wrists are close", () => {
  const flat = Array.from({ length: 63 }, (_, i) => (i % 3 === 1 ? 0.5 : 0));
  const flipped = Array.from({ length: 63 }, (_, i) => (i % 3 === 1 ? -0.5 : 0));
  const A = { a: { Right: { t: [0, 0, 0] } }, h: { Right: flat } };
  const B = { a: { Right: { t: [0, 0.02, 0] } }, h: { Right: flipped } };
  assert.ok(transitionNeed(A, B) > 0.3, `expected handshape flip to raise transitionNeed, got ${transitionNeed(A, B)}`);
});

test("travel distance is the furthest either hand has to move", () => {
  const A = { Right: { t: [0, 0, 0] }, Left: { t: [0, 0, 0] } };
  const B = { Right: { t: [0.1, 0, 0] }, Left: { t: [0, 0.5, 0] } };
  assert.ok(Math.abs(travelDistance(A, B) - 0.5) < 1e-9);
  assert.ok(Math.abs(travelDistance(A, A)) < 1e-9);
});

test("travel distance is unknown when there is nothing to compare with", () => {
  assert.equal(travelDistance(null, { Right: { t: [0, 0, 0] } }), null);
  assert.equal(travelDistance({ Right: { t: [0, 0, 0] } }, null), null);
  // a side present on one frame only is skipped rather than guessed
  assert.equal(travelDistance({ Right: { t: [0, 0, 0] } }, { Left: { t: [9, 9, 9] } }), 0);
});

// ---------------------------------------------------------------------------------------
// A simulation of the transition loop in avatar.js tick(), on one bone. This is the test
// that matters: it shows the hand leaves the old sign with its own momentum and arrives at
// the new one without a jump, and it measures the worst frame-to-frame jump so the
// improvement over a plain cross-fade is a number and not an opinion.
// ---------------------------------------------------------------------------------------
const simulate = ({ inertialize, dur = 0.3, fps = 60, frames = 60, easeBase = 0.00005 }) => {
  const src = axisAngle(0, 1, 0, -0.9);          // where the previous sign ended
  const dst = axisAngle(0, 1, 0, 0.8);           // first pose of the next sign
  const moving = { axis: new THREE.Vector3(0, 1, 0), speed: 2.5 }; // ... and it was still moving
  const dt = 1 / fps;
  const node = src.clone();
  let prev = qExtrapolate(src, moving, -dt, dur * 0.45); // one frame of history, so there is a velocity
  const out = [], steps = [];
  const v = qVelocity(prev, node, dt);
  let t = 0;
  for (let f = 0; f < frames; f++) {
    const before = node.clone();
    const ease = 1 - Math.pow(easeBase, dt);
    node.slerp(dst, ease);                                     // the normal target following
    if (inertialize && t < dur) {
      node.slerp(qExtrapolate(src, v, t, dur * 0.45), 1 - smoothstep(t / dur));
    }
    t += dt;
    out.push(node.clone());
    steps.push(angleBetween(before, node) / dt);               // rad/s actually travelled
  }
  return { src, dst, out, steps, peak: Math.max(...steps) };
};

test("the hand leaves the previous sign exactly where it was, and still moving", () => {
  const s = simulate({ inertialize: true });
  assert.ok(angleBetween(s.out[0], s.src) < 0.08, `starts at the old pose (${angleBetween(s.out[0], s.src)})`);
  // ... and by the next frame it is travelling, not restarting from a standstill.
  // (Frame 0 is the old pose exactly - that is the point of an inertialized transition.)
  assert.ok(s.steps[1] > 0.5, `carries momentum (${s.steps[1]} rad/s)`);
});

test("the hand arrives fully at the next sign", () => {
  const s = simulate({ inertialize: true });
  assert.ok(angleBetween(s.out[s.out.length - 1], s.dst) < 1e-3, "settles on the new pose");
});

test("no frame in the transition jumps", () => {
  const s = simulate({ inertialize: true });
  for (let i = 1; i < s.steps.length; i++) {
    assert.ok(s.steps[i] < 12, `frame ${i} moved ${s.steps[i].toFixed(2)} rad/s`);
  }
});

test("inertialized transitions are gentler than the plain cross-fade they replace", () => {
  const before = simulate({ inertialize: false }).peak;
  const after = simulate({ inertialize: true }).peak;
  // The old behaviour starts the transition at full speed and decelerates - the opposite of
  // how a hand moves. Printed so the improvement can be quoted.
  console.log(`  peak joint speed: cross-fade ${before.toFixed(2)} rad/s -> inertialized ${after.toFixed(2)} rad/s`);
  assert.ok(after < before * 0.7, `expected a clearly smoother peak (${after} vs ${before})`);
});

test("a transition with no history still works and does not jump", () => {
  // first sign of a session: no previous frame, so no velocity at all
  const dst = axisAngle(0, 1, 0, 0.8), src = axisAngle(0, 1, 0, 0);
  const node = src.clone();
  const dur = 0.34, dt = 1 / 60;
  let t = 0, peak = 0;
  for (let f = 0; f < 60; f++) {
    const before = node.clone();
    node.slerp(dst, 1 - Math.pow(0.00005, dt));
    if (t < dur) node.slerp(qExtrapolate(src, null, t, dur * 0.45), 1 - smoothstep(t / dur));
    t += dt;
    peak = Math.max(peak, angleBetween(before, node) / dt);
  }
  assert.ok(angleBetween(node, dst) < 1e-3, "still arrives");
  assert.ok(peak < 12, `still smooth (${peak})`);
});

// ---------------------------------------------------------------------------------------
// Clips imported from SMPL-X store joint rotations instead of wrist targets. The transition
// machinery has to measure a journey either way.
// ---------------------------------------------------------------------------------------
import { quatAngle, mixQuat, transitionNeed } from "../motion.js";

const q4 = (x, y, z, a) => { const q = axisAngle(x, y, z, a); return [q.x, q.y, q.z, q.w]; };

test("the angle between two rotations", () => {
  assert.ok(Math.abs(quatAngle(q4(0, 1, 0, 0), q4(0, 1, 0, 0))) < 1e-7, "same pose, no angle");
  assert.ok(Math.abs(quatAngle(q4(0, 1, 0, 0), q4(0, 1, 0, 1.0)) - 1.0) < 1e-6);
  // q and -q are the same orientation and must measure as zero apart
  const a = q4(1, 0, 0, 0.8);
  assert.ok(quatAngle(a, a.map((v) => -v)) < 1e-6, "double cover handled");
});

test("interpolating two rotations stays on the unit sphere and ends where asked", () => {
  const a = q4(0, 1, 0, 0), b = q4(0, 1, 0, 1.2);
  for (const w of [0, 0.25, 0.5, 0.75, 1]) {
    const m = mixQuat(a, b, w);
    assert.ok(Math.abs(Math.hypot(...m) - 1) < 1e-9, `unit at w=${w}`);
  }
  assert.ok(quatAngle(mixQuat(a, b, 0), a) < 1e-6);
  assert.ok(quatAngle(mixQuat(a, b, 1), b) < 1e-6);
  // halfway really is in between
  const half = mixQuat(a, b, 0.5);
  assert.ok(Math.abs(quatAngle(half, a) - quatAngle(half, b)) < 1e-6);
});

test("interpolation takes the short way round", () => {
  const a = q4(0, 1, 0, 0.2);
  const b = a.map((v) => -v); // the same orientation written the other way
  assert.ok(quatAngle(mixQuat(a, b, 0.5), a) < 1e-6, "must not swing the long way");
});

test("transition length is measured from wrist targets when a clip has them", () => {
  const A = { a: { Right: { t: [0, 0, 0] } } };
  const B = { a: { Right: { t: [0, 0.5, 0] } } };
  assert.ok(Math.abs(transitionNeed(A, B) - 0.5) < 1e-9);
});

test("... and from the arm rotations when it does not", () => {
  const still = { q: { rightUpperArm: q4(0, 1, 0, 0), rightLowerArm: q4(0, 1, 0, 0) } };
  const moved = { q: { rightUpperArm: q4(0, 1, 0, 1.0), rightLowerArm: q4(0, 1, 0, 0) } };
  assert.ok(Math.abs(transitionNeed(still, still)) < 1e-6, "no journey to the same pose");
  const d = transitionNeed(still, moved);
  assert.ok(d > 0.4 && d <= 1, `a real journey, got ${d}`);
});

test("an unknown pose format asks for no particular transition length", () => {
  assert.equal(transitionNeed(null, { q: {} }), null);
  assert.equal(transitionNeed({ foo: 1 }, { bar: 2 }), null);
});

// ---------------------------------------------------------------------------------------
// Regression: the head used to spin. The first version of the non-manual markers multiplied
// the offset into the bone every frame; because a bone is only EASED toward its target and
// never rewritten, a steady marker piled rotation on rotation and the head went right round.
// These tests pin down that the offset is now an absolute angle with a ceiling.
// ---------------------------------------------------------------------------------------
import { headAngle, HEAD_LIMIT, HEAD_MOVES } from "../motion.js";

test("a head marker never exceeds its ceiling, however long it is held", () => {
  for (const [name, move] of Object.entries(HEAD_MOVES)) {
    let worst = 0;
    for (let t = 0; t < 60; t += 1 / 120) worst = Math.max(worst, Math.abs(headAngle(move, t, 1)));
    assert.ok(worst <= HEAD_LIMIT + 1e-12, `${name} reached ${worst}`);
    assert.ok(worst < 0.3, `${name} should stay gentle, got ${worst}`);
  }
});

test("holding a steady marker does not build up over time", () => {
  const tilt = HEAD_MOVES.tilt;                       // hz 0: a constant lean
  const a = headAngle(tilt, 0.1, 1), b = headAngle(tilt, 25, 1);
  assert.ok(Math.abs(a - b) < 1e-12, "the same lean after 25 seconds as after 0.1");
});

test("a shake really oscillates and comes back through zero", () => {
  const shake = HEAD_MOVES.shake;
  const vals = [];
  for (let t = 0; t < 2; t += 1 / 60) vals.push(headAngle(shake, t, 1));
  assert.ok(Math.max(...vals) > 0.05 && Math.min(...vals) < -0.05, "moves both ways");
});

test("no marker means no offset at all", () => {
  assert.equal(headAngle(null, 3, 1), 0);
  assert.equal(headAngle(HEAD_MOVES.tilt, 3, 0), 0);
});

test("the old accumulating approach really would have spun the head", () => {
  // Kept as a demonstration of the bug, so nobody reintroduces it: applying the offset on top
  // of the previous frame's result for one second of a steady lean.
  let accumulated = 0;
  const share = 0.6;
  for (let f = 0; f < 60; f++) accumulated += HEAD_MOVES.tilt.amp * share;
  assert.ok(accumulated > Math.PI, `would have passed half a turn: ${accumulated.toFixed(2)} rad`);
  // the absolute version, over the same second
  let worst = 0;
  for (let f = 0; f < 60; f++) worst = Math.max(worst, Math.abs(headAngle(HEAD_MOVES.tilt, f / 60, 1) * share));
  assert.ok(worst < 0.1, `stays put: ${worst.toFixed(3)} rad`);
});

// ---- physical plausibility --------------------------------------------------------------
import { limitFinger, pushOutOfSection, profileAt, FINGER_LIMITS } from "../motion.js";

const swingTwist = (q) => {
  const tw = 2 * Math.atan2(q.x, q.w);
  return tw;
};

test("a normal finger curl passes through untouched", () => {
  const q = axisAngle(0, 0, 1, -0.9); // left index curling 0.9 rad into the palm
  const out = limitFinger(q, "leftIndexProximal");
  assert.ok(angleBetween(q, out) < 1e-6);
  const r = axisAngle(0, 0, 1, 0.9); // the right hand curls the other way round Z
  assert.ok(angleBetween(r, limitFinger(r, "rightIndexProximal")) < 1e-6);
});

test("a finger cannot bend far backwards", () => {
  const q = axisAngle(0, 0, 1, 1.2); // left index bent 1.2 rad backwards
  const out = limitFinger(q, "leftIndexProximal");
  const back = 2 * Math.atan2(Math.hypot(out.y, out.z), out.w);
  assert.ok(back <= FINGER_LIMITS.Proximal.back + 1e-6, `backwards ${back}`);
});

test("a deeply curled finger that wrapped past pi stays curled instead of snapping flat", () => {
  // Right hand curls +Z; a monocular deep curl wrapped across +-PI lands near -2.6 rad
  const qR = axisAngle(0, 0, 1, -2.6);
  const outR = limitFinger(qR, "rightMiddleIntermediate");
  const angR = 2 * Math.atan2(outR.z, outR.w);
  assert.ok(angR > FINGER_LIMITS.Intermediate.flex - 0.05, `expected curled right finger, got ${angR}`);
  // Left hand curls -Z; wrapped deep curl lands near +2.6 rad
  const qL = axisAngle(0, 0, 1, 2.6);
  const outL = limitFinger(qL, "leftIndexIntermediate");
  const angL = 2 * Math.atan2(outL.z, outL.w);
  assert.ok(angL < -(FINGER_LIMITS.Intermediate.flex - 0.05), `expected curled left finger, got ${angL}`);
});

test("twist about the finger itself is mostly removed", () => {
  const q = axisAngle(1, 0, 0, 0.8);
  const out = limitFinger(q, "rightMiddleIntermediate");
  assert.ok(Math.abs(swingTwist(out)) <= FINGER_LIMITS.Intermediate.twist + 1e-6);
});

test("sideways spread is limited, the curl is kept", () => {
  const q = axisAngle(0, 0, 1, -1.0).multiply(axisAngle(0, 1, 0, 0.9));
  const out = limitFinger(q, "leftRingProximal");
  // the fingertip direction still points mostly down into the palm
  const tip = new THREE.Vector3(1, 0, 0).applyQuaternion(out);
  assert.ok(tip.y < -0.5, `tip ${tip.toArray()}`);
  assert.ok(Math.abs(tip.z) < Math.sin(FINGER_LIMITS.Proximal.spread) + 0.05, `spread ${tip.z}`);
});

test("the thumb only has its total turn limited", () => {
  const q = axisAngle(0, 1, 0, 2.5);
  const out = limitFinger(q, "leftThumbProximal");
  assert.ok(2 * Math.acos(Math.min(1, Math.abs(out.w))) <= 1.7 + 1e-6);
  assert.equal(limitFinger(q, "leftUpperArm"), q); // not a finger: untouched
});

test("a hand inside the chest is pushed to the surface, one outside is left alone", () => {
  assert.equal(pushOutOfSection(0, 0.5, 0.2, 0.15, 0.12), null); // well in front of the chest
  const p = pushOutOfSection(0.05, 0.05, 0.2, 0.15, 0.12, 0.01);
  assert.ok(p);
  const k = Math.hypot(p[0] / 0.21, p[1] / 0.16);
  assert.ok(Math.abs(k - 1) < 1e-9, `on the surface: ${k}`);
  assert.ok(p[1] > 0.05 && p[0] > 0.05 - 1e-9, "pushed outwards, not across");
  assert.deepEqual(pushOutOfSection(0, 0, 0.2, 0.15, 0.12, 0), [0, 0.15]);
});

test("profile lookup interpolates between measured heights", () => {
  const prof = [{ y: 0, W: 1, F: 1, B: 1 }, { y: 1, W: 3, F: 2, B: 1 }];
  assert.equal(profileAt(prof, 0.5).W, 2);
  assert.equal(profileAt(prof, -1).W, 1);
  assert.equal(profileAt(prof, 9).W, 3);
});

import { limitJoint, SHOULDER_MAX } from "../motion.js";
test("a shrugged collar bone is brought back to a small turn, same direction", () => {
  const q = axisAngle(0, 0, 1, 0.6);
  const out = limitJoint(q, "leftShoulder");
  assert.ok(Math.abs(angleBetween(new THREE.Quaternion(), out) - SHOULDER_MAX) < 1e-6);
  assert.ok(out.z > 0);
  const small = axisAngle(1, 0, 0, 0.1);
  assert.ok(angleBetween(small, limitJoint(small, "rightShoulder")) < 1e-9);
});

import { exitSection, shapeChange } from "../motion.js";
test("a hand inside the chest leaves forwards or sideways - never backwards", () => {
  const W = 0.2, F = 0.15, B = 0.12;
  const front = exitSection(0.02, 0.05, W, F, B, 0);
  assert.equal(front[0], 0.02); assert.ok(front[1] > 0.14);              // near the middle: straight forwards
  const back = exitSection(0.03, -0.08, W, F, B, 0);                      // behind the spine line, near the middle
  assert.ok(back[1] > 0 || Math.abs(back[0]) > 0.03, "not pushed out through the back");
  assert.ok(back[1] >= -0.08, "never further back than it was");
  const side = exitSection(0.19, -0.02, W, F, B, 0);                      // at the edge: out through the side
  assert.ok(Math.abs(side[0]) >= 0.19 && side[1] === -0.02);
  assert.equal(exitSection(0.5, 0.5, W, F, B, 0), null);
});

test("shapeChange tells a big letter change from a small one", () => {
  const h = (f) => ({ h: { Right: Array.from({ length: 63 }, (_, i) => (i % 3 === 1 ? f : 0.1)) },
                      a: { Right: { t: [0, 0, 0.6] } } });
  assert.equal(shapeChange(h(1), h(1)), 0);                       // the same letter twice: no glide needed
  assert.ok(shapeChange(h(1), h(1.1)) < 0.2);                     // a small change
  assert.ok(shapeChange(h(1), h(-1)) > 1);                        // the hand turned over
  const moved = { h: h(1).h, a: { Right: { t: [0, 0.5, 0.6] } } };
  assert.ok(shapeChange(h(1), moved) > 0.5);                      // same shape, somewhere else
  assert.equal(shapeChange(null, h(1)), 0);
});

test("shapeChange counts the elbow, not only the wrist", () => {
  // Γ, Λ, Π and Τ are drawn by the forearm: the elbow lifts to make the letter's level top bar while
  // the wrist barely moves. Measured on the wrist alone, those letters got the short glide of a letter
  // that hardly moves, and the forearm whipped round to catch up.
  const frame = (e) => ({ h: { Right: Array.from({ length: 63 }, (_, i) => (i % 3 === 1 ? 1 : 0.1)) },
                          a: { Right: { t: [-0.25, 0.1, 0.6], e } } });
  const still = shapeChange(frame([-0.5, -0.25, 0.4]), frame([-0.52, -0.24, 0.41]));
  const lifted = shapeChange(frame([-0.5, -0.25, 0.4]), frame([-0.65, 0.13, 0.48]));
  assert.ok(still < 0.1, `elbow barely moved: ${still}`);
  assert.ok(lifted > 0.55, `elbow swung right through: ${lifted}`);
  assert.ok(lifted > still * 5, "a swinging forearm must ask for a much longer glide");
});

// ---- hands and arms that must not pass through each other ----------------------------
import { closestOnSegment, closestOnSegments, separate } from "../motion.js";
const V = (x, y, z) => new THREE.Vector3(x, y, z);

test("closest point on a segment stays inside it", () => {
  const a = V(0, 0, 0), b = V(1, 0, 0);
  assert.equal(closestOnSegment(V(0.5, 1, 0), a, b).q.x, 0.5);
  assert.equal(closestOnSegment(V(-5, 1, 0), a, b).t, 0);     // before the start
  assert.equal(closestOnSegment(V(9, 1, 0), a, b).t, 1);      // past the end
});

test("closest distance between two crossing segments", () => {
  const r = closestOnSegments(V(-1, 0, 0), V(1, 0, 0), V(0, 0.2, -1), V(0, 0.2, 1));
  assert.ok(Math.abs(r.d - 0.2) < 1e-6, `got ${r.d}`);
  const par = closestOnSegments(V(0, 0, 0), V(1, 0, 0), V(0, 0.5, 0), V(1, 0.5, 0));
  assert.ok(Math.abs(par.d - 0.5) < 1e-6);
});

test("a fingertip inside the other forearm is pushed out to its surface, not further", () => {
  const a = V(0, 0, 0), b = V(0, 0, 1);               // forearm along z
  const tip = V(0.02, 0, 0.5);                        // 2 cm from the axis, inside a 5 cm arm
  const push = separate(tip, a, b, 0.05);
  assert.ok(push, "should be pushed");
  const after = tip.clone().add(push);
  assert.ok(Math.abs(after.length() - 0.05) < 1e-9 || Math.abs(after.x - 0.05) < 1e-9, `x=${after.x}`);
  assert.equal(separate(after, a, b, 0.05), null);    // once it touches, it is left alone
});

test("a hand that is already clear is never pushed apart", () => {
  assert.equal(separate(V(0.3, 0, 0.5), V(0, 0, 0), V(0, 0, 1), 0.05), null);
});

// ---- SA9: smooth inter-sign transitions for large (>1.2 sw) wrist jumps ----------------
import { transitionDuration, transitionWristArc, TRANSITION_MAX_SPEED } from "../motion.js";

test("transitionDuration keeps short transitions brisk and caps peak speed on large >1.2 sw jumps", () => {
  assert.equal(transitionDuration(null), 0.34);
  assert.ok(transitionDuration(0.2) < 0.25, "short jump stays fast");
  for (const d of [1.2, 1.4, 1.6]) {
    const dur = transitionDuration(d);
    const peakSpeed = (1.875 * d) / dur;
    assert.ok(dur <= 0.68, `bounded duration for d=${d}: ${dur}`);
    assert.ok(peakSpeed <= TRANSITION_MAX_SPEED + 1.3, `peak speed moderated for d=${d}: ${peakSpeed.toFixed(2)}`);
    assert.ok(dur > 0.52, `large jump d=${d} gets more than the old 0.52s cap (${dur.toFixed(3)})`);
  }
});

test("transitionWristArc matches endpoints exactly and bows forward on large >0.8 sw jumps", () => {
  const from = { a: { Right: { t: [-0.5, -1.0, 0.2], e: [-0.6, -0.5, 0.1], l: 1.5 } } };
  const to = { a: { Right: { t: [0.5, 0.2, 0.2], e: [0.2, -0.3, 0.2], l: 1.5 } } };
  const f0 = transitionWristArc(from, to, 0);
  const fHalf = transitionWristArc(from, to, 0.5);
  const f1 = transitionWristArc(from, to, 1);
  assert.deepEqual(f0.a.Right.t.map((v) => +v.toFixed(4)), [-0.5, -1.0, 0.2]);
  assert.deepEqual(f1.a.Right.t.map((v) => +v.toFixed(4)), [0.5, 0.2, 0.2]);
  assert.ok(fHalf.a.Right.t[2] > 0.25, `large jump bows forward in +Z to clear chest, got z=${fHalf.a.Right.t[2]}`);
  // Small jumps (<0.8 sw) do not add artificial bow
  const near = { a: { Right: { t: [-0.3, -0.8, 0.2] } } };
  const fNear = transitionWristArc(from, near, 0.5);
  assert.ok(Math.abs(fNear.a.Right.t[2] - 0.2) < 1e-6);
});

test("SA10 wrist: human ranges, separately for bending and sideways", async () => {
  const THREE = await import("three");
  const { clampWristDir, WRIST_LIMITS } = await import("../motion.js");
  const F = new THREE.Vector3(1, 0, 0), N = new THREE.Vector3(0, 1, 0);
  const dir = (bendDeg, sideDeg) => new THREE.Vector3(1, Math.tan(bendDeg * Math.PI / 180), Math.tan(sideDeg * Math.PI / 180)).normalize();
  const ang = (H) => ({ bend: Math.atan2(H.y, H.x) * 180 / Math.PI, side: Math.atan2(H.z, H.x) * 180 / Math.PI });
  // inside the range: untouched
  const ok = dir(40, 15);
  assert.ok(clampWristDir(F, ok, N).distanceTo(ok) < 1e-9);
  // 75 deg sideways (the old cap allowed it): limited to ~26 deg, bending kept
  const a = ang(clampWristDir(F, dir(10, 75), N));
  assert.ok(Math.abs(a.side - WRIST_LIMITS.side * 180 / Math.PI) < 0.5, JSON.stringify(a));
  assert.ok(Math.abs(a.bend - 10) < 1, JSON.stringify(a));
  // folded back past 90 deg: brought to the bend limit, never left behind the forearm
  const H = new THREE.Vector3(-0.2, 1, 0).normalize();
  const c = clampWristDir(F, H, N);
  assert.ok(c.x > 0 && Math.abs(ang(c).bend - WRIST_LIMITS.bend * 180 / Math.PI) < 0.5, JSON.stringify(ang(c)));
  // symmetric for the other hand (palm normal flipped)
  const d = ang(clampWristDir(F, dir(-80, 0), N.clone().negate()));
  assert.ok(Math.abs(Math.abs(d.bend) - WRIST_LIMITS.bend * 180 / Math.PI) < 0.5, JSON.stringify(d));
});
