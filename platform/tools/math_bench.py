"""ClearNotes on math-heavy lecture text, measured with the real local model (review R1-2).
Picks the N most formula-dense paragraphs (≥ 25 words) of a lesson's own slide decks, rewrites each for two profiles
twice: as before (whole paragraph to the model) and with formula protection (formulas cut out, put back byte-identical),
and counts how many pass the guards. Needs the platform (127.0.0.1:8100) and Ollama running. Nothing is cached.

    python platform/tools/math_bench.py --lesson 3d5f616fa174 [--n 8] [--profiles dyslexia,easy]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

SERVER = Path(__file__).resolve().parents[1] / "server"
sys.path.insert(0, str(SERVER))

from unibridge import config  # noqa: E402
from unibridge.adapter import Adapter  # noqa: E402
from unibridge.formulas import STRONG, mask_formulas  # noqa: E402
from unibridge.llm import OllamaClient  # noqa: E402
from unibridge.profiles import PROFILES  # noqa: E402


def paragraphs(lesson: str, n: int) -> list[str]:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request(f"http://127.0.0.1:8100/api/lessons/{lesson}/content",
                                 headers={"Origin": "http://127.0.0.1:8100"})
    c = json.loads(opener.open(req, timeout=120).read())
    primary = {m["id"] for m in c["materials"] if m.get("primary")}
    seen, cands = set(), []
    for b in c["blocks"]:
        t = (b.get("text") or "").strip()
        if b.get("material") in primary and b.get("kind") == "paragraph" and len(t.split()) >= 25 and t not in seen:
            seen.add(t)
            cands.append((len(STRONG.findall(t)) / len(t.split()), t))
    return [t for _, t in sorted(cands, reverse=True)[:n]]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lesson", required=True)
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--profiles", default="dyslexia,easy")
    a = ap.parse_args(argv)
    s = config.load()
    client = OllamaClient(s.llm_url, s.llm_model, max(s.llm_timeout, 180))     # no cache: every call is real
    texts = paragraphs(a.lesson, a.n)
    profs = [PROFILES[p] for p in a.profiles.split(",")]
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(f"{len(texts)} paragraphs × {len(profs)} profiles; formula spans per paragraph:",
          [len(mask_formulas(t)[1]) for t in texts])
    results = {}
    for protect in (False, True):
        ad = Adapter(client)
        ad.protect_formulas = protect
        ok, reasons, t0 = 0, [], time.time()
        for t in texts:
            for p in profs:
                out, note = ad._rewrite(t, "Γραμμική Άλγεβρα", p)
                ok += out is not None
                if out is None:
                    reasons.append(re.sub(r"\s+", " ", note)[:90])
        results[protect] = ok
        label = "formula protection" if protect else "before (whole paragraph)"
        print(f"{label:26}: {ok}/{len(texts) * len(profs)} adapted, {time.time() - t0:.0f} s")
        for r in reasons[:6]:
            print("   kept:", r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
