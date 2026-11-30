// Browser side of the WiLoR 3D-hand service (server/wilor_service.py, reached through the main app).
// One picture in, the hands in it out - as 21 landmarks each, in the same convention as MediaPipe
// (x, y = fraction of the picture, z = depth relative to the wrist), but taken from a full 3D hand model.
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const getJson = async (url) => (await fetch(url)).json();

export class Wilor {
  /** Starts the service if it is installed and waits until it is ready. Returns null when not installed. */
  static async connect({ onStatus, timeoutMs = 15 * 60 * 1000 } = {}) {
    let st = await getJson("/api/wilor/status?start_it=1");
    if (st.state === "not_installed") return null;
    const t0 = Date.now();
    while (st.state !== "ready") {
      if (st.state === "failed") throw new Error(st.error || "δεν ξεκίνησε");
      if (Date.now() - t0 > timeoutMs) throw new Error("άργησε πολύ να φορτώσει");
      onStatus && onStatus(`Φόρτωση WiLoR (3D χέρια)… ${Math.round((Date.now() - t0) / 1000)} δ. Την πρώτη φορά αργεί.`);
      await sleep(1500);
      st = await getJson("/api/wilor/status?start_it=1");
    }
    return new Wilor(st.device || "?");
  }

  constructor(device) {
    this.device = device;
    this.ms = 0;     // running average of one request, including the network hop
    this.fails = 0;  // consecutive failures
  }

  /** canvas: the tracked picture. hints: [{box:[x1,y1,x2,y2] in pixels, right:0/1, score}]. Returns landmark arrays. */
  async detect(canvas, hints = []) {
    const t0 = performance.now();
    const blob = await new Promise((res) => canvas.toBlob(res, "image/jpeg", 0.92));
    if (!blob) throw new Error("η εικόνα δεν κωδικοποιήθηκε");
    const r = await fetch(`/api/wilor/predict?hints=${encodeURIComponent(JSON.stringify(hints))}`, { method: "POST", body: blob });
    if (!r.ok) {
      let d = r.statusText;
      try { d = (await r.json()).detail || d; } catch { /* keep the status text */ }
      throw new Error(d);
    }
    const out = toHands(await r.json());
    const dt = performance.now() - t0;
    this.ms = this.ms ? this.ms * 0.9 + dt * 0.1 : dt;
    return out;
  }
}

/** Service JSON -> landmark arrays [{x,y,z} x21], each tagged .wilor = true and .right = 0/1 (side as it appears). */
export function toHands(json) {
  const out = [];
  for (const h of (json && json.hands) || []) {
    if (!h.lm || h.lm.length !== 21) continue;
    const lm = h.lm.map(([x, y, z]) => ({ x, y, z }));
    if (!lm.every((p) => Number.isFinite(p.x) && Number.isFinite(p.y) && Number.isFinite(p.z))) continue;
    lm.wilor = true;
    lm.right = h.right ? 1 : 0;
    out.push(lm);
  }
  return out;
}
