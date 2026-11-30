// FacePilot: the browser port reproduces the original exactly, and the improved engine fixes its misfires.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { LegacyDetector } from "../src/legacy.js";
import { GestureEngine, scaledThresholds, BASE } from "../src/engine.js";

const FX = JSON.parse(readFileSync(new URL("./fixtures/frames.json", import.meta.url)));
const EXPECTED = JSON.parse(readFileSync(new URL("./fixtures/legacy_expected.json", import.meta.url)));

function run(engine, frames) {
  const actions = [];
  for (const f of frames) actions.push(...engine.step({ t: f.t, blendshapes: f.bs }).actions);
  return actions;
}

test("parity: legacy.js gives exactly the Python original's output on every fixture", () => {
  for (const [name, frames] of Object.entries(FX)) {
    const d = new LegacyDetector();
    const got = frames.map((f) => d.update(f.bs, 100 + f.t));
    assert.deepEqual(got, EXPECTED[name], `fixture ${name}`);
  }
});

test("the original's known misfires are real (so the fixes below matter)", () => {
  const clicks = EXPECTED.normal_blinks.flatMap((f) => f.events);
  assert.ok(clicks.length >= 1, "original turns some normal blinks into clicks");
  assert.ok(EXPECTED.talking.some((f) => f.direction === "DOWN"), "original moves down while talking");
});

test("neutral face with noise: no actions", () => {
  assert.deepEqual(run(new GestureEngine(), FX.neutral), []);
});

test("mouth pulled -> next exactly once; the other side -> prev once", () => {
  assert.deepEqual(run(new GestureEngine(), FX.mouth_right), ["next"]);
  assert.deepEqual(run(new GestureEngine(), FX.mouth_left), ["prev"]);
});

test("brows held 2 s -> scroll-up repeats every ~400 ms; jaw held -> scroll-down", () => {
  const up = run(new GestureEngine(), FX.brows_held);
  assert.ok(up.length >= 4 && up.length <= 6, `got ${up.length}`);
  assert.ok(up.every((a) => a === "scroll-up"));
  const down = run(new GestureEngine(), FX.jaw_held);
  assert.ok(down.length >= 4 && down.every((a) => a === "scroll-down"));
});

test("left wink -> select, right wink -> back, both eyes 0.5 s -> play-pause", () => {
  assert.deepEqual(run(new GestureEngine(), FX.left_wink), ["select"]);
  assert.deepEqual(run(new GestureEngine(), FX.right_wink), ["back"]);
  assert.deepEqual(run(new GestureEngine(), FX.both_eyes_hold), ["play-pause"]);
});

test("FIX: 10 natural blinks produce no clicks", () => {
  assert.deepEqual(run(new GestureEngine(), FX.normal_blinks), []);
});

test("FIX: talking for 5 s produces no actions and is reported", () => {
  const e = new GestureEngine();
  let talked = false;
  const acts = [];
  for (const f of FX.talking) { const o = e.step({ t: f.t, blendshapes: f.bs }); acts.push(...o.actions); talked ||= o.talking; }
  assert.deepEqual(acts, []);
  assert.ok(talked);
});

test("face lost: nothing fires and the direction returns to CENTER", () => {
  const e = new GestureEngine();
  const out = [];
  for (const f of FX.face_lost) {
    const lost = f.t >= 1 && f.t < 2;
    out.push(e.step({ t: f.t, blendshapes: lost ? null : f.bs }));
  }
  assert.deepEqual(out.flatMap((o) => o.actions), []);
  assert.equal(out[45].direction, "CENTER");
});

test("sensitivity: 0.5 keeps the original thresholds, 0 needs more, 1 needs less", () => {
  assert.deepEqual(scaledThresholds(0.5), { ...BASE });
  assert.ok(scaledThresholds(0).mouth > BASE.mouth && scaledThresholds(1).mouth < BASE.mouth);
  // a weak mouth pull (0.3) only counts at high sensitivity
  const weak = FX.mouth_right.map((f) => ({ ...f, bs: { ...f.bs, mouthLeft: f.bs.mouthLeft > 0.5 ? 0.3 : f.bs.mouthLeft } }));
  assert.deepEqual(run(new GestureEngine({ sensitivity: 0.5 }), weak), []);
  assert.deepEqual(run(new GestureEngine({ sensitivity: 1 }), weak), ["next"]);
});

test("dwell mode: winks don't select, staying still after moving does", () => {
  assert.deepEqual(run(new GestureEngine({ select: "dwell" }), FX.left_wink), []);
  const e = new GestureEngine({ select: "dwell", dwellMs: 800 });
  const acts = run(e, FX.mouth_right);   // moves at ~1.25 s, then still until 3 s
  assert.deepEqual(acts, ["next", "select"]);
});

test("no eye event can fire twice within the 0.8 s cooldown", () => {
  const e = new GestureEngine(), times = [];
  for (let i = 0; i < 60; i++) {   // a wink every 300 ms for 2 s
    const t = i / 30, k = t % 0.3;
    if (e.step({ t, blendshapes: { eyeBlinkLeft: k < 0.2 ? 0.9 : 0.05, eyeBlinkRight: 0.05 } }).actions.length) times.push(t);
  }
  assert.ok(times.length >= 2);
  for (let i = 1; i < times.length; i++) assert.ok(times[i] - times[i - 1] >= 0.79, `gap ${times[i] - times[i - 1]}`);
});
