"""Sentence-level timing and non-manual markers for Greek Sign Language.

A list of signs is not an utterance. A signer also uses the rest of the body: the
eyebrows rise on a yes/no question, the head shakes through a negation, the hands
pause at a phrase boundary and the last sign of a sentence is held longer. This
module reads the punctuation and the question/negation words of the Greek text and
writes those instructions onto each sign token, so the avatar can perform a
sentence instead of playing a playlist.

Each token gets:
    nm.brow   -1..1   eyebrows: positive = raised, negative = furrowed
    nm.head   "shake" | "nod" | "tilt" | "forward" | None
    hold      ms to keep the final pose of this sign before moving on
    pause     ms of stillness after this sign (phrase boundary)
    rate      speed multiplier for this sign (below 1 = slower)

!!! DRAFT - NOT YET CHECKED BY A DEAF GSL SIGNER !!!
The rules follow patterns that are documented for several sign languages (raised
brows on polar questions, furrowed brows plus a forward head on content questions,
a headshake spreading over the negated part). Whether they hold for GSL, and with
what strength, has to be confirmed by native signers. Every rule below is tagged
[RULE] so a reviewer can find and correct it in one pass.
"""
import re

from matcher import normalize

# Sentence enders. Greek uses ';' as its question mark; '·' (ano teleia) is a soft break.
# Do not split decimals (3,14 / 87.5%), times (10:30), or dotted identifiers (Node.js).
_QMARK = ";?;"
PHRASE_SPLIT = re.compile(r"((?:[;?!·\n]|(?<!\d),(?!\d)|(?<!\d):(?!\d)|(?<!\w)\.(?!\w)|(?<=\w)\.(?!\w))+)")

# [RULE] Content-question words ("wh" words). Accents stripped, so "πού"/"που" both land here;
# that is deliberate: a question mark elsewhere in the phrase disambiguates.
WH_WORDS = {normalize(w) for w in
            "τι ποιος ποια ποιο ποιοι ποιες ποιον ποιαν ποσο ποσα ποσοι ποσες "
            "ποτε που πως γιατι τινος".split()}

# [RULE] Words that negate what follows them in the same phrase.
NEG_WORDS = {normalize(w) for w in "δεν δε μη μην οχι ουτε καθολου ποτε τιποτα κανενας κανεις".split()}

# Three Greek words mean different things with and without their accent, and removing accents (as the
# matcher does) would mix them up: πού = where / που = that, πώς = how / πως = that, πότε = when / ποτέ = never.
QUESTION_FORM = {"που": "πού", "πως": "πώς", "ποτε": "πότε"}


def is_wh(raw: str, asked: bool) -> bool:
    """Is this word a question word HERE? raw = the word as written, lowercase."""
    w = normalize(raw)
    if w not in WH_WORDS:
        return False
    if w in QUESTION_FORM:
        if raw == QUESTION_FORM[w]:
            return True                 # written with the question accent
        if raw != w:
            return False                # accented the other way (ποτέ = never)
        return asked                    # typed without accents: only a question mark can tell
    return True


def is_neg(raw: str, asked: bool) -> bool:
    w = normalize(raw)
    if w not in NEG_WORDS:
        return False
    if w == "ποτε":
        return raw == "ποτέ" or (raw == w and not asked)
    return True


# [RULE] Openers that are followed by a comma but are not a topic: greetings, thanks, yes/no.
NOT_TOPIC = {normalize(w) for w in
             "καλημερα καλησπερα καληνυχτα γεια χαιρετε ευχαριστω παρακαλω συγγνωμη ναι οχι λοιπον ενταξει οκ".split()}

# [RULE] unreviewed: conditional / temporal protasis openers (when closed by a comma before the main clause,
# the raised-brow marker spreads over the full protasis even if pronoun insertion makes it 4-6 tokens).
CONDITIONAL_OPENERS = {normalize(w) for w in "αν οταν πριν αφου μολις εαν".split()}

# [RULE] Words that affirm.
YES_WORDS = {normalize(w) for w in "ναι βεβαια φυσικα σωστα ακριβως ενταξει οκ".split()}

# [RULE] Strengths and durations. These are the numbers a signer would most likely want changed.
# Brow strengths are deliberately low. A VRM character has no "raise the eyebrows" shape of
# its own, so a raised brow borrows the standard "surprised" expression - which on most models
# also opens the eyes and the mouth. Pushed hard it reads as fright rather than as a question.
BROW_POLAR = 0.45       # yes/no question: brows up and held to the end of the question
# Content question. Was -0.22 (brows drawn together): that is the ASL pattern. The only GSL study found
# (Gavrilescu, Geraci & Mesch 2024, 13 signers) describes a forward head lean and a slight brow RAISE, "optional",
# distribution "yet to be determined". So: no frown, the head lean kept, both labelled tentative (EVIDENCE).
BROW_CONTENT = 0.0
BROW_TOPIC = 0.30       # topic phrase ("Αύριο, πηγαίνω..."): brows up until the comma
HOLD_PHRASE = 120       # extra hold on the last sign of a phrase
HOLD_SENTENCE = 200     # ... of a sentence
HOLD_QUESTION = 240     # a question is held open, waiting for the answer
PAUSE_COMMA = 240
PAUSE_SENTENCE = 320
RATE_FINAL = 0.88       # phrase-final lengthening: the last sign slows down
RATE_EMPHASIS = 0.8


# How well each non-manual marker is supported FOR GSL (Phase 5 audit). Shown to reviewers and in the
# plan; nothing here is a claim of linguistic correctness.
EVIDENCE = {
    "negation": "published-GSL",        # Antzakas 2006 (PhD thesis, City University): headshake or backward head tilt
    "question-content": "tentative-GSL",  # Gavrilescu et al. 2024: forward head lean, optional
    "question-polar": "cross-linguistic", # brow raise is common across sign languages; no GSL study found
    "topic": "cross-linguistic",
    "yes": "cross-linguistic",
}


def _blank():
    return {"brow": 0.0, "head": None}


def split_phrases(text: str):
    """'Αύριο, πού πηγαίνεις;' -> [('Αύριο', ','), ('πού πηγαίνεις', ';')]."""
    out = []
    parts = PHRASE_SPLIT.split(text or "")
    for i in range(0, len(parts), 2):
        body = parts[i].strip()
        mark = (parts[i + 1].strip() if i + 1 < len(parts) else "") or ""
        if body:
            out.append((body, mark[:1]))
    return out


def phrase_kind(body: str, mark: str) -> str:
    """'question-polar' | 'question-content' | 'statement'."""
    raws = re.findall(r"\w+", body.lower())
    asked = bool(mark) and mark in _QMARK      # no mark at all is NOT a question ("" is "in" every string)
    wh = any(is_wh(w, asked) for w in raws)
    # [RULE] A wh word makes it a content question even without the mark only when the
    # phrase is short; otherwise "ξέρω πού μένει" would be read as a question.
    if wh and (asked or len(re.findall(r"\w+", body)) <= 4):
        return "question-content"
    if asked:
        return "question-polar"
    return "statement"


def annotate(phrases):
    """phrases: [(body, mark, tokens)] -> annotates the tokens in place, returns them flat.

    Tokens are the output of Library.match() for that phrase.
    """
    flat = []
    last_i = len(phrases) - 1
    for pi, (body, mark, tokens) in enumerate(phrases):
        if not tokens:
            continue
        kind = phrase_kind(body, mark)
        asked = bool(mark) and mark in _QMARK
        words = [str(t.get("word", "")).lower() for t in tokens]
        raws = [normalize(w) for w in words]
        # [RULE] A headshake starts at the negation word and spreads to the end of the phrase
        # (including multi-word negative signs like "δεν έχω" -> ΔΕΝ_ΕΧΩ).
        neg_from = next(
            (i for i, w in enumerate(words) if is_neg(w, asked) or any(is_neg(p, asked) for p in w.split())),
            None,
        )
        # gslplan moves negation AFTER the predicate (Antzakas 2006); the headshake then covers the predicate too
        scope = next((i for i, t in enumerate(tokens) if t.get("neg_scope")), None)
        if scope is not None and (neg_from is None or scope < neg_from):
            neg_from = scope
        # [RULE] A topic phrase is a short opening phrase closed by a comma (but not a greeting or yes/no);
        # conditional/temporal clauses ("Αν έχεις ερώτηση, ...") may span up to 6 tokens.
        body_first = normalize(re.findall(r"\w+", body.lower())[0]) if re.findall(r"\w+", body.lower()) else ""
        max_topic_len = 6 if body_first in CONDITIONAL_OPENERS else 3
        topic = mark == "," and pi < last_i and len(tokens) <= max_topic_len and not all(w in NOT_TOPIC for w in raws)

        for i, t in enumerate(tokens):
            nm = _blank()
            ev = []
            if kind == "question-polar":
                nm["brow"] = BROW_POLAR
                ev.append(("question-polar", EVIDENCE["question-polar"]))
            elif kind == "question-content":
                nm["brow"] = BROW_CONTENT
                nm["head"] = "forward"
                ev.append(("question-content", EVIDENCE["question-content"]))
            elif topic:
                nm["brow"] = BROW_TOPIC
                nm["head"] = "tilt"
                ev.append(("topic", EVIDENCE["topic"]))
            if neg_from is not None and i >= neg_from:
                nm["head"] = "shake"
                ev.append(("negation", EVIDENCE["negation"]))
            elif raws[i] in YES_WORDS:
                nm["head"] = "nod"
                ev.append(("yes", EVIDENCE["yes"]))
            if ev:
                nm["evidence"] = dict(ev)
            t["nm"] = nm
            t["rate"] = 1.0
            t["hold"] = 0
            t["pause"] = 0
            t["phrase"] = pi

        # Phrase-final lengthening, then the pause that separates phrases.
        end = tokens[-1]
        sentence_end = (bool(mark) and (mark in ".!" or mark in _QMARK)) or pi == last_i
        end["rate"] = RATE_FINAL
        if kind.startswith("question"):
            end["hold"] = HOLD_QUESTION
        else:
            end["hold"] = HOLD_SENTENCE if sentence_end else HOLD_PHRASE
        if pi < last_i:
            end["pause"] = PAUSE_SENTENCE if sentence_end else PAUSE_COMMA
        flat.extend(tokens)
    return flat
