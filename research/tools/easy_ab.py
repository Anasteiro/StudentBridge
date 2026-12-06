"""A/B of ClearNotes' Easy-to-Read prompt on real course paragraphs, with the local model (Krikri 8B via Ollama).

    <platform venv python> easy_ab.py <samples dir> [--n 30] [--out result.json]

For every paragraph of at least 25 words (Word notes, text, slides and lecture transcripts of the sample course), both prompts rewrite it at
temperature 0. Reported per prompt: the share of rewrites the accuracy guard accepts (guards.check_rewrite, what the
adapter would keep), and the Easy-to-Read measures of the accepted rewrites (greek.readability). Accepted rewrites only,
because a rewrite the guard rejects is never shown.
"""
import argparse
import json
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "platform" / "server"))
from unibridge import greek, readers                              # noqa: E402
from unibridge.guards import check_rewrite, clean_model_text      # noqa: E402
from unibridge.llm import OllamaClient                            # noqa: E402
from unibridge.profiles import BASE_RULES, PROFILES                # noqa: E402

NEW_RULES = ("- Ενεργητική φωνή: ποιος κάνει τι («ο αλγόριθμος ελέγχει», όχι «ελέγχεται»).\n"
             "- Ρήματα αντί για αφηρημένα ουσιαστικά («εφαρμόζουμε τη μέθοδο», όχι «η εφαρμογή της μεθόδου»).\n"
             "- Ένα ρήμα σε κάθε πρόταση: όχι «ο οποίος», όχι αλυσίδες με «που», «ότι», «όταν».\n")


def paragraphs(samples: Path, n: int) -> list[str]:
    out = []
    for p in sorted(samples.iterdir()):
        if p.suffix.lower() not in (".docx", ".pptx", ".md", ".vtt"):
            continue
        doc = readers.read_any(p.read_bytes(), p.name)     # .vtt: the transcript reader (lecture speech)
        for sec in doc.sections:
            for b in sec.blocks:
                t = (b.text or " ".join(b.items or [])).strip()
                if len(greek.words(t)) >= 25 and greek.greek_ratio(t) > 0.6:
                    out.append(t)
    return out[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("samples"); ap.add_argument("--n", type=int, default=30); ap.add_argument("--out", default="")
    ap.add_argument("--url", default="http://127.0.0.1:11434"); ap.add_argument("--model", default="hf.co/ilsp/Llama-Krikri-8B-Instruct-GGUF")
    a = ap.parse_args()
    easy = PROFILES["easy"]
    old = easy.system_prompt()
    marker = "- Κάθε πρόταση σε νέα γραμμή."
    assert marker in old, "the easy prompt changed: update this script"
    new = old.replace(marker, NEW_RULES + marker)
    llm = OllamaClient(a.url, a.model, timeout=300)
    paras = paragraphs(Path(a.samples), a.n)
    print(len(paras), "paragraphs", flush=True)
    res = {"old": [], "new": []}
    for i, t in enumerate(paras):
        for name, system in (("old", old), ("new", new)):
            out = clean_model_text(llm.chat(system, t, temperature=0.0, tag="easy_ab"))
            v = check_rewrite(t, out)
            res[name].append({"i": i, "ok": v.ok, "problems": v.problems, "text": out, "orig": greek.readability(t),
                              "read": greek.readability(out)})
        print(i, "old ok" if res["old"][-1]["ok"] else "old REJECTED", "|", "new ok" if res["new"][-1]["ok"] else "new REJECTED", flush=True)
    keys = ["words_per_sentence", "passive_pct", "nominal_pct", "clauses_per_sentence", "long_words_pct"]
    print("original:", {k: round(st.mean(r["orig"][k] for r in res["old"]), 2) for k in keys})
    for name in ("old", "new"):
        ok = [r for r in res[name] if r["ok"]]
        print(f"{name}: guard accepted {len(ok)}/{len(res[name])};",
              {k: round(st.mean(r["read"][k] for r in ok), 2) for k in keys} if ok else "")
    both = [i for i in range(len(paras)) if res["old"][i]["ok"] and res["new"][i]["ok"]]
    if both:
        print(f"paired (both accepted, {len(both)}):",
              {k: (round(st.mean(res['old'][i]['read'][k] for i in both), 2), round(st.mean(res['new'][i]['read'][k] for i in both), 2)) for k in keys})
    if a.out:
        Path(a.out).write_text(json.dumps({"old_prompt": old, "new_prompt": new, "paragraphs": paras, "results": res},
                                          ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
