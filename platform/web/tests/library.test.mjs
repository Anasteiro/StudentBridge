import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { itemRow, groupCourseItems, renderFoldersHtml } = require("../library.js");

test("UX6: itemRow drops 'Στην πηγή' link and shows ClearNotes primary action", () => {
  const html = itemRow({
    id: "r1",
    kind: "file",
    filename: "lec14.pdf",
    title: "Διάλεξη 14",
    size: 512000,
    source_url: "https://eclass.uoa.gr/modules/document/file.php/123",
  });
  assert.match(html, /Άνοιγμα στο ClearNotes/);
  assert.doesNotMatch(html, /Στην πηγή/);
});

test("UX6: multiple eClass folders render collapsed by default with counts; single folder opens", () => {
  const multi = renderFoldersHtml([
    { id: "1", kind: "file", filename: "a.pdf", title: "A", section: "Διαλέξεις" },
    { id: "2", kind: "file", filename: "b.pdf", title: "B", section: "Διαλέξεις" },
    { id: "3", kind: "file", filename: "c.pdf", title: "C", section: "Ασκήσεις" },
  ]);
  assert.match(multi, /<details class="folder" data-default-open="0">/);
  assert.match(multi, /2 αρχεία/);
  assert.match(multi, /1 αρχείο/);

  const single = renderFoldersHtml([
    { id: "1", kind: "file", filename: "a.pdf", title: "A", section: "Διαλέξεις" },
  ]);
  assert.match(single, /<details class="folder" open data-default-open="1">/);
});

test("UX6: groupCourseItems groups and sorts folders alphabetically", () => {
  const groups = groupCourseItems([
    { id: "1", section: "Εργασίες" },
    { id: "2", section: "Ασκήσεις" },
    { id: "3", section: "Εργασίες" },
  ]);
  assert.deepEqual(groups.map(g => g.name), ["Ασκήσεις", "Εργασίες"]);
  assert.equal(groups[1].items.length, 2);
});
