import test from "node:test";
import assert from "node:assert/strict";
import {
  STORAGE_KEY,
  VERDICTS,
  loadReviews,
  saveReviews,
  recordReview,
  summarizeReviews,
  exportCsv,
  filterSignerRows,
  parsePriorityList,
  applyPriorityList,
} from "../signer_review.js";

function memoryStorage() {
  const data = new Map();
  return {
    getItem: (k) => (data.has(k) ? data.get(k) : null),
    setItem: (k, v) => data.set(k, String(v)),
  };
}

test("records good / wrong / unclear verdicts and notes locally", () => {
  const st = memoryStorage();
  let map = loadReviews(st);
  map = recordReview(map, { id: "no", gloss: "ΟΧΙ", verdict: "good", note: "καθαρό", reviewer: "Μαρία", now: "2026-11-24T15:00:00Z" });
  map = recordReview(map, { id: "board", gloss: "ΠΙΝΑΚΑΣ", verdict: "wrong", note: "λάθος χειρομορφή", now: "2026-11-24T15:01:00Z" });
  map = recordReview(map, { id: "ds-27", gloss: "ΜΟΝΟΣ", verdict: "unclear", note: "πολύ γρήγορο, \"θολό\"", now: "2026-11-24T15:02:00Z" });
  assert.equal(saveReviews(st, map), true);
  assert.ok(st.getItem(STORAGE_KEY));

  const reloaded = loadReviews(st);
  assert.equal(reloaded.no.verdict, "good");
  assert.equal(reloaded.board.verdict, "wrong");
  assert.equal(reloaded["ds-27"].verdict, "unclear");
  assert.deepEqual(summarizeReviews(reloaded), { total: 3, good: 1, close: 0, wrong: 1, unclear: 1 });
  map = recordReview(map, { id: "near", gloss: "ΚΟΝΤΑ", verdict: "close", note: "λάθος κίνηση", now: "2026-11-24T15:03:00Z" });
  assert.deepEqual(summarizeReviews(map), { total: 4, good: 1, close: 1, wrong: 1, unclear: 1 });
});

test("rejects unknown verdicts", () => {
  assert.throws(() => recordReview({}, { id: "no", verdict: "perfect" }), /invalid verdict/);
  assert.ok(VERDICTS.good && VERDICTS.wrong && VERDICTS.unclear);
});

test("exports RFC-4180 CSV with UTF-8 BOM and Greek labels", () => {
  let map = {};
  map = recordReview(map, { id: "no", gloss: "ΟΧΙ", verdict: "good", note: "εντάξει", reviewer: "Κώστας", now: "2026-11-24T15:00:00Z" });
  map = recordReview(map, { id: "board", gloss: "ΠΙΝΑΚΑΣ", verdict: "unclear", note: "με κόμμα, και \"εισαγωγικά\"\nδεύτερη γραμμή", now: "2026-11-24T15:01:00Z" });
  const csv = exportCsv(map);
  assert.ok(csv.startsWith("\uFEFFsign_id,gloss,verdict,verdict_el,note,reviewer,updated_at\r\n"));
  assert.ok(csv.includes("no,ΟΧΙ,good,Καλό,εντάξει,Κώστας,2026-11-24T15:00:00Z"));
  assert.ok(csv.includes('board,ΠΙΝΑΚΑΣ,unclear,Ασαφές,"με κόμμα, και ""εισαγωγικά""\nδεύτερη γραμμή",,2026-11-24T15:01:00Z'));
});

test("filters sign rows by Deaf signer review state and puts mechanically repaired first", () => {
  const rows = [
    { id: "a", repaired: null },
    { id: "b", repaired: { tool: "repair_poses-1", ops: ["clamp_joints"] } },
    { id: "c", repaired: null },
    { id: "d", repaired: { tool: "repair_poses-1", ops: ["stabilize_bones"] } },
  ];
  const reviews = { a: { verdict: "good" }, b: { verdict: "wrong" }, c: { verdict: "unclear" } };
  assert.deepEqual(filterSignerRows(rows, reviews, "all").map((r) => r.id), ["b", "d", "a", "c"]);
  assert.deepEqual(filterSignerRows(rows, reviews, "repaired").map((r) => r.id), ["b", "d"]);
  assert.deepEqual(filterSignerRows(rows, reviews, "unrated").map((r) => r.id), ["d"]);
  assert.deepEqual(filterSignerRows(rows, reviews, "rated").map((r) => r.id), ["b", "a", "c"]);
  assert.deepEqual(filterSignerRows(rows, reviews, "flagged").map((r) => r.id), ["b", "c"]);
  assert.deepEqual(filterSignerRows(rows, reviews, "good").map((r) => r.id), ["a"]);
});

test("parsePriorityList and applyPriorityList order rows by review_top100 JSON rank", () => {
  const parsed = { items: [{ id: "c", rank: 1, count: 42 }, { id: "a", rank: 2, count: 19 }, { id: "missing", rank: 3, count: 5 }] };
  const list = parsePriorityList(parsed);
  assert.equal(list.length, 3);
  const rows = [{ id: "a" }, { id: "b" }, { id: "c" }];
  const out = applyPriorityList(rows, list);
  assert.deepEqual(out.map((r) => r.id), ["c", "a"]);
  assert.equal(out[0]._priorityRank, 1);
  assert.equal(out[0]._priorityCount, 42);
  assert.deepEqual(filterSignerRows(rows, {}, "all", list).map((r) => r.id), ["c", "a"]);
});
