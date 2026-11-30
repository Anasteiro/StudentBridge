// Runs RTMW (whole-body, 133 points) in the browser with onnxruntime-web: WebGPU on any graphics chip,
// plain CPU otherwise. Used by the feeder (offline batch processing of sign videos), where accuracy
// matters more than speed. See rtmw_core.js for what the numbers mean.
import * as ort from "onnxruntime-web";
import { INPUT_W, INPUT_H, cropOf, decode, decodeZ } from "./rtmw_core.js";

const MEAN = [123.675, 116.28, 103.53];
const STD = [58.395, 57.12, 57.375];
ort.env.wasm.wasmPaths = "/web/vendor/ort/";
ort.env.wasm.numThreads = typeof crossOriginIsolated !== "undefined" && crossOriginIsolated ? Math.min(4, navigator.hardwareConcurrency || 2) : 1;

export class Rtmw {
  static async load(url, { onStatus, label = "RTMW" } = {}) {
    onStatus && onStatus(`Φόρτωση ${label} (ολόκληρο σώμα, 133 σημεία)… την πρώτη φορά αργεί λίγο.`);
    const bytes = new Uint8Array(await (await fetch(url)).arrayBuffer());
    const errors = [];
    for (const ep of ["webgpu", "wasm"]) {
      try {
        const s = await ort.InferenceSession.create(bytes, { executionProviders: [ep], graphOptimizationLevel: "all" });
        const m = new Rtmw(s, ep === "webgpu" ? "GPU (WebGPU)" : "CPU (WASM)");
        await m.warmup();
        return m;
      } catch (e) {
        errors.push(`${ep}: ${e && e.message ? e.message : e}`);
      }
    }
    throw new Error(`Δεν ξεκίνησε το RTMW (${errors.join(" | ")}).`);
  }

  constructor(session, backend) {
    this.session = session;
    this.backend = backend;
    this.canvas = document.createElement("canvas");
    this.canvas.width = INPUT_W;
    this.canvas.height = INPUT_H;
    this.ctx = this.canvas.getContext("2d", { willReadFrequently: true });
    this.bgr = false;
    this.cal = { rgb: 0, bgr: 0, n: 0 };
    this.ms = 0;
  }

  async warmup() {
    this.ctx.fillStyle = "#777";
    this.ctx.fillRect(0, 0, INPUT_W, INPUT_H);
    await this.infer(this.ctx.getImageData(0, 0, INPUT_W, INPUT_H).data, false, { cx: 144, cy: 192, w: 288, h: 384 });
  }

  tensor(rgba, bgr) {
    const n = INPUT_W * INPUT_H, data = new Float32Array(3 * n);
    const [c0, c1, c2] = bgr ? [2, 1, 0] : [0, 1, 2];
    for (let i = 0, j = 0; i < n; i++, j += 4) {
      data[i] = (rgba[j + c0] - MEAN[0]) / STD[0];
      data[n + i] = (rgba[j + c1] - MEAN[1]) / STD[1];
      data[2 * n + i] = (rgba[j + c2] - MEAN[2]) / STD[2];
    }
    return new ort.Tensor("float32", data, [1, 3, INPUT_H, INPUT_W]);
  }

  async infer(rgba, bgr, crop) {
    const t0 = performance.now();
    const out = await this.session.run({ [this.session.inputNames[0]]: this.tensor(rgba, bgr) });
    this.ms = this.ms ? this.ms * 0.8 + (performance.now() - t0) * 0.2 : performance.now() - t0;
    const outs = this.session.outputNames.map((n) => out[n]);
    // x has 576 bins, y 768 (never trust the export's output order); RTMW3D has a third output: depth
    const a = outs.find((t) => t.dims[2] === INPUT_W * 2) || outs[0];
    const b = outs.find((t) => t.dims[2] === INPUT_H * 2) || outs[1];
    const res = decode(a.data, b.data, crop, a.dims[2], b.dims[2], a.dims[1]);
    const c = outs.find((t) => t !== a && t !== b);
    if (c) res.z = decodeZ(c.data, c.dims[2], c.dims[1]);
    return res;
  }

  /** src: canvas/video/image; box: [x1, y1, x2, y2] person box in pixels. Returns { pts, scores } in pixels. */
  async detect(src, box) {
    const crop = cropOf(box);
    this.ctx.fillStyle = "#000"; // outside the picture stays black, as in training (warpAffine border 0)
    this.ctx.fillRect(0, 0, INPUT_W, INPUT_H);
    this.ctx.drawImage(src, crop.cx - crop.w / 2, crop.cy - crop.h / 2, crop.w, crop.h, 0, 0, INPUT_W, INPUT_H);
    const rgba = this.ctx.getImageData(0, 0, INPUT_W, INPUT_H).data;
    let r = await this.infer(rgba, this.bgr, crop);
    // First frames: try both colour orders, keep the one the model is more sure about (export-dependent).
    if (this.cal.n < 8) {
      const alt = await this.infer(rgba, !this.bgr, crop);
      const m = (x) => x.scores.reduce((s, v) => s + v, 0) / x.scores.length;
      this.cal[this.bgr ? "bgr" : "rgb"] += m(r);
      this.cal[this.bgr ? "rgb" : "bgr"] += m(alt);
      if (m(alt) > m(r)) r = alt;
      if (++this.cal.n === 8) this.bgr = this.cal.bgr > this.cal.rgb;
    }
    return r;
  }
}
