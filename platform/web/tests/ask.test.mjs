import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { fmtTime, renderAnswerHtml, renderAskResponse } = require("../ws-ask.js");

test("fmtTime formats seconds cleanly", () => {
  assert.equal(fmtTime(0), "0:00");
  assert.equal(fmtTime(754), "12:34");
  assert.equal(fmtTime(3665), "1:01:05");
});

test("renderAnswerHtml turns [n] markers into clickable chips for cue and block citations", () => {
  const cites = [
    { n: 1, kind: "cue", ref: "c1", text: "Ο διδάσκων εξηγεί το span.", start: 754, end: 770 },
    { n: 2, kind: "block", ref: "s3-b2", text: "Γραμμική ανεξαρτησία", material: "Διαφάνειες" },
  ];
  const html = renderAnswerHtml("Στο [1] ορίζεται ο χώρος και στις σημειώσεις [2] υπάρχει παράδειγμα.", cites);
  assert.match(html, /data-cite-n="1"/);
  assert.match(html, /1 · 12:34/);
  assert.match(html, /data-cite-n="2"/);
  assert.match(html, /2 · Σημειώσεις/);
});

test("renderAskResponse escapes HTML and renders passages mode", () => {
  const html = renderAskResponse({
    mode: "passages",
    answer: "",
    note: "Μόνο αποσπάσματα <script>bad</script>",
    citations: [{ n: 1, kind: "cue", ref: "c0", text: "Δοκιμή", start: 65 }],
    ms: 1400,
  });
  assert.doesNotMatch(html, /<script>/);
  assert.match(html, /Τι λέει η διάλεξη/);
  assert.match(html, /Στο 1:05/);
});

test("renderAskResponse handles none mode honestly with optional citations", () => {
  const html = renderAskResponse({
    mode: "none",
    answer: "Δεν το βρίσκω σε αυτή τη διάλεξη.",
    citations: [],
    note: "",
    ms: 320,
  });
  assert.match(html, /Δεν το βρίσκω σε αυτή τη διάλεξη/);
});
