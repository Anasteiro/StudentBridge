import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const { parseCourseContext, renderCourseCrumb, courseFileOptions } = require("../app.js");

test("parseCourseContext validates IDs and builds back-to-course link", () => {
  const ctx = parseCourseContext("?resource=abc123&name=%CE%A3%CE%B7%CE%BC%CE%B5%CE%B9%CF%8E%CF%83%CE%B5%CE%B9%CF%82&course=c42&course_title=%CE%93%CF%81%CE%B1%CE%BC%CE%BC%CE%B9%CE%BA%CE%AE");
  assert.equal(ctx.resource, "abc123");
  assert.equal(ctx.course, "c42");
  assert.equal(ctx.courseTitle, "Γραμμική");
  assert.equal(ctx.name, "Σημειώσεις");
  assert.equal(ctx.backUrl, "/library?course=c42");

  // Rejects unsafe IDs
  const bad = parseCourseContext("?resource=../../etc&course=<script>");
  assert.equal(bad.resource, null);
  assert.equal(bad.course, null);
  assert.equal(bad.backUrl, "/library");
});

test("renderCourseCrumb builds 'Τα μαθήματά μου › <μάθημα> › <αρχείο>' and escapes HTML", () => {
  const html = renderCourseCrumb({
    resource: "r1",
    course: "c1",
    courseTitle: "Γραμμική <Άλγεβρα>",
    name: "Διάλεξη 1.pdf",
    backUrl: "/library?course=c1",
  });
  assert.match(html, /href="\/library">Τα μαθήματά μου<\/a>/);
  assert.match(html, /href="\/library\?course=c1">Γραμμική &lt;Άλγεβρα&gt;<\/a>/);
  assert.match(html, /aria-current="page">Διάλεξη 1\.pdf<\/span>/);
  assert.doesNotMatch(html, /<Άλγεβρα>/);
});

test("courseFileOptions filters convertible files and marks current resource selected", () => {
  const opts = courseFileOptions([
    { id: "1", kind: "file", filename: "slides.pdf", title: "Διαφάνειες 1" },
    { id: "2", kind: "video", filename: "vid.mp4", title: "Βίντεο" },
    { id: "3", kind: "file", filename: "notes.pptx", title: "Σημειώσεις 2" },
    { id: "4", kind: "file", filename: "archive.zip", title: "ZIP" },
  ], "3");
  assert.equal(opts.length, 2);
  assert.deepEqual(opts.map(o => [o.id, o.selected]), [["1", false], ["3", true]]);
});

test("ClearNotes HTML includes breadcrumb, back-to-course link, and other-file selector", () => {
  const html = fs.readFileSync(path.join(WEB, "index.html"), "utf8");
  assert.match(html, /id="cn-crumb"/);
  assert.match(html, /id="back-course"[^>]*>← Πίσω στο μάθημα/);
  assert.match(html, /id="other-file"/);
  assert.match(html, /Άλλο αρχείο του μαθήματος/);
});

test("«Τι άλλαξε» panel: shown by default, hidden when the reader chose so, hidden in immersive until asked", async () => {
  const { viewState, reportLabel } = require("../app.js");
  assert.equal(viewState({}, { on: false }).report, true);
  assert.equal(viewState({ report: false }, { on: false }).report, false);
  assert.deepEqual(viewState({ report: true }, { on: true, report: false }), { immersive: true, report: false });
  assert.equal(viewState({ report: false }, { on: true, report: true }).report, true);
  assert.equal(reportLabel(true, false), "Απόκρυψη «Τι άλλαξε»");
  assert.equal(reportLabel(false, false), "Εμφάνιση «Τι άλλαξε»");
});

test("ClearNotes result has a labelled panel toggle and a full-screen view with a visible exit", () => {
  const html = fs.readFileSync(path.join(WEB, "index.html"), "utf8");
  assert.match(html, /id="toggle-report"[^>]*aria-controls="cn-report"[^>]*aria-expanded="true"/);
  assert.match(html, /<aside[^>]*id="cn-report"/);
  assert.match(html, /id="immersive"[^>]*aria-pressed="false"/);
  assert.match(html, /id="immersive-exit"[^>]*>Έξοδος από πλήρη οθόνη/);
  assert.match(html, /id="cn-live"[^>]*role="status"/);
});
