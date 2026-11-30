import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const { cleanLessonTitle, lessonByline, lessonSubline, lessonBits } = require("../home.js");

test("cleanLessonTitle removes trailing (μέρος N) suffix like workspace header", () => {
  assert.equal(
    cleanLessonTitle({ title: "Γραμμική Άλγεβρα (K03) (μέρος 2)", course_title: "Γραμμική Άλγεβρα (K03)" }),
    "Γραμμική Άλγεβρα (K03)"
  );
  assert.equal(
    cleanLessonTitle({ title: "Διάλεξη 4: Ιδιοτιμές", course_title: "Γραμμική Άλγεβρα (K03)" }),
    "Διάλεξη 4: Ιδιοτιμές"
  );
});

test("lessonByline and lessonSubline show lecturer, formatted date, and part cleanly", () => {
  const l = {
    title: "Γραμμική Άλγεβρα (K03) (μέρος 2)",
    course_title: "Γραμμική Άλγεβρα (K03)",
    lecturers: ["Πάκος Βασίλειος"],
    date: "2026-11-19",
    part: 2,
    material_resource_ids: ["a", "b"],
    video: { kind: "uniflix" },
  };
  const by = lessonByline(l);
  assert.match(by, /^Πάκος Βασίλειος · /);
  assert.match(by, /2026 · μέρος 2$/);
  // Same course_title as cleaned title -> don't repeat course_title in subline
  assert.equal(lessonSubline(l), by);
  assert.equal(lessonBits(l), "2 αρχεία · βίντεο Uniflix");

  // Distinct lecture title -> keep course_title before byline
  const distinct = { ...l, title: "Ιδιοτιμές και ιδιοδιανύσματα (μέρος 1)", part: 1 };
  assert.match(lessonSubline(distinct), /^Γραμμική Άλγεβρα \(K03\) · Πάκος Βασίλειος · .* · μέρος 1$/);
});

test("newcomer empty Home offers one clear next-step welcome card and Library empty offers direct demo/upload actions", () => {
  const homeHtml = fs.readFileSync(path.join(WEB, "home.html"), "utf8");
  assert.match(homeHtml, /id="welcome-first"/);
  assert.match(homeHtml, /id="demo"[^>]*>Άνοιγμα δοκιμαστικού μαθήματος/);
  const libHtml = fs.readFileSync(path.join(WEB, "library.html"), "utf8");
  assert.match(libHtml, /id="demo-empty"[^>]*>Φόρτωση δοκιμαστικών μαθημάτων/);
  assert.match(libHtml, /id="upload-empty"/);
});
