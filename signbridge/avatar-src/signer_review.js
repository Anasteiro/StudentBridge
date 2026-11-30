// Local-only Deaf signer review store & CSV exporter (card S12).
// Pure functions + storage adapter so everything runs offline, never auto-approves lexicon.json,
// and can be tested directly in Node without a browser.

export const STORAGE_KEY = "sb_deaf_signer_review_v1";

export const VERDICTS = {
  good: { id: "good", label: "Καλό", short: "✓ Καλό", key: "1" },
  close: { id: "close", label: "Κατανοητό (θέλει διόρθωση)", short: "~ Κατανοητό", key: "4" },
  wrong: { id: "wrong", label: "Λάθος", short: "✗ Λάθος", key: "2" },
  unclear: { id: "unclear", label: "Ασαφές", short: "? Ασαφές", key: "3" },
};

export function loadReviews(storage) {
  if (!storage) return {};
  try {
    const raw = storage.getItem(STORAGE_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : {};
  } catch {
    return {};
  }
}

export function saveReviews(storage, map) {
  if (!storage) return false;
  try {
    storage.setItem(STORAGE_KEY, JSON.stringify(map || {}));
    return true;
  } catch {
    return false;
  }
}

export function recordReview(map, { id, gloss = "", verdict, note = "", reviewer = "", now = null }) {
  if (!id) throw new Error("sign id is required");
  if (verdict && !VERDICTS[verdict]) throw new Error(`invalid verdict: ${verdict}`);
  const prev = (map && map[id]) || {};
  const nextVerdict = verdict !== undefined ? verdict : (prev.verdict || "");
  const next = { ...map };
  next[id] = {
    id: String(id),
    gloss: String(gloss || prev.gloss || ""),
    verdict: nextVerdict,
    note: String(note ?? prev.note ?? ""),
    reviewer: String(reviewer ?? prev.reviewer ?? ""),
    updated_at: now || new Date().toISOString(),
  };
  return next;
}

export function summarizeReviews(map) {
  const counts = { total: 0, good: 0, close: 0, wrong: 0, unclear: 0 };
  for (const entry of Object.values(map || {})) {
    if (!entry || !entry.verdict || !VERDICTS[entry.verdict]) continue;
    counts.total += 1;
    counts[entry.verdict] += 1;
  }
  return counts;
}

export function csvCell(val) {
  const s = String(val ?? "");
  if (/[",\r\n]/.test(s)) return `"${s.replace(/"/g, '""')}"`;
  return s;
}

export function exportCsv(map) {
  const header = ["sign_id", "gloss", "verdict", "verdict_el", "note", "reviewer", "updated_at"];
  const rows = [header.join(",")];
  const entries = Object.values(map || {})
    .filter((e) => e && e.id && (e.verdict || (e.note && e.note.trim())))
    .sort((a, b) => String(a.id).localeCompare(String(b.id)));
  for (const e of entries) {
    const label = VERDICTS[e.verdict] ? VERDICTS[e.verdict].label : "";
    rows.push([
      e.id,
      e.gloss || "",
      e.verdict || "",
      label,
      e.note || "",
      e.reviewer || "",
      e.updated_at || "",
    ].map(csvCell).join(","));
  }
  // UTF-8 BOM so Windows Excel displays Greek text cleanly
  return "\uFEFF" + rows.join("\r\n") + "\r\n";
}

export function sortForSignerReview(rows) {
  return [...(rows || [])].sort((a, b) => Number(Boolean(b && b.repaired)) - Number(Boolean(a && a.repaired)));
}

export function filterSignerRows(rows, reviews, mode, priorityList = null) {
  const base = priorityList && priorityList.length ? applyPriorityList(rows, priorityList) : sortForSignerReview(rows);
  if (!mode || mode === "all") return base;
  return base.filter((r) => {
    if (mode === "repaired") return Boolean(r && r.repaired);
    const rev = reviews && reviews[r.id];
    const v = rev && rev.verdict;
    if (mode === "unrated") return !v;
    if (mode === "rated") return Boolean(v);
    if (mode === "flagged") return v === "wrong" || v === "unclear" || v === "close";
    return v === mode;
  });
}

// Parse a review_top100_*.json file (or bare array of ids/objects) into ordered { id, rank, count } items.
export function parsePriorityList(parsed) {
  const raw = Array.isArray(parsed) ? parsed : (parsed && (parsed.items || parsed.signs));
  if (!Array.isArray(raw)) return [];
  const out = [];
  const seen = new Set();
  for (let i = 0; i < raw.length; i++) {
    const it = raw[i];
    const id = typeof it === "string" ? it : (it && it.id);
    if (!id || seen.has(id)) continue;
    seen.add(id);
    out.push({
      id: String(id),
      rank: (it && Number.isFinite(Number(it.rank))) ? Number(it.rank) : (i + 1),
      count: (it && Number.isFinite(Number(it.count))) ? Number(it.count) : null,
    });
  }
  return out;
}

// Filter & sort rows to match a loaded priority list (e.g. review_top100_20261125.json) in exact rank order.
export function applyPriorityList(rows, priorityItems) {
  if (!priorityItems || !priorityItems.length) return sortForSignerReview(rows);
  const byId = new Map((rows || []).map((r) => [r.id, r]));
  const out = [];
  for (const it of priorityItems) {
    const row = byId.get(it.id);
    if (row) out.push({ ...row, _priorityRank: it.rank, _priorityCount: it.count });
  }
  return out;
}
