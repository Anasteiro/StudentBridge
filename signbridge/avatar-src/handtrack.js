// Better hand tracking on top of MediaPipe HandLandmarker (Apache-2.0).
// Why: MediaPipe finds the hand on a tiny 192x192 copy of the WHOLE frame, so a hand that is small in
// the picture (phone far away, hand low) is found badly. This wrapper
//   1. uses lower confidence thresholds (more hands found, fewer drop-outs),
//   2. re-runs detection on a zoomed crop around every small hand (much more accurate fingers),
//   3. looks again on a zoomed crop where the hand just was, when the full frame loses it,
//   4. smooths the landmarks over time (One Euro filter) so fingers stop jittering (live mode only).
import { HandLandmarker } from "@mediapipe/tasks-vision";
import { RtmHand } from "./rtmhand.js";

const MODEL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task";
const SMALL = 0.38; // a hand smaller than this fraction of the frame height gets a zoomed second look
const CROP_PX = 384;

const MIN_RTM = 0.3; // RTMPose mean keypoint score below this = do not trust it
const GOOD_RTM = 0.6;
export const trackerMode = () => { try { return localStorage.getItem("sb_tracker") || "fused"; } catch { return "fused"; } };

// Combines MediaPipe's hand (21 points with depth) with RTMPose's sharper x/y.
export function fuse(mp, r, mode) {
  if (!r || r.score < MIN_RTM || mode === "mediapipe") return mp;
  const withZ = (w) => mp.map((p, i) => ({ x: w * r.lm[i].x + (1 - w) * p.x, y: w * r.lm[i].y + (1 - w) * p.y, z: p.z || 0 }));
  if (mode === "rtm") return withZ(1);
  const b = boxOf(mp), diag = Math.hypot(b.x1 - b.x0, b.y1 - b.y0) || 1e-6;
  let d = 0;
  for (let i = 0; i < mp.length; i++) d += Math.hypot(mp[i].x - r.lm[i].x, mp[i].y - r.lm[i].y);
  d /= mp.length;
  if (d > 0.5 * diag) return r.score >= GOOD_RTM ? withZ(1) : mp; // they disagree a lot: only trust a confident RTMPose
  return withZ(0.65);
}

export async function createHandTracker(files, { numHands = 1, batch = false, onStatus, mode: forced } = {}) {
  const mk = async (mode, n) => {
    const opts = (delegate) => ({
      baseOptions: { modelAssetPath: MODEL, delegate },
      runningMode: mode,
      numHands: n,
      minHandDetectionConfidence: 0.3,
      minHandPresenceConfidence: 0.3,
      minTrackingConfidence: 0.3,
    });
    try { return await HandLandmarker.createFromOptions(files, opts("GPU")); } catch { return await HandLandmarker.createFromOptions(files, opts("CPU")); }
  };
  const video = batch ? null : await mk("VIDEO", numHands);
  const image = await mk("IMAGE", batch ? numHands : 1);
  const cropper = await mk("IMAGE", 1);
  let rtm = null;
  const mode = forced || trackerMode();
  if (mode !== "mediapipe") {
    try {
      const head = await fetch("/models/rtmpose_hand.onnx", { method: "HEAD" });
      if (head.ok) rtm = await RtmHand.load("/models/rtmpose_hand.onnx", { onStatus });
      else onStatus && onStatus("Το μοντέλο RTMPose κατεβαίνει ακόμα στον server. Δοκίμασε ξανά σε λίγο.");
    } catch (e) {
      onStatus && onStatus(`RTMPose: ${e.message}`);
    }
  }
  return new HandTracker(video, image, cropper, { batch, numHands, rtm, mode });
}

class OneEuro {
  constructor(minCutoff = 1.2, beta = 6, dCutoff = 1) {
    Object.assign(this, { minCutoff, beta, dCutoff, x: null, dx: 0, t: 0 });
  }
  static alpha(cutoff, dt) {
    const tau = 1 / (2 * Math.PI * cutoff);
    return 1 / (1 + tau / dt);
  }
  filter(v, t) {
    if (this.x === null) { this.x = v; this.t = t; return v; }
    const dt = Math.max(1e-3, (t - this.t) / 1000);
    this.t = t;
    const dx = (v - this.x) / dt;
    this.dx += OneEuro.alpha(this.dCutoff, dt) * (dx - this.dx);
    const cutoff = this.minCutoff + this.beta * Math.abs(this.dx);
    this.x += OneEuro.alpha(cutoff, dt) * (v - this.x);
    return this.x;
  }
}

export function boxOf(lm) {
  let x0 = 1, y0 = 1, x1 = 0, y1 = 0;
  for (const p of lm) {
    if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x;
    if (p.y < y0) y0 = p.y; if (p.y > y1) y1 = p.y;
  }
  return { x0, y0, x1, y1 };
}

// Square crop (in pixels) around a normalized box, big enough to hold the whole hand with margin.
export function cropRect(box, W, H, zoomMin = 0.3) {
  const cx = ((box.x0 + box.x1) / 2) * W, cy = ((box.y0 + box.y1) / 2) * H;
  let side = Math.max((box.x1 - box.x0) * W, (box.y1 - box.y0) * H) * 2.0;
  side = Math.min(Math.max(side, zoomMin * Math.min(W, H)), Math.min(W, H));
  const x0 = Math.min(Math.max(cx - side / 2, 0), W - side);
  const y0 = Math.min(Math.max(cy - side / 2, 0), H - side);
  return { x0, y0, side };
}

// Landmarks measured inside a crop -> landmarks of the full frame.
export function uncrop(lm, r, W, H) {
  return lm.map((p) => ({ x: (r.x0 + p.x * r.side) / W, y: (r.y0 + p.y * r.side) / H, z: ((p.z || 0) * r.side) / W }));
}

export class HandTracker {
  constructor(video, image, cropper, { batch, numHands, rtm = null, mode = "fused" }) {
    Object.assign(this, { video, image, cropper, batch, numHands, rtm, mode });
    this.deltas = [];
    this.parts = [];
    this.skip = 0;
    this.canvas = document.createElement("canvas");
    this.canvas.width = this.canvas.height = CROP_PX;
    this.ctx = this.canvas.getContext("2d", { willReadFrequently: true });
    this.tracks = []; // { lm, filters, at }
    this.lastBox = null;
    this.lastAt = 0;
    this.n = 0;
    this.info = { handSize: 0, zoomed: false, backend: rtm ? rtm.backend : "", score: 0, refined: false };
  }

  zoomLook(src, W, H, box) {
    const r = cropRect(box, W, H);
    this.ctx.drawImage(src, r.x0, r.y0, r.side, r.side, 0, 0, CROP_PX, CROP_PX);
    const res = this.cropper.detect(this.canvas);
    const lm = res.landmarks && res.landmarks[0];
    return lm ? uncrop(lm, r, W, H) : null;
  }

  async detect(src, ts) {
    const W = src.videoWidth || src.width, H = src.videoHeight || src.height;
    const now = this.batch ? ts : performance.now();
    const res = this.batch ? this.image.detect(src) : this.video.detectForVideo(src, ts);
    let hands = (res.landmarks || []).slice();
    const raw = hands.slice();
    this.info.zoomed = false;
    this.info.refined = false;
    // 2. zoomed second look at small hands
    hands = hands.map((lm) => {
      const b = boxOf(lm);
      this.info.handSize = Math.max((b.y1 - b.y0), ((b.x1 - b.x0) * W) / H);
      if (this.info.handSize >= SMALL) return lm;
      const better = this.zoomLook(src, W, H, b);
      if (better) { this.info.zoomed = true; return better; }
      return lm;
    });
    const mpOnly = hands.slice();
    // 3. nothing found: look again where the hand was a moment ago, else every 3rd frame zoom into the middle
    let recovered = null;
    if (hands.length === 0) {
      let box = null;
      if (this.lastBox && now - this.lastAt < 700) box = this.lastBox;
      else if (++this.n % 3 === 0) box = { x0: 0.25, y0: 0.25, x1: 0.75, y1: 0.75 };
      if (box) {
        const lm = this.zoomLook(src, W, H, box);
        if (lm) { hands = [lm]; this.info.zoomed = true; }
        else if (this.rtm && this.mode !== "mediapipe" && this.lastBox && box === this.lastBox) {
          // MediaPipe lost it; RTMPose may still see it. Accept only when it is confident.
          const r = await this.rtm.refine(src, box).catch(() => null);
          if (r && r.score >= GOOD_RTM) { recovered = r; hands = [r.lm.map((p) => ({ ...p, z: 0 }))]; this.info.refined = true; this.info.score = r.score; }
        }
      }
    }
    // 3b. RTMPose refinement of every hand (sharper x/y), fused with MediaPipe's depth
    this.parts = hands.map((lm, i) => ({ mp: raw[i] || mpOnly[i] || lm, rtm: null, fused: lm }));
    if (this.rtm && this.mode !== "mediapipe" && !recovered && hands.length) {
      // live mode on a slow computer: refine every 2nd frame and re-use the last correction in between
      const slow = !this.batch && this.rtm.ms * hands.length > 80;
      const doIt = !slow || this.skip++ % 2 === 0;
      const out = [];
      for (let i = 0; i < hands.length; i++) {
        const lm = hands[i];
        if (doIt) {
          const r = await this.rtm.refine(src, boxOf(lm)).catch(() => null);
          this.parts[i].rtm = r;
          const f = fuse(lm, r, this.mode);
          this.deltas[i] = f.map((p, k) => ({ x: p.x - lm[k].x, y: p.y - lm[k].y }));
          if (r) { this.info.score = r.score; this.info.refined = f !== lm; }
          out.push(f);
        } else if (this.deltas[i]) {
          this.deltas[i] = this.deltas[i].map((d) => ({ x: d.x * 0.9, y: d.y * 0.9 }));
          out.push(lm.map((p, k) => ({ x: p.x + this.deltas[i][k].x, y: p.y + this.deltas[i][k].y, z: p.z })));
        } else out.push(lm);
      }
      hands = out;
      this.parts.forEach((pt, i) => (pt.fused = hands[i]));
    }
    if (hands.length) {
      this.lastBox = boxOf(hands[0]);
      this.lastAt = now;
    }
    if (!this.batch) hands = this.smooth(hands, now);
    return { landmarks: hands, parts: this.parts };
  }

  // 4. match each hand to the nearest previous hand (by wrist) and low-pass its 63 numbers
  smooth(hands, now) {
    const next = [];
    const free = this.tracks.filter((t) => now - t.at < 400);
    const out = hands.map((lm) => {
      let best = null, bd = 0.2;
      for (const t of free) {
        const d = Math.hypot(t.lm[0].x - lm[0].x, t.lm[0].y - lm[0].y);
        if (d < bd) { bd = d; best = t; }
      }
      const tr = best || { filters: lm.map(() => [new OneEuro(), new OneEuro(), new OneEuro()]) };
      if (best) free.splice(free.indexOf(best), 1);
      const sm = lm.map((p, i) => ({
        x: tr.filters[i][0].filter(p.x, now), y: tr.filters[i][1].filter(p.y, now), z: tr.filters[i][2].filter(p.z || 0, now),
      }));
      tr.lm = sm;
      tr.at = now;
      next.push(tr);
      return sm;
    });
    this.tracks = next;
    return out;
  }
}
