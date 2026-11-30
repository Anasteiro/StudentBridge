// Hand keypoints from RTMPose-hand (OpenMMLab, Apache-2.0) running INSIDE the browser with onnxruntime-web.
// Why in the browser: it uses the laptop's own graphics chip through WebGPU (any brand: Intel, AMD, NVIDIA,
// Apple) and falls back to plain CPU (WASM), so it works on every Windows 11 laptop and every Mac.
// It never replaces MediaPipe alone: handtrack.js fuses both (MediaPipe gives depth, RTMPose gives sharper x/y).
import * as ort from "onnxruntime-web";

const SIZE = 256; // model input is 256x256
const MEAN = [123.675, 116.28, 103.53];
const STD = [58.395, 57.12, 57.375];

ort.env.wasm.wasmPaths = "/web/vendor/ort/";
ort.env.wasm.numThreads = typeof crossOriginIsolated !== "undefined" && crossOriginIsolated ? Math.min(4, navigator.hardwareConcurrency || 2) : 1;

// SimCC decoding: the model outputs, per keypoint, a score for every x and every y position (2 per pixel).
export function decodeSimcc(sx, sy, K, nx, ny) {
  const pts = [], scores = [];
  for (let k = 0; k < K; k++) {
    let bx = 0, vx = -Infinity, by = 0, vy = -Infinity;
    for (let i = 0; i < nx; i++) { const v = sx[k * nx + i]; if (v > vx) { vx = v; bx = i; } }
    for (let i = 0; i < ny; i++) { const v = sy[k * ny + i]; if (v > vy) { vy = v; by = i; } }
    pts.push([bx / 2 / SIZE, by / 2 / SIZE]); // 0..1 inside the crop (split ratio 2)
    scores.push(Math.min(vx, vy));
  }
  return { pts, scores };
}

export class RtmHand {
  static async load(url, { onStatus } = {}) {
    const bytes = new Uint8Array(await (await fetch(url)).arrayBuffer());
    let session = null, backend = "";
    const errors = [];
    for (const ep of ["webgpu", "wasm"]) {
      try {
        session = await ort.InferenceSession.create(bytes, { executionProviders: [ep], graphOptimizationLevel: "all" });
        backend = ep === "webgpu" ? "GPU (WebGPU)" : "CPU (WASM)";
        break;
      } catch (e) {
        errors.push(`${ep}: ${e && e.message ? e.message : e}`);
        onStatus && onStatus(`${ep}: ${e && e.message ? e.message : e}`);
      }
    }
    if (!session) throw new Error(`Δεν ξεκίνησε το μοντέλο χεριού (${errors.join(" | ")}).`);
    const h = new RtmHand(session, backend);
    await h.warmup();
    return h;
  }

  constructor(session, backend) {
    this.session = session;
    this.backend = backend;
    this.canvas = document.createElement("canvas");
    this.canvas.width = this.canvas.height = SIZE;
    this.ctx = this.canvas.getContext("2d", { willReadFrequently: true });
    this.bgr = false; // colour order, settled by calibrate()
    this.cal = { rgb: 0, bgr: 0, n: 0 };
    this.ms = 0; // running average of one inference
  }

  async warmup() {
    this.ctx.fillStyle = "#777";
    this.ctx.fillRect(0, 0, SIZE, SIZE);
    await this.run(this.ctx.getImageData(0, 0, SIZE, SIZE).data, false);
  }

  tensor(rgba, bgr) {
    const n = SIZE * SIZE, data = new Float32Array(3 * n);
    const [c0, c1, c2] = bgr ? [2, 1, 0] : [0, 1, 2];
    for (let i = 0, j = 0; i < n; i++, j += 4) {
      data[i] = (rgba[j + c0] - MEAN[0]) / STD[0];
      data[n + i] = (rgba[j + c1] - MEAN[1]) / STD[1];
      data[2 * n + i] = (rgba[j + c2] - MEAN[2]) / STD[2];
    }
    return new ort.Tensor("float32", data, [1, 3, SIZE, SIZE]);
  }

  async run(rgba, bgr) {
    const t0 = performance.now();
    const feeds = { [this.session.inputNames[0]]: this.tensor(rgba, bgr) };
    const out = await this.session.run(feeds);
    this.ms = this.ms ? this.ms * 0.8 + (performance.now() - t0) * 0.2 : performance.now() - t0;
    const names = this.session.outputNames;
    const a = out[names[0]], b = out[names[1]];
    const K = a.dims[1];
    return decodeSimcc(a.data, b.data, K, a.dims[2], b.dims[2]);
  }

  /**
   * Refine one hand. src = video/canvas, box = normalized {x0,y0,x1,y1}. Returns
   * { lm: [{x,y}] in full-frame normalized coordinates, score } or null.
   */
  async refine(src, box) {
    const W = src.videoWidth || src.width, H = src.videoHeight || src.height;
    const cx = ((box.x0 + box.x1) / 2) * W, cy = ((box.y0 + box.y1) / 2) * H;
    const side = Math.max((box.x1 - box.x0) * W, (box.y1 - box.y0) * H) * 1.25; // same padding as the model's training
    const x0 = cx - side / 2, y0 = cy - side / 2;
    this.ctx.fillStyle = "#000";
    this.ctx.fillRect(0, 0, SIZE, SIZE);
    this.ctx.drawImage(src, x0, y0, side, side, 0, 0, SIZE, SIZE); // parts outside the frame stay black, like training
    const rgba = this.ctx.getImageData(0, 0, SIZE, SIZE).data;
    let r = await this.run(rgba, this.bgr);
    // First few hands: also try the other colour order and keep whichever the model is more sure about.
    if (this.cal.n < 10) {
      const alt = await this.run(rgba, !this.bgr);
      const m = (x) => x.scores.reduce((s, v) => s + v, 0) / x.scores.length;
      this.cal[this.bgr ? "bgr" : "rgb"] += m(r);
      this.cal[this.bgr ? "rgb" : "bgr"] += m(alt);
      if (++this.cal.n === 10) this.bgr = this.cal.bgr > this.cal.rgb;
    }
    const score = r.scores.reduce((s, v) => s + v, 0) / r.scores.length;
    return { lm: r.pts.map(([px, py]) => ({ x: (x0 + px * side) / W, y: (y0 + py * side) / H })), score };
  }
}
