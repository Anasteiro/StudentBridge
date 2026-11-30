"""Formula spans protected during a rewrite (review R1-2). Measured before: real Krikri adapted only 5/16 math-heavy K03
paragraphs; the guards (correctly) kept the original whenever a symbol changed. Now every formula span is cut out
and replaced by a placeholder @1@, @2@… before the model sees the text, and put back byte-identical after.

A token is "formula" when it has NO Greek letter but has a Latin letter, a digit or a math symbol ("A∈", "Rm×n,x∈",
"⟨r⃗i,x⃗⟩", "n", "1", "(2,3)"). Consecutive formula tokens form one span. Greek words are never masked.
"""
from __future__ import annotations

import re

GREEK = re.compile(r"[Ͱ-Ͽἀ-῿]")
MATHY = re.compile(r"[A-Za-z0-9∈∉⊂⊆∪∩×·÷±∓≠≤≥≈≡∞∑∏∫√∂∇⟨⟩⃗→←⇒⇔^_=+\-*/<>|(){}\[\]°%′″]")
PLACEHOLDER = re.compile(r"@(\d+)@")   # measured: Krikri keeps @n@ in 4/8 paragraphs, ⟦n⟧ in 1/8, [Τn] in 3/8
# Only text with real notation is masked; plain numbers and «n − 1» are already handled by the guards.
STRONG = re.compile(r"[∈∉⊂⊆∪∩×·÷±∓≠≤≥≈≡∞∑∏∫√∂∇⟨⟩⃗⇒⇔=^_]")
EDGE = ".,;:!;»«\"'"          # sentence punctuation stays outside the span

PLACEHOLDER_RULE = ("Τα @1@, @2@ κ.λπ. είναι μαθηματικοί τύποι ή σύμβολα. Γράψε κάθε @αριθμός@ ακριβώς όπως είναι, "
                    "μία φορά, στο ίδιο σημείο της πρότασης. Μην τα εξηγείς και μην τα γράφεις με λέξεις.")


def _is_formula(token: str) -> bool:
    core = token.strip(EDGE)
    return bool(core) and not GREEK.search(core) and bool(MATHY.search(core))


def mask_formulas(text: str) -> tuple[str, list[str]]:
    """Text with each formula span replaced by @i@ (1-based), and the spans in order."""
    if not text or PLACEHOLDER.search(text) or not STRONG.search(text):
        return text, []                                # never re-mask text that already has the marker
    parts = re.split(r"(\s+)", text)
    out: list[str] = []
    spans: list[str] = []
    i = 0
    while i < len(parts):
        tok = parts[i]
        if tok and not tok.isspace() and _is_formula(tok):
            j = i
            while j + 2 < len(parts) and _is_formula(parts[j + 2]):
                j += 2                                   # extend over "space + formula token"
            raw = "".join(parts[i:j + 1])
            lead = raw[: len(raw) - len(raw.lstrip(EDGE))]
            trail = raw[len(raw.rstrip(EDGE)):]
            core = raw[len(lead): len(raw) - len(trail)] if trail else raw[len(lead):]
            spans.append(core)
            out.append(f"{lead}@{len(spans)}@{trail}")
            i = j + 1
        else:
            out.append(tok)
            i += 1
    return "".join(out), spans


def unmask_formulas(text: str, spans: list[str]) -> tuple[str, str]:
    """(restored text, problem). problem is "" when every placeholder appears exactly once and nothing else was
    invented; otherwise a short Greek note and the text is not usable."""
    found = [int(m) for m in PLACEHOLDER.findall(text)]
    missing = [i for i in range(1, len(spans) + 1) if found.count(i) == 0]
    twice = sorted({i for i in found if found.count(i) > 1})
    unknown = sorted({i for i in found if i < 1 or i > len(spans)})
    if missing or twice or unknown:
        bits = []
        if missing:
            bits.append("λείπουν οι τύποι " + ", ".join(f"@{i}@" for i in missing))
        if twice:
            bits.append("επαναλήφθηκαν οι τύποι " + ", ".join(f"@{i}@" for i in twice))
        if unknown:
            bits.append("εμφανίστηκαν τύποι που δεν υπήρχαν")
        return "", "; ".join(bits) + "."
    return PLACEHOLDER.sub(lambda m: spans[int(m.group(1)) - 1], text), ""
