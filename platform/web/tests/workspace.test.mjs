import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const {
  UNCLEAR_LABEL,
  renderSignNote,
  orderMaterials,
  isPageSection,
  isTitleSlide,
  videoPlaceholderHtml,
  createSignerReconnector,
  createVideoRecovery,
} = require("../workspace.js");

test("R0-1 signer '?' caption message renders tooltip and aria-label in Greek", () => {
  const html = renderSignNote({ type: "caption", word: "?", reason: "unclear" }, false);
  assert.match(html, /title="Λέξη που δεν αναγνωρίστηκε καθαρά"/);
  assert.match(html, /aria-label="Λέξη που δεν αναγνωρίστηκε καθαρά"/);
  assert.match(html, /role="img"/);
  assert.match(html, />?</);
  assert.equal(UNCLEAR_LABEL, "Λέξη που δεν αναγνωρίστηκε καθαρά");
});

test("sb.done renders unclear '?' chips with tooltip/aria-label and escapes spelled words", () => {
  const html = renderSignNote({
    type: "sb.done",
    notes: [
      { word: "?", kind: "missing", reason: "unclear" },
      { word: "βάση", kind: "sign" },
      { word: "<script>", kind: "spelled" },
    ],
  }, true);
  assert.match(html, /Λέξη που δεν αναγνωρίστηκε καθαρά/);
  assert.doesNotMatch(html, /<script>/);
  assert.match(html, /&lt;script&gt;/);
  assert.doesNotMatch(html, /βάση/);
});

test("workspace.html includes accessible '?' indicator inside signer pane", () => {
  const html = fs.readFileSync(path.join(WEB, "workspace.html"), "utf8");
  assert.match(html, /id="signpane"[\s\S]*title="Λέξη που δεν αναγνωρίστηκε καθαρά"/);
  assert.match(html, /id="signpane"[\s\S]*aria-label="Λέξη που δεν αναγνωρίστηκε καθαρά"/);
});

test("orderMaterials ranks alignment.materials[0] primary deck first over earlier course files", () => {
  const mats = [
    { id: "gen", title: "Γραμμική Άλγεβρα σε Σχήματα", primary: false },
    { id: "d3", title: "3. Διάλεξη 3", primary: true },
    { id: "d14", title: "Διάλεξη 14", primary: true },
  ];
  const res = orderMaterials(mats, ["d14", "d3"]);
  assert.deepEqual(res.ordered.map(m => m.id), ["d14", "d3", "gen"]);
  assert.equal(res.firstPrimary.id, "d14");
});

test("isTitleSlide detects single-block Page 1 cover slides and isPageSection detects quiet page labels", () => {
  assert.equal(isPageSection("Σελίδα 1"), true);
  assert.equal(isPageSection("Σελίδες 2–4"), true);
  assert.equal(isPageSection("Γραμμική Ανεξαρτησία"), false);

  assert.equal(isTitleSlide([
    { block_id: "b0", kind: "paragraph", section: "Σελίδα 1", text: "Γραμμική Άλγεβρα · Δέκατη Τέταρτη Διάλεξη · Βασίλειος Νάκος" },
    { block_id: "b1", kind: "paragraph", section: "Σελίδες 2–4", text: "Έστω διανυσματικός χώρος V..." },
  ]), true);

  // Page 1 with actual equations is NOT treated as a cover slide
  assert.equal(isTitleSlide([
    { block_id: "b0", kind: "paragraph", section: "Σελίδα 1", text: "Έστω c1a1 + c2a2 = 0 για κάθε v ∈ V." },
    { block_id: "b1", kind: "paragraph", section: "Σελίδα 2", text: "Συνέχεια." },
  ]), false);
});

test("videoPlaceholderHtml renders calm Greek placeholders for loading, offline/expired, and external video", () => {
  const loading = videoPlaceholderHtml("loading", "Γραμμική Άλγεβρα <K03>", "https://uniflix.uoa.gr/x");
  assert.match(loading, /Φόρτωση βίντεο από το Uniflix ΕΚΠΑ/);
  assert.doesNotMatch(loading, /<K03>/);

  const offline = videoPlaceholderHtml("offline", "Γραμμική Άλγεβρα (K03)", "https://uniflix.uoa.gr/x");
  assert.match(offline, /έληξε ή δεν υπάρχει σύνδεση/);
  assert.match(offline, /id="vid-retry"/);
  assert.match(offline, /Άνοιγμα στο Uniflix/);

  const ext = videoPlaceholderHtml("external", "Διάλεξη 1", "https://delos.uoa.gr/x");
  assert.match(ext, /Βίντεο στην πηγή/);
});

test("createSignerReconnector polls fake status sequence [false, false, true] and reconnects once without reload", async () => {
  const seq = [
    { available: false },
    { available: false },
    { available: true, embed: "http://127.0.0.1:8000/embed" },
  ];
  let checks = 0;
  let reconnected = null;
  const scheduled = [];
  const rec = createSignerReconnector({
    intervalMs: 5000,
    setTimer: (fn, ms) => { scheduled.push({ fn, ms }); return scheduled.length; },
    clearTimer: () => {},
    checkSign: async () => seq[checks++] || { available: false },
    onAvailable: (st) => { reconnected = st; },
  });

  rec.start();
  assert.equal(rec.isActive(), true);
  assert.equal(scheduled.length, 1);
  assert.equal(scheduled[0].ms, 5000);

  // Poll 1 -> false
  scheduled.shift().fn();
  await new Promise(r => setImmediate(r));
  assert.equal(reconnected, null);
  assert.equal(rec.isActive(), true);
  assert.equal(scheduled.length, 1);

  // Poll 2 -> false
  scheduled.shift().fn();
  await new Promise(r => setImmediate(r));
  assert.equal(reconnected, null);
  assert.equal(scheduled.length, 1);

  // Poll 3 -> true -> reconnects and stops polling
  scheduled.shift().fn();
  await new Promise(r => setImmediate(r));
  assert.equal(reconnected?.embed, "http://127.0.0.1:8000/embed");
  assert.equal(rec.isActive(), false);
  assert.equal(scheduled.length, 0);
});

test("createVideoRecovery retries once via GET /api/lessons/{id} preserving time/play state, then falls back on 2nd error", async () => {
  let fetched = 0;
  let resumed = null;
  let gaveUp = 0;
  const rec = createVideoRecovery({
    fetchLesson: async () => {
      fetched++;
      return { video: { src: "https://uniflix.uoa.gr/fresh.mp4" } };
    },
    onResume: (src, at, playing) => { resumed = { src, at, playing }; },
    onGiveUp: () => { gaveUp++; },
  });

  // First error -> auto-recovers with fresh src at exact timestamp + playing state
  const ok1 = await rec.handleError(142.5, true);
  assert.equal(ok1, true);
  assert.equal(fetched, 1);
  assert.deepEqual(resumed, { src: "https://uniflix.uoa.gr/fresh.mp4", at: 142.5, playing: true });
  assert.equal(gaveUp, 0);

  // Second error without manual reset -> gives up to calm placeholder
  const ok2 = await rec.handleError(142.5, true);
  assert.equal(ok2, false);
  assert.equal(fetched, 1);
  assert.equal(gaveUp, 1);

  // Manual retry resets flag and allows fresh recovery
  rec.reset();
  const ok3 = await rec.handleError(142.5, false);
  assert.equal(ok3, true);
  assert.equal(fetched, 2);
});

test("#t= in the study-space address opens the lecture at that second (demo link)", () => {
  const { startFromHash } = require("../workspace.js");
  assert.equal(startFromHash("#t=597"), 597);
  assert.equal(startFromHash("#t=9:57"), 597);
  assert.equal(startFromHash("#x=1&t=60"), 60);
  assert.equal(startFromHash(""), 0);
  assert.equal(startFromHash("#t=abc"), 0);
  assert.equal(startFromHash("#t=999999"), 0);
});

test("cueIndexAt signs ready progressive cues and ignores future unprocessed timestamps", () => {
  const { cueIndexAt } = require("../workspace.js");
  const cues = [
    { start: 1.0, end: 3.0, text: "Πρώτη" },
    { start: 5.0, end: 8.0, text: "Δεύτερη" },
  ];
  assert.equal(cueIndexAt(cues, 0.5, true), -1);
  assert.equal(cueIndexAt(cues, 2.0, true), 0);
  assert.equal(cueIndexAt(cues, 6.0, true), 1);
  // Scrubbing well past the 15% processed region does not replay the last processed cue
  assert.equal(cueIndexAt(cues, 20.0, true), -1);
  // Once complete (partial = false), normal end-of-lecture behavior stays unchanged
  assert.equal(cueIndexAt(cues, 20.0, false), 1);
});
