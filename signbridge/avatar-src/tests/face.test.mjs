import test from "node:test";
import assert from "node:assert/strict";
import { ARKIT, frameChannels, grammarChannels, composeFace, easeChannels, mouthShapes, toVroid, toPresets,
  faceRig, faceOutput } from "../face.js";

test("a recorded face frame becomes ARKit channels, with the gain and clamped to 0..1", () => {
  const c = frameChannels({ f: [0.4, 0.9, 0.1] }, ["jawOpen", "cheekPuff", "eyeBlinkLeft"]);
  assert.equal(c.jawOpen, 0.6000000000000001);
  assert.equal(c.cheekPuff, 1);                       // 0.9 * 1.4 clamped
  assert.equal(c.eyeBlinkLeft, 0.1);
  assert.equal(frameChannels({ f: [0.1] }, ["a", "b"]), null);   // wrong length: not trusted
  assert.equal(frameChannels({}, ["a"]), null);
});

test("old Kalidokit frames still drive the face through the same channels", () => {
  const c = frameChannels({ e: { aa: 0.5, blink: 1, surprised: 0.3 } });
  assert.equal(c.jawOpen, 0.5);
  assert.equal(c.eyeBlinkLeft, 1);
  assert.equal(c.browInnerUp, 0.3);
});

test("grammar brows: raised for a positive marker, drawn down for a negative one, nothing for none", () => {
  const up = grammarChannels({ brow: 1 }), down = grammarChannels({ brow: -1 });
  assert.ok(up.browInnerUp > 0.5 && up.browOuterUpLeft > 0.5 && up.browDownLeft === 0);
  assert.ok(down.browDownLeft > 0.5 && down.browOuterUpLeft === 0);
  assert.equal(grammarChannels({ head: "shake" }), null);
  assert.equal(grammarChannels(null), null);
});

test("layers: the mouth stays the sign's own, the brows are the grammar's while it is held", () => {
  const lexical = { jawOpen: 0.5, browDownLeft: 0.7, browDownRight: 0.7 };
  const face = composeFace({ lexical, grammar: grammarChannels({ brow: 1 }) });
  assert.equal(face.jawOpen, 0.5);                    // mouthing untouched
  assert.equal(face.browDownLeft, 0);                 // the sign's frown gives way to the question's raised brows
  assert.ok(face.browInnerUp > 0.5);
  const plain = composeFace({ lexical });
  assert.equal(plain.browDownLeft, 0.7);              // no grammar: the sign's own brows
});

test("idle blink only when the recording is not blinking already", () => {
  assert.equal(composeFace({ lexical: {}, blink: 0.8 }).eyeBlinkLeft, 0.8);
  assert.equal(composeFace({ lexical: { eyeBlinkLeft: 0.9, eyeBlinkRight: 0.9 }, blink: 0.2 }).eyeBlinkLeft, 0.9);
});

test("easing moves towards the target and lets released channels fall back to zero", () => {
  const a = easeChannels({}, { jawOpen: 1 }, 0.5);
  assert.equal(a.jawOpen, 0.5);
  const b = easeChannels(a, {}, 0.5);
  assert.equal(b.jawOpen, 0.25);
  let c = b;
  for (let i = 0; i < 20; i++) c = easeChannels(c, {}, 0.5);
  assert.equal(c.jawOpen, undefined);
});

test("mouth shapes: open is A, rounded-open is O, rounded-closed is U, spread is I", () => {
  assert.ok(mouthShapes({ jawOpen: 0.8 }).A > 0.7);
  const o = mouthShapes({ jawOpen: 0.5, mouthFunnel: 0.8 });
  assert.ok(o.O > o.A);
  const u = mouthShapes({ mouthPucker: 0.9 });
  assert.ok(u.U > 0.8 && u.A === 0);
  assert.ok(mouthShapes({ mouthStretchLeft: 0.6, mouthStretchRight: 0.6 }).I > 0.5);
});

test("VRoid output raises only the brows for a question, not the whole-face 'surprised'", () => {
  const out = toVroid(composeFace({ grammar: grammarChannels({ brow: 1 }) }));
  assert.ok(out.Fcl_BRW_Surprised > 0.5);
  assert.equal(out.Fcl_MTH_A, 0);
  assert.ok(out.Fcl_EYE_Surprised < 0.3);
  assert.equal(out.Fcl_BRW_Angry, 0);
});

test("preset fallback keeps whole-face presets mild", () => {
  const out = toPresets(composeFace({ grammar: grammarChannels({ brow: 1 }) }));
  assert.ok(out.surprised > 0 && out.surprised <= 0.6);
  assert.equal(out.aa, 0);
});

test("faceRig picks perfect-sync ARKit, then VRoid, then presets", () => {
  assert.equal(faceRig(ARKIT.map((k) => "Head." + k[0].toUpperCase() + k.slice(1))).mode, "arkit");
  const vroid = faceRig(["Face.M_F00_000_00_Fcl_BRW_Surprised".replace("M_F00_000_00_", ""), "Face.Fcl_MTH_A"]);
  assert.equal(vroid.mode, "vroid");
  assert.equal(vroid.resolve("Fcl_MTH_A"), "Face.Fcl_MTH_A");
  assert.equal(faceRig(["Body.a", "Body.b"]).mode, "presets");
  assert.equal(faceRig([]).mode, "presets");
});

test("ARKit output gives every channel, clamped", () => {
  const out = faceOutput("arkit", { jawOpen: 2, browInnerUp: 0.4 });
  assert.equal(Object.keys(out).length, ARKIT.length);
  assert.equal(out.jawOpen, 1);
  assert.equal(out.browInnerUp, 0.4);
});
