// End-to-end FacePilot demo path tests with a fake camera & fake MediaPipe blendshapes (no camera or browser needed).
import test from "node:test";
import assert from "node:assert/strict";
import { FacePilot } from "../src/facepilot.js";
import { apply } from "../src/loader.js";
import { STATES } from "../src/hud.js";

function makeFakeDom() {
  const byId = new Map();
  const makeEl = (tag) => {
    const el = {
      tagName: tag.toUpperCase(),
      id: "",
      dataset: {},
      attributes: {},
      children: [],
      listeners: {},
      textContent: "",
      hidden: false,
      _innerHTML: "",
      readyState: 4,
      play: async () => {},
      setAttribute(k, v) { this.attributes[k] = String(v); },
      getAttribute(k) { return this.attributes[k]; },
      hasAttribute(k) { return k in this.attributes; },
      addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); },
      removeEventListener(t, f) { this.listeners[t] = (this.listeners[t] || []).filter(x => x !== f); },
      dispatchEvent(ev) { for (const f of (this.listeners[ev.type] || [])) f(ev); return true; },
      appendChild(child) {
        this.children.push(child);
        if (child.id) byId.set(child.id, child);
        return child;
      },
      remove() { if (this.id) byId.delete(this.id); },
      querySelector(sel) {
        if (this._slots && this._slots[sel]) return this._slots[sel];
        return null;
      },
      closest() { return null; },
      matches() { return true; },
      focus() { doc.activeElement = this; },
      click() { this.clicked = (this.clicked || 0) + 1; for (const f of (this.listeners.click || [])) f(); },
    };
    Object.defineProperty(el, "innerHTML", {
      get() { return el._innerHTML; },
      set(v) {
        el._innerHTML = String(v);
        el._slots = {};
        if (v.includes('class="state"')) {
          el._slots[".state"] = makeEl("span");
          el._slots[".last"] = makeEl("span");
          el._slots[".pause"] = makeEl("button");
          el._slots[".fp-stop"] = makeEl("button");
          el._slots["circle.p"] = makeEl("circle");
        }
        if (v.includes("fp-cal-step")) {
          el._slots[".fp-cal-step"] = makeEl("p");
          el._slots[".fp-cal-text"] = makeEl("p");
          el._slots[".fp-cal-count"] = makeEl("p");
          el._slots[".fp-cal-cancel"] = makeEl("button");
        }
      },
    });
    return el;
  };

  const doc = {
    visibilityState: "visible",
    activeElement: null,
    head: makeEl("head"),
    body: makeEl("body"),
    listeners: {},
    createElement: makeEl,
    getElementById: (id) => byId.get(id) || null,
    querySelector: () => null,
    querySelectorAll: () => [],
    addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); },
    removeEventListener(t, f) { this.listeners[t] = (this.listeners[t] || []).filter(x => x !== f); },
  };

  const win = {
    listeners: {},
    innerHeight: 900,
    matchMedia: () => ({ matches: true }),
    scrollBy(o) { this.scrolled = (this.scrolled || 0) + o.top; },
    CustomEvent: class {
      constructor(type, init = {}) {
        this.type = type;
        this.detail = init.detail;
        this.defaultPrevented = false;
      }
      preventDefault() { this.defaultPrevented = true; }
    },
    KeyboardEvent: class {
      constructor(type, init = {}) {
        this.type = type;
        Object.assign(this, init);
      }
      preventDefault() { this.defaultPrevented = true; }
    },
    addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); },
    removeEventListener(t, f) { this.listeners[t] = (this.listeners[t] || []).filter(x => x !== f); },
    dispatchEvent(ev) { for (const f of (this.listeners[ev.type] || []).slice()) f(ev); return !ev.defaultPrevented; },
  };
  return { doc, win };
}

const rest = (o = {}) => ({
  mouthLeft: 0.04, mouthRight: 0.05, jawOpen: 0.05,
  browInnerUp: 0.08, browOuterUpLeft: 0.06, browOuterUpRight: 0.06,
  eyeBlinkLeft: 0.05, eyeBlinkRight: 0.05, ...o,
});

test("HUD displays always-visible 'Κάμερα ενεργή' label while camera is active", () => {
  assert.match(STATES.on, /Κάμερα ενεργή/);
  assert.match(STATES.paused, /Κάμερα ενεργή/);
  assert.match(STATES.calibrating, /Κάμερα ενεργή/);
});

test("full demo path: enable -> camera-on HUD -> guided calibration -> gestures -> Esc one-key stop", async () => {
  const { doc, win } = makeFakeDom();
  let getUserMediaCalls = 0;
  let tracksStopped = 0;
  let currentBlendshape = rest();
  let detectorClosed = false;

  const media = {
    getUserMedia: async () => {
      getUserMediaCalls++;
      return { getTracks: () => [{ stop: () => { tracksStopped++; } }] };
    },
  };
  const makeDetector = async () => ({
    detect: () => currentBlendshape,
    close: () => { detectorClosed = true; },
  });

  // Intercept RAF so frames are driven deterministically without timers leaking
  const prevRaf = globalThis.requestAnimationFrame;
  globalThis.requestAnimationFrame = () => {};

  const patches = [];
  win.addEventListener("sb:profile-patch", (e) => patches.push(e.detail));

  const commands = [];
  win.addEventListener("sb:command", (e) => {
    commands.push(e.detail.action);
    e.preventDefault();
  });

  try {
    // 1. Disabled in profile: never asks for camera
    const offRes = await apply({ facepilot: { enabled: false } }, {
      importer: async () => { throw new Error("should not import"); },
      doc, win,
    });
    assert.equal(offRes, null);
    assert.equal(getUserMediaCalls, 0);

    // 2. Enable in profile -> loads FacePilot, opens camera, mounts "Κάμερα ενεργή" HUD
    const fp = await apply({ facepilot: { enabled: true, sensitivity: 0.5 } }, {
      importer: async () => ({
        FacePilot: {
          start: (opts) => FacePilot.start({ ...opts, media, makeDetector }),
        },
      }),
      doc, win,
    });
    assert.ok(fp);
    assert.equal(getUserMediaCalls, 1);
    const hud = doc.getElementById("fp-hud");
    assert.ok(hud);
    assert.match(hud.querySelector(".state").textContent, /Κάμερα ενεργή/);

    // 3. Guided calibration in plain Greek (fast timings for CI)
    const calPromise = fp.calibrate({ prepMs: 5, sampleMs: 40, doneMs: 5, minSamples: 5 });
    await new Promise(r => setTimeout(r, 15));
    for (let i = 0; i < 12; i++) {
      fp.camera.onFrame({ t: 0.1 + i * 0.03, blendshapes: rest() });
    }
    const calRes = await calPromise;
    assert.ok(calRes && calRes.thresholds && typeof calRes.thresholds.mouth === "number");
    assert.ok(patches.some(p => p.facepilot && p.facepilot.thresholds));

    // 4. Drive gestures via fake landmarks -> sb:command events (mouthLeft = next, mouthRight = prev, both eyes 0.5s = play-pause)
    let t = 5.0;
    const feed = (bs, count, step = 0.05) => {
      for (let i = 0; i < count; i++) {
        t += step;
        fp.camera.onFrame({ t, blendshapes: bs });
      }
    };
    feed(rest(), 4);
    feed(rest({ mouthLeft: 0.85 }), 8);
    feed(rest(), 4);
    feed(rest({ mouthRight: 0.85 }), 8);
    feed(rest(), 4);
    feed(rest({ eyeBlinkLeft: 0.9, eyeBlinkRight: 0.9 }), 15, 0.05);
    feed(rest(), 4);
    assert.ok(commands.includes("next"), `expected next in ${JSON.stringify(commands)}`);
    assert.ok(commands.includes("prev"), `expected prev in ${JSON.stringify(commands)}`);
    assert.ok(commands.includes("play-pause"), `expected play-pause in ${JSON.stringify(commands)}`);

    // 5. Synthetic Escape from right-wink "back" gesture MUST NOT stop FacePilot
    const synthEsc = new win.KeyboardEvent("keydown", { key: "Escape" });
    synthEsc._fpSynthetic = true;
    win.dispatchEvent(synthEsc);
    assert.equal(tracksStopped, 0);
    assert.equal(fp.camera.running, true);

    // 6. Real Esc key -> one-key stop closes all camera tracks, removes HUD, persists enabled: false
    win.dispatchEvent(new win.KeyboardEvent("keydown", { key: "Escape" }));
    assert.equal(tracksStopped, 1);
    assert.equal(detectorClosed, true);
    assert.equal(doc.getElementById("fp-hud"), null);
    assert.ok(patches.some(p => p.facepilot && p.facepilot.enabled === false));
  } finally {
    globalThis.requestAnimationFrame = prevRaf;
  }
});

test("big HUD Stop button immediately stops camera tracks and notifies onStop", async () => {
  const { doc, win } = makeFakeDom();
  let stoppedTracks = 0;
  let stopNotified = 0;
  const prevRaf = globalThis.requestAnimationFrame;
  globalThis.requestAnimationFrame = () => {};
  try {
    const fp = await FacePilot.start({
      doc, win,
      media: { getUserMedia: async () => ({ getTracks: () => [{ stop: () => { stoppedTracks++; } }] }) },
      makeDetector: async () => ({ detect: () => rest(), close() {} }),
      onStop: () => { stopNotified++; },
    });
    assert.ok(fp.camera.running);
    const stopBtn = doc.getElementById("fp-hud").querySelector(".fp-stop");
    stopBtn.click();
    assert.equal(stoppedTracks, 1);
    assert.equal(stopNotified, 1);
    assert.equal(doc.getElementById("fp-hud"), null);
  } finally {
    globalThis.requestAnimationFrame = prevRaf;
  }
});
