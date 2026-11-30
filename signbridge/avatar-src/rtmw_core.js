// RTMW whole-body keypoints (OpenMMLab RTMW, Apache-2.0): the maths, with no model and no browser in it,
// so every step can be unit-tested in plain Node (tests/rtmw.test.mjs). rtmw.js runs the network.
//
// RTMW is a "top-down" model: it is shown one person, cropped and scaled to 288x384, and returns 133 points:
//   0-16 body (COCO order), 17-22 feet, 23-90 face, 91-111 LEFT hand, 112-132 RIGHT hand.
// The two hands come out already labelled as the person's left and right hand, because the model sees the
// whole body. That is the point of using it: MediaPipe's hand model sees one hand at a time and cannot know
// whose hand it is, so until now we guessed from which wrist each hand was nearest - and when the hands
// cross (constantly, in signing) the guess flips and the avatar swaps hands for a few frames.
//
// Pre- and post-processing follow rtmlib (Apache-2.0) exactly: bbox padded by 1.25, widened to the model's
// 3:4 aspect, SimCC argmax / 2, mapped back to the image; score = mean of the x and y peaks.

export const INPUT_W = 288, INPUT_H = 384;
export const SPLIT = 2; // SimCC bins per pixel
export const K = 133;
export const LEFT_HAND = 91, RIGHT_HAND = 112;
export const BODY = { lShoulder: 5, rShoulder: 6, lElbow: 7, rElbow: 8, lWrist: 9, rWrist: 10 };

/** xyxy box (pixels) -> the crop the model wants: { cx, cy, w, h } with w/h = 288/384. */
export function cropOf([x1, y1, x2, y2], padding = 1.25) {
  let w = (x2 - x1) * padding, h = (y2 - y1) * padding;
  const aspect = INPUT_W / INPUT_H;
  if (w > h * aspect) h = w / aspect; else w = h * aspect;
  return { cx: (x1 + x2) / 2, cy: (y1 + y2) / 2, w, h };
}

/** Person box from MediaPipe pose landmarks (normalized), in pixels; the whole frame if there is no pose. */
export function personBox(pose, W, H) {
  if (!pose || !pose.length) return [0, 0, W, H];
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, n = 0;
  for (let i = 0; i < Math.min(pose.length, 25); i++) { // head, arms, hands, hips (legs are often out of shot)
    const p = pose[i];
    if (!p || (p.visibility !== undefined && p.visibility < 0.3)) continue;
    x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x); y1 = Math.max(y1, p.y); n++;
  }
  if (n < 4) return [0, 0, W, H];
  // landmarks sit on joints, not on the skin: grow the box so fingertips and the top of the head are inside
  const mw = (x1 - x0) * 0.25, mh = (y1 - y0) * 0.2;
  return [Math.max(0, (x0 - mw) * W), Math.max(0, (y0 - mh) * H), Math.min(W, (x1 + mw) * W), Math.min(H, (y1 + mh) * H)];
}

/** SimCC outputs -> 133 points in image pixels plus a score each. */
export function decode(sx, sy, crop, nx = INPUT_W * SPLIT, ny = INPUT_H * SPLIT, k = K) {
  const pts = new Array(k), scores = new Float32Array(k);
  for (let j = 0; j < k; j++) {
    let bx = 0, vx = -Infinity, by = 0, vy = -Infinity;
    const ox = j * nx, oy = j * ny;
    for (let i = 0; i < nx; i++) { const v = sx[ox + i]; if (v > vx) { vx = v; bx = i; } }
    for (let i = 0; i < ny; i++) { const v = sy[oy + i]; if (v > vy) { vy = v; by = i; } }
    const u = bx / SPLIT, w = by / SPLIT; // pixels inside the 288x384 input
    pts[j] = [crop.cx - crop.w / 2 + (u / INPUT_W) * crop.w, crop.cy - crop.h / 2 + (w / INPUT_H) * crop.h];
    scores[j] = 0.5 * (vx + vy);
  }
  return { pts, scores };
}

// RTMW3D-x (OpenMMLab RTMPose3D, Apache-2.0) has a third SimCC output: each point's depth, as bins over a fixed
// range centred on the body (rtmlib / rtmlib-ts decode it the same way). Only used for the depth-sign experiment.
export const Z_RANGE = 2.1744869;

/** Third SimCC output -> one depth per point (model units, roughly metres; larger = further from the camera). */
export function decodeZ(sz, nz, k = K, zRange = Z_RANGE) {
  const z = new Float32Array(k);
  for (let j = 0; j < k; j++) {
    let b = 0, v = -Infinity;
    const o = j * nz;
    for (let i = 0; i < nz; i++) { const x = sz[o + i]; if (x > v) { v = x; b = i; } }
    z[j] = (b / nz) * zRange - zRange / 2;
  }
  return z;
}

/** One hand (21 points, MediaPipe order - COCO-WholeBody uses the same order) as normalized {x, y}. */
export function handOf(res, start, W, H) {
  const lm = [];
  let s = 0;
  for (let i = 0; i < 21; i++) {
    const [x, y] = res.pts[start + i];
    lm.push({ x: x / W, y: y / H });
    s += res.scores[start + i];
  }
  return { lm, score: s / 21 };
}

// mean distance between two 21-point hands (normalized coordinates)
const handDist = (a, b) => {
  let d = 0;
  for (let i = 0; i < 21; i++) d += Math.hypot(a[i].x - b[i].x, a[i].y - b[i].y);
  return d / 21;
};
const handSize = (h) => {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const p of h) { x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x); y1 = Math.max(y1, p.y); }
  return Math.hypot(x1 - x0, y1 - y0) || 1e-6;
};

export const MIN_HAND = 0.3; // RTMW mean hand score below this: do not trust that hand

/**
 * Decide whose hand each MediaPipe hand is, using RTMW's labelled hands. Compares the WHOLE hand (all 21
 * points), not just the wrist, so two crossed hands are still told apart by where their fingers are.
 * Returns { left, right } (the person's own sides; null when unknown) or null when RTMW cannot say -
 * the caller then falls back to the old wrist rule.
 */
export function matchHands(mpHands, rtmLeft, rtmRight) {
  const okL = rtmLeft && rtmLeft.score >= MIN_HAND, okR = rtmRight && rtmRight.score >= MIN_HAND;
  if (!mpHands.length || (!okL && !okR)) return null;
  const tol = (h) => 0.6 * handSize(h); // farther than this from both RTMW hands: RTMW did not see this one
  const cost = (h, r, ok) => (ok ? handDist(h, r.lm) : Infinity);
  if (mpHands.length === 1) {
    const h = mpHands[0];
    const dl = cost(h, rtmLeft, okL), dr = cost(h, rtmRight, okR);
    if (Math.min(dl, dr) > tol(h)) return null;
    return dl <= dr ? { left: h, right: null } : { left: null, right: h };
  }
  const [a, b] = mpHands;
  const same = cost(a, rtmLeft, okL) + cost(b, rtmRight, okR); // a = left, b = right
  const swap = cost(a, rtmRight, okR) + cost(b, rtmLeft, okL);
  if (!isFinite(same) && !isFinite(swap)) {
    // only one RTMW hand is trustworthy: give it the closer MediaPipe hand, the other gets the other side
    const r = okL ? rtmLeft : rtmRight;
    const [near, far] = handDist(a, r.lm) <= handDist(b, r.lm) ? [a, b] : [b, a];
    if (handDist(near, r.lm) > tol(near)) return null;
    return okL ? { left: near, right: far } : { left: far, right: near };
  }
  const best = same <= swap ? { left: a, right: b } : { left: b, right: a };
  if (Math.min(same, swap) / 2 > Math.max(tol(a), tol(b))) return null;
  return best;
}

/**
 * Sharpen a MediaPipe hand with RTMW's x/y (RTMW is trained on far more hand data at a higher resolution;
 * MediaPipe keeps the depth, which RTMW does not give). Disagreeing hands are left alone.
 */
export function fuseHand(mp, r, weight = 0.6) {
  if (mp.wilor) return mp; // a WiLoR hand is one rigid 3D model: nudging its x/y would bend it out of shape
  if (!r || r.score < MIN_HAND) return mp;
  if (handDist(mp, r.lm) > 0.35 * handSize(mp)) return mp;
  const w = r.score >= 0.6 ? weight : weight * 0.5;
  return mp.map((p, i) => ({ x: w * r.lm[i].x + (1 - w) * p.x, y: w * r.lm[i].y + (1 - w) * p.y, z: p.z || 0 }));
}

/**
 * MediaPipe lost a hand that RTMW still sees (typically: one hand passing in front of the other).
 * Rebuild it from RTMW's x/y and the depth profile the hand had a moment ago, so the avatar keeps that
 * hand instead of dropping it. Only bridges short gaps; a hand gone for long is really gone.
 */
export function fillHand(r, prev) {
  if (!r || r.score < 0.5 || !prev) return null;
  return r.lm.map((p, i) => ({ x: p.x, y: p.y, z: (prev[i].z || 0) - (prev[0].z || 0) }));
}

/** Pull a pose landmark's x/y towards RTMW's body point when RTMW is confident (z and visibility kept). */
export function fusePoint(p, q, score, w = 0.5) {
  if (!p || !q || score < 0.5) return p;
  return { ...p, x: w * q.x + (1 - w) * p.x, y: w * q.y + (1 - w) * p.y };
}

export const GAP = 6; // frames (~0.25 s at 25 fps) a lost hand may be bridged with RTMW

/**
 * One video frame: MediaPipe's hands and pose + RTMW's 133 points -> the hands and pose the rig gets.
 * leftHand/rightHand come in as the old wrist rule decided them (RIG sides). RTMW labels the person's own
 * sides; MediaPipe pose 15 is the person's left wrist and the rig takes its "Right" from there (frames are
 * mirrored), so person's left -> rig Right, exactly as assignHands does.
 * `mem` carries the last real sighting of each hand between frames; `stats` counts what RTMW changed.
 */
export function combine({ res, w, h, poseLm, mpHands, leftHand, rightHand, mem, stats }) {
  const L = handOf(res, LEFT_HAND, w, h), R = handOf(res, RIGHT_HAND, w, h);
  const m = matchHands(mpHands, L, R);
  const filled = { Left: false, Right: false };
  stats.rtmw++;
  if (m) {
    if ((m.left && m.left !== rightHand) || (m.right && m.right !== leftHand)) stats.swaps++;
    rightHand = m.left ? fuseHand(m.left, L) : null;
    leftHand = m.right ? fuseHand(m.right, R) : null;
  }
  if (m || !mpHands.length) {
    // a hand MediaPipe just lost but RTMW still sees: bridge it
    if (!rightHand && mem.Right && mem.Right.age < GAP) { rightHand = fillHand(L, mem.Right.lm); if (rightHand) { stats.filled++; filled.Right = true; } }
    if (!leftHand && mem.Left && mem.Left.age < GAP) { leftHand = fillHand(R, mem.Left.lm); if (leftHand) { stats.filled++; filled.Left = true; } }
  }
  if (poseLm) {
    // arms: shoulders, elbows and wrists a little sharper from the whole-body model
    poseLm = poseLm.slice();
    for (const [mpI, coco] of [[11, BODY.lShoulder], [12, BODY.rShoulder], [13, BODY.lElbow], [14, BODY.rElbow], [15, BODY.lWrist], [16, BODY.rWrist]]) {
      poseLm[mpI] = fusePoint(poseLm[mpI], { x: res.pts[coco][0] / w, y: res.pts[coco][1] / h }, res.scores[coco]);
    }
  }
  for (const [side, hand] of [["Right", rightHand], ["Left", leftHand]]) {
    // a bridged hand keeps the depth of the last REAL sighting and does not reset the clock
    if (hand && !filled[side]) mem[side] = { lm: hand, age: 0 };
    else if (mem[side]) mem[side].age++;
  }
  return { leftHand, rightHand, poseLm };
}

/**
 * RTMW's two labelled hands as box hints for WiLoR (pixels of the tracked picture). WiLoR's own detector
 * guesses left/right from a small crop; RTMW sees which arm the hand hangs on, so its label wins.
 * "right" is the side as it appears in the tracked picture, which is also how WiLoR labels hands.
 */
export function handHints(res, w, h) {
  const out = [];
  for (const [start, right] of [[LEFT_HAND, 0], [RIGHT_HAND, 1]]) {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, s = 0;
    for (let i = 0; i < 21; i++) {
      const [x, y] = res.pts[start + i];
      x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y);
      s += res.scores[start + i];
    }
    const score = s / 21;
    x0 = Math.max(0, x0); y0 = Math.max(0, y0); x1 = Math.min(w, x1); y1 = Math.min(h, y1);
    if (score < MIN_HAND || x1 - x0 < 8 || y1 - y0 < 8) continue;
    out.push({ box: [x0, y0, x1, y1].map((v) => Math.round(v)), right, score: Math.round(score * 100) / 100 });
  }
  return out;
}

/**
 * WiLoR hands arrive labelled left/right (as they appear in the tracked picture; the label already includes
 * RTMW's hint when there was one). Use the labels when they are unambiguous: appears-left -> rig Right, exactly
 * as in combine(). Two hands with the same label, or unlabelled hands: keep the fallback assignment.
 */
export function assignByLabel(hands, fallback) {
  if (!hands.length || !hands.every((h) => h.wilor) || hands.length > 2) return fallback;
  if (hands.length === 2 && hands[0].right === hands[1].right) return fallback;
  return { rightHand: hands.find((h) => !h.right) || null, leftHand: hands.find((h) => h.right) || null };
}
