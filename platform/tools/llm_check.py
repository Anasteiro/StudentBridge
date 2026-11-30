"""Checks the local language model on real Greek lecture sentences and shows what the guards decide.

    python tools/llm_check.py              (uses server/settings.txt)

Run it after installing the model, and whenever you change the model or the prompts. It prints, for each profile,
the model's answer, whether it was accepted, and how long it took - so you know the quality and speed on THIS
laptop before a demo. Results are also saved to server/data/llm_check.md.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))

from unibridge import config, greek  # noqa: E402
from unibridge.adapter import Adapter  # noqa: E402
from unibridge.llm import OllamaClient  # noqa: E402
from unibridge.profiles import PROFILES  # noqa: E402
from unibridge.readers import read_markdown  # noqa: E402

SAMPLES = [
    ("Γράφοι", "Ένας συνεκτικός γράφος έχει κύκλο Euler αν και μόνο αν κάθε κορυφή του έχει άρτιο βαθμό, κάτι που "
               "απέδειξε ο Leonhard Euler το 1736, όμως δεν υπάρχει αντίστοιχο απλό κριτήριο για τους κύκλους "
               "Hamilton, για τους οποίους το πρόβλημα είναι NP-πλήρες."),
    ("Πολυπλοκότητα", "Η δυαδική αναζήτηση σε ταξινομημένο πίνακα n στοιχείων χρειάζεται O(log n) συγκρίσεις στη "
                      "χειρότερη περίπτωση, ενώ η γραμμική αναζήτηση χρειάζεται O(n), γεγονός που κάνει τη διαφορά "
                      "σημαντική όταν το n ξεπερνά τα 1.000.000 στοιχεία."),
    ("Κανονισμός", "Οι φοιτητές που δεν έχουν δηλώσει το μάθημα έως τις 15 Οκτωβρίου δεν μπορούν να συμμετάσχουν "
                   "στην εξεταστική του Ιανουαρίου, εκτός αν η Γραμματεία του Τμήματος εγκρίνει εκπρόθεσμη δήλωση."),
]


def main() -> int:
    s = config.load()
    client = OllamaClient(s.llm_url, s.llm_model, s.llm_timeout, cache=None)
    if not client.available():
        print(f"\n  The model '{s.llm_model}' is not available at {s.llm_url}.\n"
              "  Is Ollama running, and did llm.bat / llm.command finish? UniBridge still works without it\n"
              "  (rule-based changes only).\n")
        return 1
    out = [f"# UniBridge model check · {s.llm_model} · {time.strftime('%Y-%m-%d %H:%M')}\n"]
    accepted = total = 0
    for pid in ("dyslexia", "adhd", "easy"):
        prof = PROFILES[pid]
        out.append(f"\n## {prof.name}\n")
        for title, text in SAMPLES:
            doc = read_markdown(f"# {title}\n\n{text}\n")
            t0 = time.time()
            rep = Adapter(client).adapt(doc, prof)
            dt = time.time() - t0
            b = doc.sections[0].blocks[0]
            shown = "\n".join(b.adapted_items) if b.adapted_items else (b.adapted_text or "(κρατήθηκε το πρωτότυπο)")
            ok = b.adapt_status == "ai"
            accepted += ok
            total += 1
            line = (f"### {title} · {'ΑΠΟΔΕΚΤΟ' if ok else 'ΑΠΟΡΡΙΦΘΗΚΕ'} · {dt:.1f}s · "
                    f"λέξεις/πρόταση {rep.before['words_per_sentence']} → {rep.after['words_per_sentence']}\n"
                    f"{shown}\n" + (f"\n> {b.adapt_note}\n" if b.adapt_note else ""))
            print(line)
            out.append(line)
    summary = f"\nAccepted {accepted}/{total} rewrites. Rejected ones keep the original text (that is the safe outcome)."
    print(summary)
    out.append(summary)
    path = s.data_dir / "llm_check.md"
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"Saved to {path}")
    _ = greek  # keep import for users who extend this script
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
