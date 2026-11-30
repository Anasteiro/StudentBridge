import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const SP = require("../../server/unibridge/assets/reader_tts.js");

const v = (name, lang, local = true, uri = name) => ({ name, lang, localService: local, voiceURI: uri });

test("splitLong keeps short sentences and splits long ones at natural breaks under the limit", () => {
  assert.deepEqual(SP.splitLong("Ένας γράφος."), ["Ένας γράφος."]);
  const long = ("Ο βαθμός μιας κορυφής είναι ο αριθμός των ακμών, ").repeat(8) + "τέλος.";
  const parts = SP.splitLong(long, 120);
  assert.ok(parts.length > 1);
  parts.forEach((p) => assert.ok(p.length <= 120, p.length));
  assert.equal(parts.join(" ").replace(/\s+/g, " "), long.replace(/\s+/g, " ").trim());
  const noSpace = "α".repeat(300);
  assert.ok(SP.splitLong(noSpace, 100).every((p) => p.length <= 100));
  assert.deepEqual(SP.splitLong("   "), []);
});

test("online voices are never used (privacy), local Greek voices come first", () => {
  const voices = [v("Google ελληνικά", "el-GR", false), v("Microsoft David", "en-US"), v("Microsoft Stefanos", "el-GR")];
  const usable = SP.usableVoices(voices).map((x) => x.name);
  assert.deepEqual(usable, ["Microsoft Stefanos", "Microsoft David"]);
  assert.equal(SP.chooseVoice(voices).name, "Microsoft Stefanos");
  assert.equal(SP.chooseVoice(voices, "Microsoft David").name, "Microsoft David");
  assert.equal(SP.chooseVoice(voices, "Google ελληνικά").name, "Microsoft Stefanos", "a saved online voice is not honoured");
});

test("voiceStatus explains a missing Greek voice and prefers the offline server voice", () => {
  assert.equal(SP.voiceStatus([v("Stefanos", "el-GR")], false).engine, "system");
  const onlyOnline = SP.voiceStatus([v("Google ελληνικά", "el-GR", false), v("David", "en-US")], false);
  assert.match(onlyOnline.text, /online/);
  assert.match(onlyOnline.tip, /Προσθήκη φωνών/);
  assert.equal(SP.voiceStatus([v("David", "en-US")], true).engine, "server");
  const none = SP.voiceStatus([v("David", "en-US")], false);
  assert.equal(none.engine, "system");
  assert.match(none.text, /Δεν υπάρχει ελληνική φωνή/);
  assert.equal(SP.voiceStatus([], false).engine, null);
});

function fakeEngine() {
  const e = { said: [], pending: null, cancels: 0 };
  e.speak = (text, opts, done) => { e.said.push([text, opts.rate]); e.pending = done; };
  e.cancel = () => { e.cancels++; const d = e.pending; e.pending = null; if (d) d({ cancelled: true }); };
  e.finish = () => { const d = e.pending; e.pending = null; d(); };
  return e;
}
const items = [
  { text: "Α1", section: 0 }, { text: "Α2", section: 0 },
  { text: "Β1", section: 1 }, { text: "Β2", section: 1 }, { text: "Γ1", section: 2 },
];

test("player: play, pause, resume (repeats the current sentence), stop", () => {
  const e = fakeEngine(), states = [];
  const p = SP.createPlayer(e, { onState: (s) => states.push(s.state + s.index) });
  p.load(items); p.setRate(1.4); p.play();
  assert.deepEqual(e.said, [["Α1", 1.4]]);
  e.finish();
  assert.equal(p.index, 1);
  p.pause();
  assert.equal(p.state, "paused");
  assert.equal(e.said.length, 2, "a cancelled sentence does not advance");
  p.resume();
  assert.deepEqual(e.said.at(-1), ["Α2", 1.4]);
  p.stop();
  assert.equal(p.state, "idle");
});

test("player: sentence and section navigation, and the end of the document", () => {
  const e = fakeEngine(); let ended = 0;
  const p = SP.createPlayer(e, { onEnd: () => ended++ });
  p.load(items); p.play();
  p.next(); assert.equal(e.said.at(-1)[0], "Α2");
  p.nextSection(); assert.equal(e.said.at(-1)[0], "Β1");
  p.next(); p.prevSection(); assert.equal(e.said.at(-1)[0], "Β1", "first goes to the start of this section");
  p.prevSection(); assert.equal(e.said.at(-1)[0], "Α1", "then to the previous one");
  p.seekSection(2); assert.equal(e.said.at(-1)[0], "Γ1");
  e.finish();
  assert.equal(ended, 1);
  assert.equal(p.state, "idle");
});

test("player: a fatal engine error stops instead of racing through the document", () => {
  const e = fakeEngine(); const errors = [];
  const p = SP.createPlayer(e, { onError: (x) => errors.push(x) });
  p.load(items); p.play();
  const d = e.pending; e.pending = null; d({ fatal: true, message: "no voice" });
  assert.equal(p.state, "idle");
  assert.equal(e.said.length, 1);
  assert.equal(errors.length, 1);
});
