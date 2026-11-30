"""Build the top-100 most frequent lecture signs list for Deaf signer review (R2-1 / SA6 / docs/SIGNER_REVIEW.md).

Ranks signs present in server/signs/library.json by frequency across:
  1. K03 demo lesson captions (if available locally) and committed sample lecture VTTs
  2. Lecture vocabulary entries (recorded signs in library.json, prioritizing mechanically repaired & lecture signs)

Writes a data-only run artifact into server/signs/meta/runs/review_top100_<YYYYMMDD>.json (gitignored).
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SERVER = ROOT / "server"
if str(SERVER) not in sys.path:
    sys.path.insert(0, str(SERVER))

import lexicon  # noqa: E402
import matcher  # noqa: E402

VTT_TS = re.compile(r"^\d{2}:\d{2}")


def parse_vtt_texts(vtt_path: Path) -> list[str]:
    lines = []
    for raw in vtt_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = raw.strip()
        if not s or s == "WEBVTT" or s.startswith("NOTE") or "-->" in s or VTT_TS.match(s) or s.isdigit():
            continue
        lines.append(s)
    return lines


def build_top100(library_path: Path, vtt_paths: list[Path], *, limit: int = 100) -> dict:
    lib = matcher.SignLibrary(library_path)
    poses_dir = library_path.parent / "poses"
    gate = lexicon.load(library_path.parent)
    counts: collections.Counter[str] = collections.Counter()
    sources_used = []

    for vp in vtt_paths:
        if not vp.is_file():
            continue
        sources_used.append(str(vp))
        for line in parse_vtt_texts(vp):
            for tok in lib.match(line):
                if tok.get("type") == "sign" and tok.get("id"):
                    counts[tok["id"]] += 1

    # Load pose metadata (source, source_video, repaired) for all recorded signs
    meta_by_id: dict[str, dict] = {}
    for sid, entry in lib.entries.items():
        pp = poses_dir / f"{sid}.json"
        if not pp.exists():
            continue
        try:
            pose = json.loads(pp.read_text(encoding="utf-8"))
        except Exception:
            continue
        src = pose.get("source") or entry.get("source") or ""
        src_vid = pose.get("video") or pose.get("original_file") or pose.get("source_video") or entry.get("video") or ""
        repaired = bool(pose.get("repaired"))
        status = (gate.get(sid) or {}).get("status", "unreviewed")
        meta_by_id[sid] = {
            "id": sid,
            "gloss": entry.get("gloss") or sid.upper(),
            "words": entry.get("words") or [],
            "count": int(counts.get(sid, 0)),
            "source": src,
            "source_video": src_vid,
            "status": status,
            "repaired": repaired,
        }

    # Sort: highest lecture caption frequency first; tie-break by repaired first (needs human check), then lecture/dataset signs, then id
    def _sort_key(item: dict):
        is_lec = 1 if (item["id"].startswith("lec_") or str(item["source"]).startswith("dataset")) else 0
        return (-item["count"], -int(item["repaired"]), -is_lec, item["id"])

    ranked = sorted(meta_by_id.values(), key=_sort_key)[:limit]
    return {
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "count": len(ranked),
        "from_captions": sum(1 for r in ranked if r["count"] > 0),
        "repaired_in_list": sum(1 for r in ranked if r["repaired"]),
        "vtt_sources": [Path(p).name for p in sources_used],
        "signs": ranked,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Generate review_top100_<date>.json for Deaf signer review.")
    ap.add_argument("--library", default=str(SERVER / "signs" / "library.json"))
    ap.add_argument("--vtt", action="append", default=[], help="VTT transcript file(s) to count frequencies from")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)

    vtts = [Path(p) for p in a.vtt]
    if not vtts:
        repo_root = ROOT.parent
        candidates = [
            repo_root / "platform" / "samples" / "διάλεξη_7_γράφοι.vtt",
            repo_root / "platform" / "samples" / "διάλεξη.vtt",
            Path(r"C:\Users\aanas\studentbridge\platform\server\data\library\461aac69049c\48c4e82886b62bf734756d7661d60618388053875ec520682787d45a0eda2e18.vtt"),
        ]
        vtts = [p for p in candidates if p.is_file()]

    res = build_top100(Path(a.library), vtts, limit=a.limit)
    date_tag = datetime.datetime.now().strftime("%Y%m%d")
    out_p = Path(a.out) if a.out else (SERVER / "signs" / "meta" / "runs" / f"review_top100_{date_tag}.json")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {res['count']} signs ({res['from_captions']} from captions, {res['repaired_in_list']} repaired) -> {out_p}")
    for s in res["signs"][:10]:
        print(f"  {s['count']:4d}x  {s['id']:16s}  {s['gloss']:20s}  src={s['source']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
