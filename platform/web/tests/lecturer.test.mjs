import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const { groupFindingsByPage, renderSlideReport, SIMULATED_COHORT, renderSimulatedCohort } = require("../lecturer.js");

test("Hard Rule 7: lecturer page never fetches /api/insights or reveals student profiles/feedback", () => {
  const html = fs.readFileSync(path.join(WEB, "insights.html"), "utf8");
  const js = fs.readFileSync(path.join(WEB, "lecturer.js"), "utf8");
  assert.doesNotMatch(html + js, /\/api\/insights/);
  assert.doesNotMatch(html + js, /recent_feedback/);
  assert.match(html, /τουλάχιστον 5 φοιτητές/);
  const settingsHtml = fs.readFileSync(path.join(WEB, "settings.html"), "utf8");
  const settingsJs = fs.readFileSync(path.join(WEB, "settings.js"), "utf8");
  assert.match(settingsHtml, /Η ποιότητα του ClearNotes σε αυτόν τον υπολογιστή \(μόνο εσύ το βλέπεις\)/);
  assert.doesNotMatch(settingsJs, /recent_feedback/);
});

test("groupFindingsByPage sorts whole-file (page 0) first then ascending pages", () => {
  const groups = groupFindingsByPage([
    { page: 5, kind: "long_sentence" },
    { page: 0, kind: "scanned" },
    { page: 2, kind: "no_title" },
    { page: 5, kind: "heavy_slide" },
  ]);
  assert.deepEqual(groups.map(g => g.page), [0, 2, 5]);
  assert.equal(groups[2].items.length, 2);
});

test("renderSlideReport always shows method, renders first to-do list with page chips, and escapes HTML", () => {
  const html = renderSlideReport({
    name: "Διάλεξη_14_<script>.pptx",
    pages: 24,
    counts: { image_no_alt: 3, small_font: 2 },
    first: [
      { kind: "image_no_alt", title: "Εικόνα χωρίς περιγραφή.", fix: "Δεξί κλικ -> Εναλλακτικό κείμενο.", pages: [3, 7, 11], count: 3 },
      { kind: "small_font", title: "Πολύ μικρά γράμματα.", fix: "Αύξησε το μέγεθος σε >=18 pt.", pages: [7], count: 2 },
    ],
    findings: [
      { page: 3, kind: "image_no_alt", title: "Εικόνα χωρίς περιγραφή.", fix: "Πρόσθεσε περιγραφή.", detail: "", severity: 1 },
      { page: 7, kind: "small_font", title: "Πολύ μικρά γράμματα.", fix: "Αύξησε το μέγεθος.", detail: "12 pt <b>x</b>", severity: 2 },
    ],
    reading: { words_per_sentence: 18.5 },
    images_checked: false,
    method: "Έλεγχος με κώδικα. Σε αυτό το PDF δεν ελέγχθηκαν οι εικόνες.",
  });
  assert.doesNotMatch(html, /<script>/);
  assert.doesNotMatch(html, /<b>x<\/b>/);
  assert.match(html, /Όρια του ελέγχου:/);
  assert.match(html, /δεν ελέγχθηκαν οι εικόνες/);
  assert.match(html, /Τι να διορθώσεις πρώτα/);
  assert.match(html, /data-lec-page="3"/);
  assert.match(html, /Σελ\. 7/);
  assert.match(html, /id="lec-page-7"/);
  assert.match(html, /18\.5 λέξεις\/πρόταση/);
});

test("renderSlideReport handles zero findings cleanly while still displaying method limits", () => {
  const html = renderSlideReport({
    name: "clean.pdf",
    pages: 5,
    counts: {},
    first: [],
    findings: [],
    reading: {},
    images_checked: false,
    method: "Έλεγχος με κώδικα. Δεν ελέγχθηκαν οι εικόνες.",
  });
  assert.match(html, /Δεν βρέθηκαν προβλήματα στους αυτόματους ελέγχους/);
  assert.match(html, /Δεν ελέγχθηκαν οι εικόνες/);
});

test("R2-6: simulated k>=5 cohort shows groups >=5, strictly hides counts <5, and labels simulation honestly", () => {
  const html = fs.readFileSync(path.join(WEB, "insights.html"), "utf8");
  assert.match(html, /Παράδειγμα με φανταστικά δεδομένα/);
  assert.match(html, /ΠΡΟΣΟΜΟΙΩΣΗ/);
  assert.match(html, /όχι πραγματικοί φοιτητές/);
  assert.match(html, /k ≥ 5/);

  const out = renderSimulatedCohort(SIMULATED_COHORT, 5);
  assert.match(out, /9 φοιτητές/);
  assert.match(out, /7 φοιτητές/);
  assert.match(out, /5 φοιτητές/);
  assert.match(out, /Κρύβεται \(&lt; 5\)/);
  assert.match(out, /Ενδεικτική προσομοίωση/);
  // Must never leak exact counts (< 5) of suppressed groups
  const custom = renderSimulatedCohort({
    total: 50,
    kMin: 5,
    groups: [
      { id: "a", label: "Ομάδα Α", count: 8 },
      { id: "b", label: "Ομάδα Β", count: 4 },
      { id: "c", label: "Ομάδα Γ", count: 1 },
    ],
  }, 5);
  assert.match(custom, /8 φοιτητές/);
  assert.doesNotMatch(custom, /4 φοιτητ|1 φοιτητ|width:8%|width:2%/);
  assert.equal((custom.match(/Κρύβεται \(&lt; 5\)/g) || []).length, 2);
});
