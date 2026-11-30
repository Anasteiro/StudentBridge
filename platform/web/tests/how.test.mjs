import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

test("how.html has Greek lang, local boundary, measured numbers, honest limits, and zero emoji", () => {
  const html = fs.readFileSync(path.join(WEB, "how.html"), "utf8");
  assert.match(html, /<html lang="el">/);
  assert.match(html, /Όλα σε αυτόν τον υπολογιστή \(127\.0\.0\.1\)/);
  // Measured numbers from platform/docs/MEASUREMENTS.md and signbridge/docs/MEASUREMENTS.md
  for (const num of [
    "7.469 → 2.572",
    "0,26–0,31 δ.",
    "2,1 GB GPU",
    "15,3 λεπτά",
    "789 τμήματα",
    "32%",
    "~1 δ.",
    "88–89%",
    "8–9/16",
    "1.400 νοήματα",
    "78,7%",
    "40,2%",
    "«?»",
    "0,14 δ.",
    "6,7 δ.",
    "0,0%",
    "2,1 δ.",
    "0,4 δ.",
    "1,2 δ.",
    "k ≥ 5",
    "platform/docs/MEASUREMENTS.md",
    "signbridge/docs/MEASUREMENTS.md",
  ]) {
    assert.ok(html.includes(num), `expected measured figure "${num}" in how.html`);
  }
  // Honesty limits: never claim 87.3% / 100% sign accuracy or "accurate ΕΝΓ"
  assert.match(html, /δεν αντικαθιστά διερμηνέα/);
  assert.match(html, /όχι γλωσσική ακρίβεια/);
  assert.doesNotMatch(html, /87[.,]3%|100[.,]?0?%|σωστή ΕΝΓ|ακριβής ΕΝΓ/);
  // Zero emoji
  assert.doesNotMatch(html, /[\u{1F300}-\u{1FAFF}]/u);
});

test("how.html is linked from shell rail footer and home footer", () => {
  for (const f of ["sb-shell.js", "home.html"]) {
    const src = fs.readFileSync(path.join(WEB, f), "utf8");
    assert.match(src, /href="\/how"/, `${f} should link to /how`);
  }
});
