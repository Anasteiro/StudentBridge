// Calibration, page targets, camera privacy and scheduling, loader behaviour (no camera or browser needed).
import test from "node:test";
import assert from "node:assert/strict";
import { calibrate } from "../src/calibrate.js";
import { BASE } from "../src/engine.js";
import { nextTarget, dispatch } from "../src/targets.js";
import { onlyLocal, FrameScheduler, Camera } from "../src/camera.js";
import { apply } from "../src/loader.js";

const rest = (o = {}) => ({ mouthLeft: 0.04, mouthRight: 0.05, jawOpen: 0.06, browInnerUp: 0.1, browOuterUpLeft: 0.08,
  browOuterUpRight: 0.08, eyeBlinkLeft: 0.05, eyeBlinkRight: 0.06, ...o });

test("calibration: a face resting with raised brows gets a higher brow threshold, within limits", () => {
  const normal = calibrate(Array.from({ length: 150 }, () => rest()));
  const raised = calibrate(Array.from({ length: 150 }, () => rest({ browInnerUp: 0.45 })));
  assert.ok(raised.thresholds.brow > normal.thresholds.brow);
  for (const k of ["mouth", "brow", "jaw", "eye"]) {
    assert.ok(raised.thresholds[k] <= BASE[k] * 1.3 + 1e-9 && raised.thresholds[k] >= BASE[k] * 0.6 - 1e-9, k);
  }
});

test("calibration: a calm face lowers thresholds for people with small movements; outliers don't matter", () => {
  const xs = Array.from({ length: 150 }, (_, i) => rest(i === 70 ? { jawOpen: 0.9 } : {}));
  const r = calibrate(xs);
  assert.ok(r.thresholds.jaw < BASE.jaw, `${r.thresholds.jaw}`);
});

test("calibration refuses with too few face frames", () => {
  assert.equal(calibrate([rest(), null, rest()]), null);
});

test("next/prev walk targets in order and wrap", () => {
  const list = ["a", "b", "c"];
  assert.equal(nextTarget(list, null, 1), "a");
  assert.equal(nextTarget(list, "c", 1), "a");
  assert.equal(nextTarget(list, "a", -1), "c");
  assert.equal(nextTarget([], null, 1), null);
});

function fakeWin() {
  const listeners = [];
  return {
    listeners,
    CustomEvent: class { constructor(type, init) { this.type = type; this.detail = init.detail; this.defaultPrevented = false; } preventDefault() { this.defaultPrevented = true; } },
    KeyboardEvent: class { constructor(t, i) { this.type = t; Object.assign(this, i); } },
    addEventListener(t, f) { listeners.push([t, f]); },
    dispatchEvent(ev) { for (const [t, f] of listeners) if (t === ev.type) f(ev); return true; },
    scrollBy(o) { this.scrolled = o.top; }, innerHeight: 1000, matchMedia: () => ({ matches: true }),
  };
}

test("sb:command is sent first; a page that handles it stops the default", () => {
  const win = fakeWin(), doc = { activeElement: null, querySelector: () => null, querySelectorAll: () => [] };
  let seen = null;
  win.addEventListener("sb:command", (e) => { seen = e.detail; e.preventDefault(); });
  dispatch("scroll-down", doc, win);
  assert.deepEqual(seen, { action: "scroll-down", source: "facepilot" });
  assert.equal(win.scrolled, undefined);
});

test("unhandled scroll-down scrolls the page", () => {
  const win = fakeWin(), doc = { activeElement: null, querySelector: () => null, querySelectorAll: () => [] };
  dispatch("scroll-down", doc, win);
  assert.equal(win.scrolled, 400);
});

test("camera loads only local /facepilot/ files", () => {
  assert.ok(onlyLocal("/facepilot/models/face_landmarker.task", "http://127.0.0.1:8100"));
  assert.throws(() => onlyLocal("https://cdn.example.com/x.task", "http://127.0.0.1:8100"));
  assert.throws(() => onlyLocal("/other/x.js", "http://127.0.0.1:8100"));
});

test("scheduler: slow detection means fewer frames, not a growing queue", () => {
  let now = 0;
  const s = new FrameScheduler({ maxFps: 20, now: () => now });
  let ran = 0;
  for (now = 0; now < 2000; now += 16) if (s.due()) { s.ran(120); ran++; }   // 120 ms per detection
  assert.ok(ran <= 10, `ran ${ran} times in 2 s`);
  assert.ok(ran >= 5);
});

test("camera stops its tracks when the tab is hidden", async () => {
  let stopped = 0, handler = null;
  const doc = { visibilityState: "visible", addEventListener: (t, f) => { handler = f; }, removeEventListener() {},
    createElement: () => ({ play: async () => {}, readyState: 0 }) };
  const media = { getUserMedia: async () => ({ getTracks: () => [{ stop: () => stopped++ }] }) };
  const states = [];
  const cam = new Camera({ makeDetector: async () => ({ detect: () => null }), media, doc, onState: (s) => states.push(s) });
  globalThis.requestAnimationFrame = () => {};
  await cam.start();
  doc.visibilityState = "hidden"; handler();
  assert.equal(stopped, 1);
  assert.deepEqual(states, ["starting", "on", "hidden"]);
});

test("loader: FacePilot disabled in the profile never imports or asks for the camera", async () => {
  let imported = 0;
  const r = await apply({ facepilot: { enabled: false } }, { importer: async () => { imported++; return {}; } });
  assert.equal(r, null);
  assert.equal(imported, 0);
});

test("loader: enabled starts once and passes the profile settings", async () => {
  let starts = 0, got = null;
  const win = fakeWin();
  const fake = { FacePilot: { start: async (o) => { starts++; got = o.settings; return { update() {}, stop() {} }; } } };
  await apply({ facepilot: { enabled: true, sensitivity: 0.8, select: "dwell", dwell_ms: 900 } }, { importer: async () => fake, doc: {}, win });
  await apply({ facepilot: { enabled: true, sensitivity: 0.7 } }, { importer: async () => fake, doc: {}, win });
  assert.equal(starts, 1);
  assert.deepEqual(got, { sensitivity: 0.8, select: "dwell", dwellMs: 900, thresholds: null });
  await apply({ facepilot: { enabled: false } }, { importer: async () => fake, doc: {}, win });
});
