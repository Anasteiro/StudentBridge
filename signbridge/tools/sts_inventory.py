"""STS-1 Inventory: read-only scan of Spread the Sign Greek videos against SignBridge's library.

Usage (from signbridge/):
    python tools/sts_inventory.py --sts-dir "C:\\Users\\aanas\\PycharmProjects\\WelcomeScreen\\spreadthesign_greek_all"
    python tools/sts_inventory.py --sts-dir ... --report docs/STS_INVENTORY.md --plan-out server/signs/meta/runs/sts_inventory_plan.json

Never modifies the Spread the Sign folder and never overwrites existing library/pose data.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SERVER = ROOT / "server"
if str(SERVER) not in sys.path:
    sys.path.insert(0, str(SERVER))

import lemma  # noqa: E402
import matcher  # noqa: E402
import signcheck  # noqa: E402
import wordpolicy  # noqa: E402

DEFAULT_STS_DIR = Path(r"C:\Users\aanas\PycharmProjects\WelcomeScreen\spreadthesign_greek_all")
SENTENCES_CATEGORY = "Προτάσεις"

# Most specific / academic / technical categories first; generic & beginner categories last.
CATEGORY_PRIORITY: list[str] = [
    "tekhnologia-upologiston",
    "Επιστήμη",
    "Τεχνολογία",
    "Παιδαγωγικά",
    "Υγεία & Ιατρική",
    "Κοινωνικές Σπουδές",
    "Γεωγραφία & Ταξίδια",
    "Αθλητισμός & Αναψυχή",
    "Τέχνη & Ψυχαγωγία",
    "Φαγητά & Ποτά",
    "Θρησκεία",
    "Τρόπος Ζωής",
    "Γλώσσα",
    "Γενικά",
    "Νοηματική Γλώσσα για Αρχάριους",
    "Baby signs",
    SENTENCES_CATEGORY,
]
CATEGORY_RANK = {c: i for i, c in enumerate(CATEGORY_PRIORITY)}

# Categories prioritised for STS-3 Tier 2 batch import (academic / general lecture vocabulary).
TIER2_CATEGORIES = frozenset({
    "tekhnologia-upologiston",
    "Επιστήμη",
    "Τεχνολογία",
    "Παιδαγωγικά",
    "Γλώσσα",
    "Γενικά",
    "Κοινωνικές Σπουδές",
})

# Latin -> Greek homoglyph map (applied ONLY inside tokens that already contain Greek letters).
LATIN_TO_GREEK_HOMOGLYPHS = str.maketrans({
    "A": "Α", "B": "Β", "E": "Ε", "H": "Η", "I": "Ι", "K": "Κ", "M": "Μ",
    "N": "Ν", "O": "Ο", "P": "Ρ", "T": "Τ", "X": "Χ", "Y": "Υ", "Z": "Ζ",
    "a": "α", "e": "ε", "o": "ο", "p": "ρ", "x": "χ", "y": "υ", "i": "ι",
    "k": "κ", "v": "ν",
})

GREEK_RE = re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]")
LATIN_RE = re.compile(r"[A-Za-z]")
PAREN_COPY_RE = re.compile(r"\s*\((\d+)\)\s*$")
UNDER_VARIANT_RE = re.compile(r"_(\d+)$")
LEADING_ARTICLE_PAREN_RE = re.compile(r"^\(\s*(ο|η|το|οι|τα)\s*\)\s+", re.IGNORECASE)
TRAILING_PAREN_RE = re.compile(r"\s*\(([^()]+)\)\s*$")
SPACED_NUMBER_RE = re.compile(r"^\d+(?:\s+\d+)+$")
TRAILING_PUNCT_RE = re.compile(r"[!?;.…]+$")


def normalize_key(text: str) -> str:
    """Accent/case/final-sigma folded key matching SignBridge's matcher.normalize."""
    t = unicodedata.normalize("NFD", text.lower().strip())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.replace("ς", "σ")
    return re.sub(r"\s+", " ", t).strip()


def _fix_intra_token_homoglyphs(text: str) -> tuple[str, bool]:
    """Replace Latin lookalikes inside Greek tokens while leaving pure-Latin tokens untouched."""
    changed = False

    def repl(m: re.Match) -> str:
        nonlocal changed
        tok = m.group(0)
        if GREEK_RE.search(tok) and LATIN_RE.search(tok):
            fixed = tok.translate(LATIN_TO_GREEK_HOMOGLYPHS)
            if fixed != tok:
                changed = True
            return fixed
        return tok

    out = re.sub(r"[^\s()\-_/!?;.,]+", repl, text)
    return out, changed


def clean_name(raw_stem: str, category: str = "") -> dict:
    """Clean and classify a Spread the Sign video filename stem.

    Returns a dict with:
      raw, cleaned, key, variant, kind, disambiguation, alt_forms, cleaning_notes, is_sentence_folder
    """
    notes: list[str] = []
    alt_forms: list[str] = []
    disambiguation = ""
    variant = 1

    s = unicodedata.normalize("NFC", raw_stem)
    if s != s.strip() or "  " in s:
        notes.append("whitespace_trimmed")
    s = re.sub(r"\s+", " ", s).strip()

    # 1. Copy / variant suffixes: "(1)", "(2)" or "_2", "_3", "_4"
    m_copy = PAREN_COPY_RE.search(s)
    if m_copy:
        variant = int(m_copy.group(1)) + 1 if int(m_copy.group(1)) == 1 else int(m_copy.group(1))
        s = s[:m_copy.start()].strip()
        notes.append(f"copy_suffix:({m_copy.group(1)})")

    m_var = UNDER_VARIANT_RE.search(s)
    if m_var:
        variant = int(m_var.group(1))
        s = s[:m_var.start()].strip()
        notes.append(f"variant_suffix:_{m_var.group(1)}")

    # 2. Leading grammatical article in parens: "(η) ηθοποιός" -> "ηθοποιός"
    m_art = LEADING_ARTICLE_PAREN_RE.match(s)
    if m_art:
        disambiguation = m_art.group(1).lower()
        s = s[m_art.end():].strip()
        notes.append(f"leading_article:({m_art.group(1)})")

    # 3. Trailing parenthetical gloss / disambiguation: "url (Ενιαίος ...)", "στεφάνι (λουλουδιών)"
    m_tr = TRAILING_PAREN_RE.search(s)
    if m_tr:
        inner = m_tr.group(1).strip()
        head = s[:m_tr.start()].strip()
        if head:
            disambiguation = f"{disambiguation}; {inner}".strip("; ") if disambiguation else inner
            s = head
            notes.append("trailing_paren")

    # 4. Non-variant underscores from Windows filename sanitization
    if "_" in s:
        if "Η_Υ" in s or "η_υ" in s:
            s = s.replace("Η_Υ", "Η/Υ").replace("η_υ", "η/υ")
            notes.append("slash_underscore:Η/Υ")
        elif re.search(r"(^|\s)_([^\s_])", s):
            s = re.sub(r"(^|\s)_([^\s_])", r"\1\2", s)
            notes.append("stray_underscore")
        elif re.fullmatch(r"[^\s_]+_[^\s_]+", s):
            a, b = s.split("_", 1)
            s = a
            alt_forms.append(b)
            notes.append(f"slash_pair:{a}/{b}")
        else:
            s = s.replace("_", " ")
            notes.append("underscore_to_space")

    # 5. Trailing punctuation on exclamations ("Γεια!", "ε;", "Ω!")
    if TRAILING_PUNCT_RE.search(s):
        stripped = TRAILING_PUNCT_RE.sub("", s).strip()
        if stripped:
            s = stripped
            notes.append("trailing_punct")

    # 6. Latin homoglyphs embedded inside Greek tokens
    s_hom, had_hom = _fix_intra_token_homoglyphs(s)
    if had_hom:
        s = s_hom
        notes.append("latin_homoglyph")

    # 7. Spaced large numbers ("1 000 000 000" -> "1000000000")
    if SPACED_NUMBER_RE.match(s):
        s = s.replace(" ", "")
        notes.append("spaced_number")

    s = re.sub(r"\s+", " ", s).strip()
    key = normalize_key(s)

    is_sent = (category == SENTENCES_CATEGORY)
    has_gr = bool(GREEK_RE.search(s))
    has_lat = bool(LATIN_RE.search(s))
    tokens = s.split()

    if is_sent:
        kind = "sentence"
    elif s.isdigit():
        kind = "number"
    elif has_lat and not has_gr:
        kind = "english_or_latin"
    elif has_gr and has_lat:
        kind = "mixed_script"
    elif len(tokens) > 1:
        kind = "multi_word"
    elif has_gr:
        kind = "single_greek"
    else:
        kind = "other"

    return {
        "raw": raw_stem,
        "cleaned": s,
        "key": key,
        "variant": variant,
        "kind": kind,
        "disambiguation": disambiguation,
        "alt_forms": alt_forms,
        "cleaning_notes": notes,
        "is_sentence_folder": is_sent,
    }


def category_rank(cat: str) -> int:
    return CATEGORY_RANK.get(cat, len(CATEGORY_PRIORITY))


def pick_best_video(videos: list[dict]) -> tuple[dict, str]:
    """Choose one canonical recording among duplicates for the same normalized key.

    Preference order:
      1. Most specific category (CATEGORY_PRIORITY; never Προτάσεις if a lexical category exists)
      2. Base recording (variant == 1) over _2/_3/_4 or (1)
      3. Cleaner filename (fewer cleaning notes, no disambiguation suffix)
      4. Deterministic path order
    """
    ordered = sorted(
        videos,
        key=lambda v: (
            category_rank(v["category"]),
            0 if v["variant"] == 1 else v["variant"],
            len(v["cleaning_notes"]),
            v["rel_path"],
        ),
    )
    winner = ordered[0]
    if len(ordered) == 1:
        return winner, "unique"
    other_cats = sorted({v["category"] for v in ordered[1:] if v["category"] != winner["category"]})
    if other_cats:
        return winner, (
            f"preferred '{winner['category']}' (rank {category_rank(winner['category']) + 1}) "
            f"over {', '.join(repr(c) for c in other_cats)}"
        )
    return winner, f"preferred base variant #{winner['variant']} over {len(ordered) - 1} duplicate variant(s) in '{winner['category']}'"


def load_existing_library(signs_dir: Path) -> dict:
    """Read SignBridge's existing library, lecture_plan, poses and quarantine (read-only)."""
    lib_path = signs_dir / "library.json"
    core_path = signs_dir / "library.core.json"
    plan_path = signs_dir / "meta" / "lecture_plan.json"
    poses_dir = signs_dir / "poses"

    raw_signs = []
    if lib_path.exists():
        raw_signs = json.loads(lib_path.read_text(encoding="utf-8")).get("signs", [])
    elif core_path.exists():
        raw_signs = json.loads(core_path.read_text(encoding="utf-8")).get("signs", [])
    signs = matcher.with_plan(raw_signs, plan_file=plan_path) if plan_path.exists() else list(raw_signs)

    quarantine = signcheck.load_quarantine(signs_dir)
    pose_files = {p.stem for p in poses_dir.glob("*.json")} if poses_dir.exists() else set()

    by_word: dict[str, dict] = {}
    by_gloss: dict[str, dict] = {}
    for s in signs:
        sid = s["id"]
        has_pose = sid in pose_files
        is_q = sid in quarantine
        info = {
            "id": sid,
            "gloss": s.get("gloss", ""),
            "pack": s.get("pack", "core"),
            "has_pose": has_pose,
            "quarantined": is_q,
            "playable": has_pose and not is_q,
        }
        gk = normalize_key(s.get("gloss", "").replace("_", " "))
        if gk:
            prev = by_gloss.get(gk)
            if prev is None or (info["playable"] and not prev["playable"]):
                by_gloss[gk] = info
        for w in s.get("words", []):
            wk = normalize_key(w.replace("_", " "))
            if not wk:
                continue
            prev = by_word.get(wk)
            if prev is None or (info["playable"] and not prev["playable"]):
                by_word[wk] = info

    return {
        "sign_count": len(signs),
        "pose_count": len(pose_files),
        "quarantine_count": len(quarantine),
        "quarantine_ids": sorted(quarantine),
        "by_word": by_word,
        "by_gloss": by_gloss,
    }


def collect_lecture_vocab(repo_root: Path, signs_dir: Path) -> set[str]:
    """Normalized words appearing in lecture plans and committed sample transcripts."""
    vocab: set[str] = set()
    plan_path = signs_dir / "meta" / "lecture_plan.json"
    if plan_path.exists():
        try:
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            for item in plan.get("new", []):
                vocab.add(normalize_key(item.get("gloss", "").replace("_", " ")))
                for w in item.get("words", []):
                    vocab.add(normalize_key(w.replace("_", " ")))
            for g, ws in (plan.get("words") or {}).items():
                vocab.add(normalize_key(g.replace("_", " ")))
                for w in ws:
                    vocab.add(normalize_key(w.replace("_", " ")))
            for g in plan.get("check_recorded") or []:
                vocab.add(normalize_key(g.replace("_", " ")))
        except (OSError, ValueError):
            pass

    transcript_globs = [
        repo_root / "platform" / "samples" / "*.vtt",
        repo_root / "platform" / "samples" / "*.srt",
        repo_root / "signbridge" / "tools" / "testdata" / "*.srt",
    ]
    for pattern in transcript_globs:
        for f in sorted(pattern.parent.glob(pattern.name)) if pattern.parent.exists() else []:
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for line in text.splitlines():
                if "-->" in line or line.strip().isdigit() or line.startswith("WEBVTT"):
                    continue
                for tok in wordpolicy.tokenize(line):
                    if tok.isalpha() and len(tok) >= 2:
                        nk = normalize_key(tok)
                        if nk not in matcher.STOP_NORM and tok.lower() not in matcher.STOP_RAW:
                            vocab.add(nk)
                            for base in lemma.lemmas(tok.lower()):
                                bk = normalize_key(base)
                                if bk and bk not in matcher.STOP_NORM:
                                    vocab.add(bk)
    vocab -= matcher.STOP_NORM
    vocab.discard("")
    return vocab


def scan_sts(sts_dir: Path) -> list[dict]:
    """Scan all .mp4 files under sts_dir (read-only)."""
    records = []
    for dirpath, _dirnames, filenames in os.walk(sts_dir):
        rel_dir = os.path.relpath(dirpath, sts_dir)
        cat = "" if rel_dir == "." else rel_dir.replace("\\", "/")
        for fn in sorted(filenames):
            if not fn.lower().endswith(".mp4"):
                continue
            stem = os.path.splitext(fn)[0]
            info = clean_name(stem, category=cat)
            rel_path = f"{cat}/{fn}" if cat else fn
            records.append({
                "category": cat,
                "filename": fn,
                "rel_path": rel_path,
                **info,
            })
    return records


def build_inventory(sts_dir: Path, signs_dir: Path, repo_root: Path | None = None) -> dict:
    """Build full STS-1 inventory plan without writing any sign data."""
    repo_root = repo_root or ROOT.parent
    records = scan_sts(sts_dir)
    existing = load_existing_library(signs_dir)
    lecture_vocab = collect_lecture_vocab(repo_root, signs_dir)

    by_category = collections.Counter(r["category"] for r in records)
    sentences = [r for r in records if r["is_sentence_folder"]]

    grouped: dict[str, list[dict]] = collections.defaultdict(list)
    for r in records:
        grouped[r["key"]].append(r)

    entries = []
    duplicates_cross_cat = []
    duplicates_same_cat = []
    cleaning_cases = []
    action_counts = collections.Counter()
    kind_counts = collections.Counter()
    tier_counts = collections.Counter()

    for r in records:
        if r["cleaning_notes"]:
            cleaning_cases.append({
                "category": r["category"],
                "raw": r["raw"],
                "cleaned": r["cleaned"],
                "kind": r["kind"],
                "notes": r["cleaning_notes"],
            })

    for key in sorted(grouped):
        vids = grouped[key]
        # Prefer lexical folders over Προτάσεις when the exact same word appears in both
        non_sent = [v for v in vids if not v["is_sentence_folder"]]
        pool = non_sent if non_sent else vids
        winner, pick_reason = pick_best_video(pool)
        cats = sorted({v["category"] for v in vids})
        if len(cats) > 1:
            duplicates_cross_cat.append({
                "key": key,
                "cleaned": winner["cleaned"],
                "chosen_category": winner["category"],
                "chosen_file": winner["rel_path"],
                "all_categories": cats,
                "count": len(vids),
                "reason": pick_reason,
            })
        elif len(vids) > 1:
            duplicates_same_cat.append({
                "key": key,
                "cleaned": winner["cleaned"],
                "category": winner["category"],
                "chosen_file": winner["rel_path"],
                "variants": [v["filename"] for v in vids],
                "reason": pick_reason,
            })

        ex = existing["by_word"].get(key) or existing["by_gloss"].get(key)
        if winner["is_sentence_folder"]:
            action = "exclude_sentence"
            action_reason = "in 'Προτάσεις' (whole sentence / exclamation — do not import as single sign)"
        elif ex and ex["playable"]:
            action = "keep_existing"
            action_reason = f"existing playable sign '{ex['id']}' ({ex['gloss']})"
        elif ex and ex["quarantined"]:
            action = "replace_quarantined"
            action_reason = f"existing sign '{ex['id']}' ({ex['gloss']}) is quarantined/broken — STS candidate replaces it"
        elif ex and not ex["has_pose"]:
            action = "fill_unrecorded"
            action_reason = f"existing sign '{ex['id']}' ({ex['gloss']}) has no recorded pose yet — STS candidate fills it"
        else:
            action = f"import_{winner['kind']}"
            action_reason = "new word not in library"

        in_lecture = key in lecture_vocab
        if action in ("keep_existing", "exclude_sentence"):
            tier = 0
        elif in_lecture or action in ("replace_quarantined", "fill_unrecorded"):
            tier = 1
        elif winner["category"] in TIER2_CATEGORIES:
            tier = 2
        else:
            tier = 3

        action_counts[action] += 1
        kind_counts[winner["kind"]] += 1
        if tier > 0:
            tier_counts[tier] += 1

        entries.append({
            "key": key,
            "word": winner["cleaned"],
            "kind": winner["kind"],
            "action": action,
            "action_reason": action_reason,
            "tier": tier,
            "in_lecture_vocab": in_lecture,
            "chosen": {
                "category": winner["category"],
                "filename": winner["filename"],
                "rel_path": winner["rel_path"],
                "variant": winner["variant"],
                "disambiguation": winner["disambiguation"],
                "alt_forms": winner["alt_forms"],
                "cleaning_notes": winner["cleaning_notes"],
            },
            "pick_reason": pick_reason,
            "existing": ex,
            "videos": [{"category": v["category"], "rel_path": v["rel_path"], "variant": v["variant"]} for v in vids],
        })

    # Sort actionable entries by priority tier, then category specificity, then key
    entries.sort(key=lambda e: (e["tier"] if e["tier"] > 0 else 99, category_rank(e["chosen"]["category"]), e["key"]))

    return {
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "sts_dir": str(sts_dir),
        "signs_dir": str(signs_dir),
        "licence": "Spread the Sign (team-internal only; never in git)",
        "summary": {
            "total_mp4": len(records),
            "categories": len(by_category),
            "distinct_keys": len(grouped),
            "cross_category_duplicates": len(duplicates_cross_cat),
            "same_category_variants": len(duplicates_same_cat),
            "sentences_folder_count": len(sentences),
            "cleaned_filenames_count": len(cleaning_cases),
            "existing_library_signs": existing["sign_count"],
            "existing_poses": existing["pose_count"],
            "existing_quarantined": existing["quarantine_count"],
            "actions": dict(sorted(action_counts.items())),
            "kinds": dict(sorted(kind_counts.items())),
            "tiers": {f"tier_{k}": v for k, v in sorted(tier_counts.items())},
        },
        "by_category": dict(sorted(by_category.items(), key=lambda kv: category_rank(kv[0]))),
        "sentences": [{"filename": s["filename"], "raw": s["raw"], "cleaned": s["cleaned"]} for s in sorted(sentences, key=lambda x: x["raw"].lower())],
        "duplicates_cross_category": duplicates_cross_cat,
        "duplicates_same_category": duplicates_same_cat,
        "cleaning_cases": cleaning_cases,
        "entries": entries,
    }


def render_markdown(inv: dict) -> str:
    s = inv["summary"]
    acts = s["actions"]
    kinds = s["kinds"]
    tiers = s["tiers"]

    total_new_candidates = sum(v for k, v in acts.items() if k.startswith("import_"))
    replace_q = acts.get("replace_quarantined", 0)
    fill_unrec = acts.get("fill_unrecorded", 0)
    keep_ex = acts.get("keep_existing", 0)
    excl_sent = acts.get("exclude_sentence", 0)

    lines = [
        "# STS-1 Inventory: Spread the Sign Greek Videos",
        "",
        f"- **Generated:** {inv['generated']}",
        f"- **Source (read-only):** `{inv['sts_dir']}`",
        f"- **Licence:** {inv['licence']} — no video, pose, or sign data is committed to git.",
        f"- **Library compared against:** {s['existing_library_signs']} entries ({s['existing_poses']} poses, {s['existing_quarantined']} quarantined).",
        "",
        "## 1. Summary",
        "",
        "| Metric | Count |",
        "|---|---:|",
        f"| Total `.mp4` videos scanned | **{s['total_mp4']}** |",
        f"| Categories | {s['categories']} |",
        f"| Distinct normalized keys (accents/case/final-sigma folded, cleaned) | **{s['distinct_keys']}** |",
        f"| Cross-category duplicate keys (same word in 2+ folders) | {s['cross_category_duplicates']} |",
        f"| Same-category variant duplicates (`_2`, `_3`, `_4`) | {s['same_category_variants']} |",
        f"| Filenames requiring cleaning rules | {s['cleaned_filenames_count']} |",
        f"| `Προτάσεις` folder videos (excluded from single-sign import) | {s['sentences_folder_count']} ({excl_sent} unique to `Προτάσεις`) |",
        "",
        "### Overlap & Import Disposition",
        "",
        "| Disposition | Keys | Rule |",
        "|---|---:|---|",
        f"| `keep_existing` | **{keep_ex}** | Existing playable (non-quarantined) sign kept untouched |",
        f"| `replace_quarantined` | **{replace_q}** | Existing sign is quarantined/broken — STS candidate replaces it (behind accuracy gate) |",
        f"| `fill_unrecorded` | **{fill_unrec}** | Existing library/lecture-plan sign has no pose yet — STS fills it |",
        f"| `import_single_greek` | **{acts.get('import_single_greek', 0)}** | New single Greek word |",
        f"| `import_multi_word` | **{acts.get('import_multi_word', 0)}** | New multi-word Greek phrase (2+ words, outside `Προτάσεις`) |",
        f"| `import_english_or_latin` | **{acts.get('import_english_or_latin', 0)}** | Pure English/Latin term (e.g. `iPad`, `byte`, `AIDS`) — review before import |",
        f"| `import_mixed_script` | **{acts.get('import_mixed_script', 0)}** | Mixed Greek + Latin phrase (e.g. `διεύθυνση IP`, `μνήμη ram`) |",
        f"| `import_number` | **{acts.get('import_number', 0)}** | Number sign not already recorded |",
        f"| `import_other` | **{acts.get('import_other', 0)}** | Symbol / measurement entries (e.g. `45°`, `90°`, `180°`, `360°`) |",
        f"| `exclude_sentence` | **{excl_sent}** | Whole sentence/exclamation in `Προτάσεις` — do NOT import as single sign |",
        f"| **Total new import candidates** | **{total_new_candidates}** | Plus {replace_q} quarantine replacements + {fill_unrec} unrecorded fills |",
        "",
        "### Import Priority Tiers (for STS-3 behind the SA1/SA2 accuracy gate)",
        "",
        "| Tier | Keys | Definition |",
        "|---|---:|---|",
        f"| **Tier 1** | **{tiers.get('tier_1', 0)}** | Lecture vocabulary/transcripts + `lecture_plan.json` + quarantine replacements + unrecorded fills |",
        f"| **Tier 2** | **{tiers.get('tier_2', 0)}** | Academic & general categories (`tekhnologia-upologiston`, `Επιστήμη`, `Τεχνολογία`, `Παιδαγωγικά`, `Γλώσσα`, `Γενικά`, `Κοινωνικές Σπουδές`) |",
        f"| **Tier 3** | **{tiers.get('tier_3', 0)}** | Remaining categories |",
        "",
        "## 2. Categories (ordered by specificity priority)",
        "",
        "When the same word appears in 2+ categories, the more specific / academic category wins (e.g. `tekhnologia-upologiston` / `Επιστήμη` / `Τεχνολογία` over `Γενικά` / `Νοηματική Γλώσσα για Αρχάριους` / `Baby signs`).",
        "",
        "| Priority | Category | `.mp4` videos | Import tier |",
        "|---:|---|---:|---|",
    ]
    for rank, (cat, count) in enumerate(inv["by_category"].items(), 1):
        t_label = "excluded (sentences)" if cat == SENTENCES_CATEGORY else ("Tier 2 (academic/general)" if cat in TIER2_CATEGORIES else "Tier 3")
        lines.append(f"| {rank} | `{cat}` | {count} | {t_label} |")

    # Quarantine replacements & unrecorded fills
    rep_entries = [e for e in inv["entries"] if e["action"] == "replace_quarantined"]
    fill_entries = [e for e in inv["entries"] if e["action"] == "fill_unrecorded"]

    lines += ["", f"## 3. Overlap: Quarantine Replacements ({len(rep_entries)}) & Unrecorded Fills ({len(fill_entries)})", ""]
    if rep_entries:
        lines += ["### Quarantined/broken signs replaceable by STS", "", "| Word | Existing ID | Gloss | Chosen STS category | File |", "|---|---|---|---|---|"]
        for e in rep_entries:
            ex = e["existing"]
            lines.append(f"| `{e['word']}` | `{ex['id']}` | {ex['gloss']} | `{e['chosen']['category']}` | `{e['chosen']['filename']}` |")
    else:
        lines.append("No quarantined existing signs matched STS.")

    lines += ["", f"### Unrecorded existing signs fillable by STS (showing up to 30 of {len(fill_entries)})", ""]
    if fill_entries:
        lines += ["| Word | Existing ID | Gloss | Chosen STS category | File |", "|---|---|---|---|---|"]
        for e in fill_entries[:30]:
            ex = e["existing"]
            lines.append(f"| `{e['word']}` | `{ex['id']}` | {ex['gloss']} | `{e['chosen']['category']}` | `{e['chosen']['filename']}` |")

    # Lecture vocabulary priority hits
    lec_hits = [e for e in inv["entries"] if e["in_lecture_vocab"] and e["action"] not in ("keep_existing", "exclude_sentence")]
    lines += [
        "",
        f"## 4. Top Lecture-Vocabulary STS Candidates ({len(lec_hits)} total)",
        "",
        "Words found in committed lecture transcripts (`διάλεξη_7_γράφοι.vtt`, `διάλεξη.vtt`, `sample_el.srt`) or `lecture_plan.json` that are currently missing, unrecorded, or quarantined:",
        "",
        "| Word | Action | Kind | Chosen category | File |",
        "|---|---|---|---|---|",
    ]
    for e in lec_hits[:40]:
        lines.append(f"| `{e['word']}` | `{e['action']}` | `{e['kind']}` | `{e['chosen']['category']}` | `{e['chosen']['filename']}` |")

    # Cross-category duplicates
    dups = inv["duplicates_cross_category"]
    lines += [
        "",
        f"## 5. Cross-Category Duplicates ({len(dups)} keys)",
        "",
        "Sample of words present in 2+ folders and the specificity rule applied (full list in the JSON plan):",
        "",
        "| Word | Videos | All categories | Winner | Why |",
        "|---|---:|---|---|---|",
    ]
    for d in sorted(dups, key=lambda x: (-x["count"], x["key"]))[:30]:
        cats_str = ", ".join(f"`{c}`" for c in d["all_categories"])
        lines.append(f"| `{d['cleaned']}` | {d['count']} | {cats_str} | `{d['chosen_category']}` | {d['reason']} |")

    # Cleaning rules summary
    note_counts = collections.Counter()
    for c in inv["cleaning_cases"]:
        for n in c["notes"]:
            note_counts[n.split(":", 1)[0]] += 1

    lines += [
        "",
        f"## 6. Filename Cleaning Rules ({s['cleaned_filenames_count']} files touched)",
        "",
        "| Cleaning rule | Files |",
        "|---|---:|",
    ]
    for rule, cnt in note_counts.most_common():
        lines.append(f"| `{rule}` | {cnt} |")

    # Show representative examples per rule
    lines += ["", "### Examples of cleaned filenames", "", "| Category | Raw stem | Cleaned | Kind | Rules |", "|---|---|---|---|---|"]
    seen_rules = set()
    examples = []
    for c in inv["cleaning_cases"]:
        rkeys = tuple(n.split(":", 1)[0] for n in c["notes"])
        if any(rk not in seen_rules for rk in rkeys) or len(examples) < 20:
            examples.append(c)
            seen_rules.update(rkeys)
        if len(examples) >= 25 and len(seen_rules) >= len(note_counts):
            break
    for c in examples[:25]:
        lines.append(f"| `{c['category']}` | `{c['raw']}` | `{c['cleaned']}` | `{c['kind']}` | {', '.join(c['notes'])} |")

    # Pure English/Latin & mixed-script lists
    eng_entries = [e for e in inv["entries"] if e["kind"] == "english_or_latin"]
    mix_entries = [e for e in inv["entries"] if e["kind"] == "mixed_script"]
    lines += [
        "",
        f"## 7. English/Latin ({len(eng_entries)}) & Mixed-Script ({len(mix_entries)}) Entries",
        "",
        "Pure English/Latin terms (kept tagged as `english_or_latin`; check against `wordpolicy.EN_TERMS` before exposing in the matcher):",
        "",
        ", ".join(f"`{e['word']}` ({e['chosen']['category']})" for e in eng_entries) or "_none_",
        "",
        "Mixed Greek + Latin entries (`mixed_script`):",
        "",
        ", ".join(f"`{e['word']}` ({e['chosen']['category']})" for e in mix_entries) or "_none_",
    ]

    # Sentences folder (ALL 26)
    lines += [
        "",
        f"## 8. `Προτάσεις` Folder ({len(inv['sentences'])} videos — NOT imported as single signs)",
        "",
        "| # | Raw filename stem | Cleaned text |",
        "|---:|---|---|",
    ]
    for i, item in enumerate(inv["sentences"], 1):
        lines.append(f"| {i} | `{item['raw']}` | {item['cleaned']} |")

    lines += [
        "",
        "## 9. Multi-word Entries Outside `Προτάσεις`",
        "",
        f"Found **{kinds.get('multi_word', 0)}** distinct multi-word Greek entries (plus **{kinds.get('mixed_script', 0)}** mixed-script phrases). "
        "SignBridge's `matcher.SignLibrary` supports multi-word lookup via `self.phrases` (longest-match first), so technical compound terms "
        "(e.g. `βάση δεδομένων`, `ηλεκτρονικός υπολογιστής`, `γραμμή εργαλειών`) can be imported as phrase entries after passing the SA1/SA2 accuracy gate, "
        "while long descriptive glosses (>3 words) should be held for review.",
        "",
    ]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="STS-1 read-only inventory of Spread the Sign Greek videos.")
    ap.add_argument("--sts-dir", default=str(DEFAULT_STS_DIR), help="Path to spreadthesign_greek_all (read-only)")
    ap.add_argument("--signs-dir", default=str(SERVER / "signs"), help="Path to SignBridge server/signs (read-only)")
    ap.add_argument("--report", default=str(ROOT / "docs" / "STS_INVENTORY.md"), help="Markdown report output path")
    ap.add_argument("--plan-out", default="", help="JSON plan output path (defaults to new timestamped file under signs/meta/runs/)")
    a = ap.parse_args(argv)

    sts_dir = Path(a.sts_dir)
    if not sts_dir.is_dir():
        sys.exit(f"STS directory not found: {sts_dir}")
    signs_dir = Path(a.signs_dir)

    inv = build_inventory(sts_dir, signs_dir)
    md = render_markdown(inv)

    report_path = Path(a.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(md, encoding="utf-8")

    if a.plan_out:
        plan_path = Path(a.plan_out)
    else:
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        plan_path = signs_dir / "meta" / "runs" / f"sts_inventory_plan_{ts}.json"
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    plan_path.write_text(json.dumps(inv, ensure_ascii=False, indent=1), encoding="utf-8")

    s = inv["summary"]
    print(f"Scanned {s['total_mp4']} mp4 in {s['categories']} categories -> {s['distinct_keys']} distinct keys")
    print(f"Actions: {s['actions']}")
    print(f"Tiers:   {s['tiers']}")
    print(f"Report:  {report_path}")
    print(f"Plan:    {plan_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
