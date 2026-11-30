// Camera + MediaPipe Face Landmarker, entirely in this page. Frames, landmarks and blendshapes never leave it:
// there is no fetch/WebSocket here except loading the model files from this same server (/facepilot/...).
// Model: Google MediaPipe Face Landmarker (Apache-2.0), files served locally from /facepilot/models and
// /facepilot/vendor (copied there by setup; not in git).
export const LOCAL = {
  bundle: "/facepilot/vendor/tasks-vision/vision_bundle.mjs",
  wasm: "/facepilot/vendor/tasks-vision/wasm",
  model: "/facepilot/models/face_landmarker.task",
};

export function onlyLocal(url, origin = globalThis.location ? globalThis.location.origin : "") {
  const u = new URL(url, origin || "http://localhost");
  if ((origin && u.origin !== origin) || !u.pathname.startsWith("/facepilot/"))
    throw new Error(`FacePilot loads only its own local files, refused: ${url}`);
  return u.href;
}

async function defaultDetector() {
  const vision = await import(onlyLocal(LOCAL.bundle));
  const files = await vision.FilesetResolver.forVisionTasks(onlyLocal(LOCAL.wasm));
  const lm = await vision.FaceLandmarker.createFromOptions(files, {
    baseOptions: { modelAssetPath: onlyLocal(LOCAL.model), delegate: "GPU" },
    runningMode: "VIDEO", numFaces: 1, outputFaceBlendshapes: true, outputFacialTransformationMatrixes: false,
  });
  return {
    detect(video, tMs) {
      const r = lm.detectForVideo(video, tMs);
      const cats = r.faceBlendshapes && r.faceBlendshapes[0] && r.faceBlendshapes[0].categories;
      if (!cats) return null;
      const out = {};
      for (const c of cats) out[c.categoryName] = c.score;
      return out;
    },
    close() { lm.close && lm.close(); },
  };
}

// Frame loop with adaptive skipping: if detection is slow, look at fewer frames instead of queueing them.
export class FrameScheduler {
  constructor({ maxFps = 20, now = () => performance.now() } = {}) {
    this.minGap = 1000 / maxFps; this.now = now; this.last = -1e9; this.cost = 0;
  }
  due() { return this.now() - this.last >= Math.max(this.minGap, this.cost * 2); }   // keep detection < ~50 % of time
  ran(costMs) { this.last = this.now(); this.cost = this.cost ? this.cost * 0.8 + costMs * 0.2 : costMs; }
}

export class Camera {
  constructor({ onFrame, onState, makeDetector = defaultDetector, media = globalThis.navigator && navigator.mediaDevices,
                doc = globalThis.document, maxFps = 20 } = {}) {
    Object.assign(this, { onFrame, onState: onState || (() => {}), makeDetector, media, doc });
    this.sched = new FrameScheduler({ maxFps });
    this.running = false; this.paused = false; this.stream = null; this.video = null; this.detector = null;
    this._vis = () => { if (this.doc.visibilityState === "hidden") this.stop("hidden"); };
  }

  async start(video) {
    this.onState("starting");
    this.detector = await this.makeDetector();
    this.stream = await this.media.getUserMedia({ video: { width: 640, height: 480, facingMode: "user" }, audio: false });
    this.video = video || this.doc.createElement("video");
    this.video.muted = true; this.video.playsInline = true; this.video.srcObject = this.stream;
    await (this.video.play ? this.video.play() : Promise.resolve());
    this.running = true;
    this.doc.addEventListener("visibilitychange", this._vis);
    this.onState("on");
    this._loop();
  }

  _loop() {
    if (!this.running) return;
    const raf = globalThis.requestAnimationFrame || ((f) => setTimeout(f, 16));
    raf(() => this._tick());
  }

  _tick() {
    if (!this.running) return;
    if (!this.paused && this.sched.due() && this.video.readyState >= 2) {
      const t0 = performance.now();
      let bs = null;
      try { bs = this.detector.detect(this.video, t0); } catch { bs = null; }
      this.sched.ran(performance.now() - t0);
      this.onFrame && this.onFrame({ t: t0 / 1000, blendshapes: bs });
    }
    this._loop();
  }

  pause() { this.paused = true; this.onState("paused"); }
  resume() { if (this.running) { this.paused = false; this.onState("on"); } }

  stop(reason = "stopped") {
    this.running = false;
    if (this.stream) this.stream.getTracks().forEach((t) => t.stop());
    this.stream = null;
    if (this.detector && this.detector.close) this.detector.close();
    this.doc.removeEventListener && this.doc.removeEventListener("visibilitychange", this._vis);
    this.onState(reason);
  }
}
