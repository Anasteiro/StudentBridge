"""Which signs carry the meaning of a sentence: the ones the player must not condense when it falls behind.

When an interpreter cannot keep up, they leave out what the audience can do without (omission of redundant material,
Napier 2004; compression strategies, Heyerick 2021: research/PLAN.md) and keep what changes the meaning. The player
(web/signplayer.js sbCondense) shows the other signs as captions first; a sign marked here with "key": true stays
signed. Kept, each for a reason that does not depend on taste:
  negation    - without it the sentence means the opposite ("δεν", "μην", "όχι", "ποτέ", "τίποτα", ...)
  question    - the wh-sign is the question (ΠΟΥ, ΤΙ, ΠΟΙΟΣ, ...)
  number      - a number cannot be recovered from context ("5 κορυφές")
  lecture     - a term from the course itself (library packs "lecture" and "university"): the point of the lecture
Whether a sign repeats something just signed (given information) is decided by the player, which knows what it signed.
"""
from __future__ import annotations

import gslplan
import prosody
from matcher import normalize

NEG_GLOSSES = {"ΟΧΙ", "ΔΕΝ", "ΤΙΠΟΤΑ", "ΠΟΤΕ", "ΚΑΝΕΝΑΣ", "ΚΑΘΟΛΟΥ", "ΑΠΑΓΟΡΕΥΕΤΑΙ"}
TOPIC_PACKS = {"lecture", "university"}


def why_key(t: dict, number_ids: set, packs: dict) -> str | None:
    """The reason a token must stay signed, or None."""
    if t.get("type") != "sign":
        return None
    word = normalize(t.get("word") or "")
    gloss = normalize(t.get("gloss") or "").upper()
    if word in prosody.NEG_WORDS or gloss in NEG_GLOSSES:
        return "negation"
    if gloss in gslplan.WH or word in prosody.WH_WORDS:
        return "question"
    if t.get("composed") or t.get("digits") or t.get("id") in number_ids or any(c.isdigit() for c in word):
        return "number"
    if packs.get(t.get("id")) in TOPIC_PACKS:
        return "lecture"
    return None


def mark(lib, tokens: list) -> list:
    """Adds "key": "<reason>" to the tokens that must stay signed (in place; returns the list)."""
    number_ids = {e["id"] for e in getattr(lib, "numbers", {}).values()}
    packs = {sid: e.get("pack") for sid, e in getattr(lib, "entries", {}).items()}
    for t in tokens:
        why = why_key(t, number_ids, packs)
        if why:
            t["key"] = why
    return tokens
