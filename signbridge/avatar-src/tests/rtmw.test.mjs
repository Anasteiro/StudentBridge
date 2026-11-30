// RTMW whole-body post-processing and hand matching (no model needed). Run: node --test tests/rtmw.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { cropOf, decode, personBox, handOf, matchHands, fuseHand, fillHand, INPUT_W, INPUT_H, SPLIT, LEFT_HAND, RIGHT_HAND } from "../rtmw_core.js";

test("crop keeps the model's 3:4 shape and the 1.25 padding (as rtmlib)", () => {
  const c = cropOf([100, 100, 300, 300]); // square person box
  assert.equal(c.cx, 200); assert.equal(c.cy, 200);
  assert.equal(c.w, 250); assert.ok(Math.abs(c.h - 250 / 0.75) < 1e-9); // too wide for 3:4: made taller, never cropped
  assert.ok(Math.abs(c.w / c.h - INPUT_W / INPUT_H) < 1e-9);
  const wide = cropOf([0, 0, 400, 100]);
  assert.equal(wide.w, 500);
  assert.ok(Math.abs(wide.w / wide.h - 0.75) < 1e-9);
});

test("SimCC decoding lands each point where its peaks are, in image pixels", () => {
  const nx = INPUT_W * SPLIT, ny = INPUT_H * SPLIT, k = 2;
  const sx = new Float32Array(k * nx), sy = new Float32Array(k * ny);
  // point 0 at the centre of the input, point 1 at input pixel (72, 96)
  sx[0 * nx + INPUT_W] = 0.9; sy[0 * ny + INPUT_H] = 0.7;
  sx[1 * nx + 144] = 0.5; sy[1 * ny + 192] = 0.5;
  const crop = { cx: 500, cy: 400, w: 300, h: 400 };
  const r = decode(sx, sy, crop, nx, ny, k);
  assert.deepEqual(r.pts[0], [500, 400]);                    // centre maps to the crop centre
  assert.ok(Math.abs(r.pts[1][0] - (350 + 72 / 288 * 300)) < 1e-9);
  assert.ok(Math.abs(r.pts[1][1] - (200 + 96 / 384 * 400)) < 1e-9);
  assert.ok(Math.abs(r.scores[0] - 0.8) < 1e-6);             // score = mean of the two peaks
});

test("person box falls back to the whole frame without a body", () => {
  assert.deepEqual(personBox(null, 640, 480), [0, 0, 640, 480]);
  const pose = Array.from({ length: 25 }, (_, i) => ({ x: 0.4 + (i % 5) * 0.05, y: 0.3 + Math.floor(i / 5) * 0.08, visibility: 0.9 }));
  const b = personBox(pose, 1000, 1000);
  assert.ok(b[0] < 400 && b[2] > 600 && b[1] < 300 && b[3] > 620);
});

// a 21-point hand around (cx, cy): wrist plus fingers spread upwards
const hand = (cx, cy, s = 0.05) => Array.from({ length: 21 }, (_, i) => ({ x: cx + (i === 0 ? 0 : ((i - 1) % 5 - 2) * s * 0.3), y: cy - (i === 0 ? 0 : (1 + Math.floor((i - 1) / 5)) * s * 0.25), z: -0.01 * i }));
const rtm = (h, score = 0.8) => ({ lm: h.map(({ x, y }) => ({ x, y })), score });

test("two hands are matched by their whole shape - crossed wrists do not fool it", () => {
  const a = hand(0.3, 0.5), b = hand(0.7, 0.5);
  const m = matchHands([a, b], rtm(b), rtm(a)); // RTMW: person's left hand is b, right is a
  assert.equal(m.left, b);
  assert.equal(m.right, a);
});

test("a single hand goes to the RTMW hand it matches; nothing similar = no opinion", () => {
  const a = hand(0.3, 0.5), b = hand(0.7, 0.5);
  assert.deepEqual(matchHands([a], rtm(b), rtm(a)), { left: null, right: a });
  assert.equal(matchHands([hand(0.1, 0.1)], rtm(b), rtm(a)), null);
  assert.equal(matchHands([a], rtm(b, 0.1), rtm(a, 0.1)), null); // RTMW unsure about both
});

test("fusion pulls x/y towards RTMW and keeps MediaPipe's depth; far apart = untouched", () => {
  const mp = hand(0.5, 0.5);
  const near = rtm(hand(0.51, 0.5));
  const f = fuseHand(mp, near);
  assert.ok(f[0].x > 0.5 && f[0].x < 0.51);
  assert.equal(f[5].z, mp[5].z);
  assert.equal(fuseHand(mp, rtm(hand(0.9, 0.9))), mp);
});

test("a lost hand is rebuilt from RTMW's x/y with the depth profile it just had", () => {
  const prev = hand(0.5, 0.5);
  const now = rtm(hand(0.55, 0.5), 0.8);
  const h = fillHand(now, prev);
  assert.equal(h.length, 21);
  assert.equal(h[3].x, now.lm[3].x);
  assert.ok(Math.abs(h[3].z - (prev[3].z - prev[0].z)) < 1e-12);
  assert.equal(fillHand(rtm(hand(0.5, 0.5), 0.2), prev), null); // unsure: do not invent a hand
});

test("hand slices come from the right part of the 133 points", () => {
  const pts = Array.from({ length: 133 }, (_, i) => [i, 2 * i]);
  const res = { pts, scores: new Float32Array(133).fill(0.5) };
  const L = handOf(res, LEFT_HAND, 1, 1), R = handOf(res, RIGHT_HAND, 1, 1);
  assert.equal(L.lm[0].x, 91); assert.equal(R.lm[20].x, 132);
  assert.ok(Math.abs(L.score - 0.5) < 1e-6);
});

import { combine, GAP } from "../rtmw_core.js";

// RTMW result whose left hand (person's left) is `lh` and right hand is `rh`, in a 1x1 image
const fakeRes = (lh, rh, score = 0.8) => {
  const pts = Array.from({ length: 133 }, () => [0, 0]), scores = new Float32Array(133).fill(0.1);
  lh.forEach((p, i) => { pts[91 + i] = [p.x, p.y]; scores[91 + i] = score; });
  rh.forEach((p, i) => { pts[112 + i] = [p.x, p.y]; scores[112 + i] = score; });
  return { pts, scores };
};

test("crossed hands: the wrist rule gets them backwards, RTMW puts them right", () => {
  const a = hand(0.4, 0.5), b = hand(0.6, 0.5);
  const mem = { Left: null, Right: null }, stats = { rtmw: 0, swaps: 0, filled: 0 };
  // wrist rule said: a -> rig Right, b -> rig Left. RTMW: a is the person's RIGHT hand (-> rig Left).
  const out = combine({ res: fakeRes(b, a), w: 1, h: 1, poseLm: null, mpHands: [a, b], leftHand: b, rightHand: a, mem, stats });
  assert.ok(Math.abs(out.leftHand[0].x - a[0].x) < 1e-9);   // rig Left = person's right = a
  assert.ok(Math.abs(out.rightHand[0].x - b[0].x) < 1e-9);
  assert.equal(stats.swaps, 1);
});

test("a hand MediaPipe drops for a few frames is bridged, then let go", () => {
  const a = hand(0.4, 0.5), b = hand(0.6, 0.5);
  const mem = { Left: null, Right: null }, stats = { rtmw: 0, swaps: 0, filled: 0 };
  combine({ res: fakeRes(a, b), w: 1, h: 1, poseLm: null, mpHands: [a, b], leftHand: b, rightHand: a, mem, stats });
  let kept = 0;
  for (let f = 0; f < GAP + 4; f++) {
    // MediaPipe now only finds b; RTMW still sees both
    const o = combine({ res: fakeRes(a, b), w: 1, h: 1, poseLm: null, mpHands: [b], leftHand: b, rightHand: null, mem, stats });
    if (o.rightHand) kept++;
  }
  assert.equal(kept, GAP);            // bridged for GAP frames, not forever
  assert.equal(stats.filled, GAP);
});

import { handHints, fuseHand as fuse2 } from "../rtmw_core.js";
import { toHands } from "../wilor.js";

test("RTMW hands become box hints with the side as it appears; unsure hands give no hint", () => {
  const lh = hand(0.3, 0.5), rh = hand(0.7, 0.5);
  const res = fakeRes(lh, rh, 0.8);                     // coordinates double as pixels of a 1x1 picture...
  for (const p of res.pts) { p[0] *= 640; p[1] *= 480; } // ...so scale them to a real one
  const h = handHints(res, 640, 480);
  assert.equal(h.length, 2);
  assert.deepEqual(h.map((x) => x.right), [0, 1]);
  assert.ok(h[0].box[0] < 0.3 * 640 && h[0].box[2] > 0.3 * 640 && h[0].box[3] <= 480);
  assert.equal(handHints(fakeRes(lh, rh, 0.1), 640, 480).length, 0);
});

test("service JSON becomes tagged landmark arrays; broken hands are dropped", () => {
  const lm = Array.from({ length: 21 }, (_, i) => [0.5 + i * 0.001, 0.5, -0.001 * i]);
  const out = toHands({ hands: [{ right: 1, lm }, { right: 0, lm: lm.slice(0, 5) }, { right: 0, lm: lm.map((p) => [NaN, p[1], p[2]]) }] });
  assert.equal(out.length, 1);
  assert.equal(out[0].wilor, true);
  assert.equal(out[0].right, 1);
  assert.equal(out[0][20].z, -0.02);
  assert.deepEqual(toHands(null), []);
});

test("a WiLoR hand is never bent by 2D fusion", () => {
  const mp = hand(0.5, 0.5);
  mp.wilor = true;
  assert.equal(fuse2(mp, rtm(hand(0.51, 0.5))), mp);
});

import { assignByLabel } from "../rtmw_core.js";
test("WiLoR's side labels decide the rig side (appears-left -> rig Right); unclear cases keep the fallback", () => {
  const a = hand(0.3, 0.5), b = hand(0.7, 0.5);
  a.wilor = b.wilor = true; a.right = 0; b.right = 1;
  const fb = { leftHand: "x", rightHand: "y" };
  assert.deepEqual(assignByLabel([a, b], fb), { rightHand: a, leftHand: b });
  assert.deepEqual(assignByLabel([b], fb), { rightHand: null, leftHand: b });
  b.right = 0;
  assert.equal(assignByLabel([a, b], fb), fb);            // both called "left": do not guess
  assert.equal(assignByLabel([hand(0.5, 0.5)], fb), fb);  // a MediaPipe hand has no label
  assert.equal(assignByLabel([], fb), fb);
});

test("decodeZ: depth bin -> model units over the fixed range (RTMW3D)", async () => {
  const { decodeZ, Z_RANGE } = await import("../rtmw_core.js");
  const nz = 100, k = 2, sz = new Float32Array(k * nz);
  sz[0 * nz + 50] = 1;        // point 0: centre bin -> 0
  sz[1 * nz + 75] = 1;        // point 1: three quarters -> +range/4
  const z = decodeZ(sz, nz, k);
  assert.ok(Math.abs(z[0]) < 1e-6);
  assert.ok(Math.abs(z[1] - Z_RANGE / 4) < 1e-6);
});
