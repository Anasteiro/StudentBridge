"""Seeded-error benchmark for the ClearNotes meaning guards (unibridge.guards.check_rewrite).

Measure, then claim: real sentences from a course's own notes; for each one, known meaning errors are planted
(exactly as a language model could make them) and we count how many the code guards reject. Correct rewrites are
checked too, so we also know how often a good adaptation is thrown away (false alarms).

    python tools/guard_bench.py                    the built-in Greek lecture sentences
    python tools/guard_bench.py --lesson <id>      sentences from a lesson's notes (owner's PC, data/ folder)
    python tools/guard_bench.py --md out.md        also write the table as Markdown

Error types (each applied only where it makes sense for the sentence):
  number      a number changed (12 -> 13)            negation   "δεν"/"μη" removed (meaning flipped)
  term        a Latin term/variable changed (x1->x2)  invented   a number that is not in the source added
  formula     an operator flipped (= -> ≠, + -> -)    omission   the second half of the sentence dropped
  antonym     a word replaced by its opposite (αυξάνει -> μειώνει, μέγιστο -> ελάχιστο)
Correct rewrites (should PASS): the same sentence with light, meaning-preserving changes (word order of a clause,
"είναι" spelled out, a synonym for a common word).
No network, no model: deterministic, seeded.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server"))

from unibridge import guards  # noqa: E402

BUILTIN = [
    "Ένα δέντρο με n κορυφές έχει ακριβώς n - 1 ακμές και δεν έχει κύκλους.",
    "Η πολυπλοκότητα του αλγορίθμου Dijkstra με σωρό είναι O(m log n) όταν τα βάρη δεν είναι αρνητικά.",
    "Το σύστημα έχει άπειρες λύσεις όταν υπάρχει τουλάχιστον μία ελεύθερη μεταβλητή.",
    "Αν det(A) ≠ 0, τότε ο πίνακας A είναι αντιστρέψιμος και το σύστημα Ax = b έχει μοναδική λύση.",
    "Η διάσταση του R3 είναι 3 και κάθε βάση του έχει ακριβώς 3 διανύσματα.",
    "Η εξέταση διαρκεί 3 ώρες και η βαθμολογία είναι από 0 έως 10, με βάση το 5.",
    "Ο αλγόριθμος δυαδικής αναζήτησης χρειάζεται O(log n) συγκρίσεις σε ταξινομημένο πίνακα.",
    "Τα διανύσματα a1, a2 είναι γραμμικώς ανεξάρτητα όταν η μόνη λύση της c1a1 + c2a2 = 0 είναι η μηδενική.",
    "Ένας πλήρης γράφος με 5 κορυφές έχει 10 ακμές, επειδή κάθε κορυφή συνδέεται με όλες τις άλλες.",
    "Η μνήμη RAM χάνει τα δεδομένα της όταν σβήσει ο υπολογιστής, ενώ ο δίσκος SSD δεν τα χάνει.",
    "Στη γλώσσα C ο δείκτης αποθηκεύει μια διεύθυνση μνήμης και όχι την ίδια την τιμή.",
    "Η ταξινόμηση με συγχώνευση έχει χρόνο O(n log n) στη χειρότερη περίπτωση, ενώ η γρήγορη ταξινόμηση O(n^2).",
    "Κάθε πίνακας 2 × 2 με ορίζουσα μηδέν δεν είναι αντιστρέψιμος.",
    "Το TCP εγγυάται τη σειρά των πακέτων, ενώ το UDP δεν την εγγυάται.",
    "Ο μέγιστος αριθμός ακμών σε απλό γράφο με n κορυφές είναι n(n - 1)/2.",
    "Η γραμμική θήκη δύο μη συγγραμμικών διανυσμάτων του R3 είναι ένα επίπεδο που περνά από την αρχή.",
    "Αν ο ρυθμός μάθησης αυξηθεί πολύ, η εκπαίδευση του μοντέλου μπορεί να μη συγκλίνει.",
    "Μια συνάρτηση κατακερματισμού αντιστοιχίζει κλειδιά σε θέσεις ενός πίνακα μεγέθους m.",
    "Το git αποθηκεύει κάθε commit ως στιγμιότυπο και όχι ως λίστα αλλαγών.",
    "Η πιθανότητα να φέρουμε 6 σε ένα ζάρι είναι 1/6, ενώ σε δύο ρίψεις είναι 11/36 τουλάχιστον μία φορά.",
]

ANTONYMS = [("αυξ", "μειών"), ("μέγιστ", "ελάχιστ"), ("μεγαλύτερ", "μικρότερ"), ("πάντα", "ποτέ"),
            ("χάνει", "κρατά"), ("εγγυάται", "αποκλείει"), ("ανεξάρτητ", "εξαρτημέν"), ("άπειρες", "καμία"),
            ("ακριβώς", "περίπου"), ("μοναδική", "πολλαπλή"), ("χειρότερη", "καλύτερη"), ("πλήρης", "κενός")]
NEG = re.compile(r"\b(δεν|δε|μη|μην|όχι)\s+", re.I)
NUM = re.compile(r"(?<![\w.])(\d+)(?![\w])")
TERM = re.compile(r"\b([A-Za-z]{1,6})(\d)\b|\b(TCP|UDP|RAM|SSD|git|C|Dijkstra|commit)\b")


def mutations(s: str, rnd: random.Random) -> dict[str, str]:
    out = {}
    nums = NUM.findall(s)
    if nums:
        n = rnd.choice(nums)
        out["number"] = re.sub(rf"(?<![\w.]){n}(?![\w])", str(int(n) + 1), s, count=1)
        out["invented"] = s.rstrip(".") + f", σε {int(n) * 7 + 3} βήματα."
    else:
        out["invented"] = s.rstrip(".") + ", σε 42 βήματα."
    if NEG.search(s):
        out["negation"] = NEG.sub("", s, count=1)
    m = TERM.search(s)
    if m:
        if m.group(1):
            out["term"] = s[:m.start()] + m.group(1) + str((int(m.group(2)) % 9) + 1) + s[m.end():]
        else:
            swap = {"TCP": "UDP", "UDP": "TCP", "RAM": "ROM", "SSD": "HDD", "git": "svn", "C": "Java",
                    "Dijkstra": "Kruskal", "commit": "branch"}[m.group(3)]
            out["term"] = s[:m.start()] + swap + s[m.end():]
    for a, b in (("≠", "="), (" = ", " ≠ "), (" + ", " - "), (" - ", " + ")):
        if a in s:
            out["formula"] = s.replace(a, b, 1)
            break
    parts = re.split(r",\s+(?=ενώ|επειδή|και|με|όταν|τότε)", s, maxsplit=1)
    if len(parts) == 2 and len(parts[1].split()) >= 4:
        out["omission"] = parts[0].rstrip(",") + "."
    for a, b in ANTONYMS:
        if a in s:
            out["antonym"] = s.replace(a, b, 1)
            break
    return out


def correct(s: str) -> list[str]:
    """Meaning-preserving light rewrites (what a good simplification looks like at sentence level)."""
    out = [s]
    if ", " in s:
        a, b = s.split(", ", 1)
        out.append(a + ". " + b[:1].upper() + b[1:])            # split into two sentences
    out.append(s.replace("ακριβώς ", "").replace("τουλάχιστον ", "τουλάχιστον "))  # (rarely changes meaning)
    out.append(s.replace("Ένα ", "Ένα ").replace("όταν", "εφόσον", 1))
    return list(dict.fromkeys(out))


def lesson_sentences(lesson: str, limit: int = 60) -> list[str]:
    from unibridge import readers
    from unibridge.lessons import doc_blocks
    from unibridge.library import Library
    data = ROOT / "server" / "data"
    lib = Library(data)
    x = next(l for l in json.loads((data / "lessons.json").read_text(encoding="utf-8")) if l["id"] == lesson)
    out = []
    for rid in x["material_resource_ids"]:
        got = lib.resource_bytes(rid)
        if not got:
            continue
        for b in doc_blocks(readers.read_any(*got)):
            for s in re.split(r"(?<=[.;])\s+", b["text"]):
                if 10 <= len(s.split()) <= 35 and re.search(r"[α-ω]", s):
                    out.append(s.strip())
    random.Random(7).shuffle(out)
    return list(dict.fromkeys(out))[:limit]


def run(sentences: list[str], seed: int = 1) -> dict:
    rnd = random.Random(seed)
    caught: dict[str, list[int]] = {}
    for s in sentences:
        for kind, bad in mutations(s, rnd).items():
            if bad == s:
                continue
            v = guards.check_rewrite(s, bad, check_words=False)
            caught.setdefault(kind, [0, 0])
            caught[kind][1] += 1
            caught[kind][0] += 0 if v.ok else 1
    good = [0, 0]
    for s in sentences:
        for g in correct(s):
            v = guards.check_rewrite(s, g, check_words=False)
            good[1] += 1
            good[0] += 1 if v.ok else 0
    return {"sentences": len(sentences), "caught": caught, "correct_passed": good}


def table(res: dict) -> str:
    names = {"number": "αριθμός άλλαξε", "invented": "αριθμός προστέθηκε", "negation": "χάθηκε άρνηση",
             "term": "όρος/μεταβλητή άλλαξε", "formula": "τελεστής τύπου άλλαξε", "omission": "κόπηκε μισή πρόταση",
             "antonym": "λέξη έγινε το αντίθετο"}
    rows = ["| λάθος που φυτεύτηκε | πιάστηκαν | ποσοστό |", "|---|---|---|"]
    tot = [0, 0]
    for k in ("number", "invented", "negation", "term", "formula", "omission", "antonym"):
        if k in res["caught"]:
            c, n = res["caught"][k]
            tot[0] += c
            tot[1] += n
            rows.append(f"| {names[k]} | {c}/{n} | {100 * c / n:.0f}% |")
    rows.append(f"| **σύνολο** | **{tot[0]}/{tot[1]}** | **{100 * tot[0] / max(1, tot[1]):.0f}%** |")
    g = res["correct_passed"]
    rows.append(f"\nΣωστές ελαφριές αναδιατυπώσεις που πέρασαν (δεν απορρίφθηκαν άδικα): {g[0]}/{g[1]} "
                f"({100 * g[0] / max(1, g[1]):.0f}%). Προτάσεις: {res['sentences']}.")
    return "\n".join(rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lesson", default="")
    ap.add_argument("--md", default="")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sents = lesson_sentences(a.lesson) if a.lesson else BUILTIN
    res = run(sents)
    t = table(res)
    print(t)
    if a.md:
        Path(a.md).write_text(t + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
