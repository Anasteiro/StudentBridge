"""Greek sentence -> a structured GSL plan (gslplan-1), then the ordered sign tokens the player needs. Phase 5.

The word matcher (matcher.py) finds a sign per Greek word, in GREEK order. GSL is not Greek in other words:
this module adds a sentence-level step, with ONLY rules that have published GSL evidence or a measured
pattern in the GSL Dataset - each applied rule is logged in the plan with its source, so every output can be
traced and any rule switched off (RULES, below; settings: GSL_RULES=wh_final,neg_post,...).

Evidence (see the Phase 5 audit document):
  wh_final   the wh-sign goes last. Koraka 2021 (9 native signers: "consistently sentence-final");
             Gavrilescu et al. 2024 (13 signers; final, initial and doubled occur); GSL Dataset train: 42/51.
  neg_post   negation after the predicate. Antzakas 2006 (PhD thesis): "negative particles and negation
             signs occur in post-predicate position".
  sov        object before the verb. Koraka 2021: 77 % (134/174) of objects preverbal; NOT for "make/build"
             verbs (SVO) and no preference for spatial verbs ("go") - those keep Greek order. Preliminary study.
  pronoun    a 1st/2nd-person verb with no pronoun gets ΕΓΩ / ΕΣΥ in front: GSL Dataset train, 162/276
             sentences carry an explicit ΕΓΩ/ΕΣΥ although Greek drops the subject. A corpus pattern
             (public-service dialogues), not a published rule: lowest confidence.

What the plan does NOT claim: correct GSL. It is a technical representation whose rules can be checked.
Item status:  signed | phrase | composed | digits | spelled (no sign; fingerspelled) | inferred
Confidence:   how the sign was found (exact form > dictionary form > suffix guess / model) times rule penalties.
"""
from __future__ import annotations

import os
import re

import prosody
from matcher import normalize, _verb_like

VERSION = "gslplan-1"
WH = {"ΠΟΥ", "ΠΩΣ", "ΤΙ", "ΠΟΤΕ", "ΓΙΑΤΙ", "ΠΟΙΟΣ", "ΠΟΣΟ", "ΠΟΣΑ", "ΠΟΙΟ", "ΠΟΙΑ"}
# accented question words that cannot be anything else ("γιατί" can also be "because": only clause-initial)
WH_FORMS = {"πού", "πώς", "πότε", "ποιος", "ποια", "ποιο", "ποιοι", "ποιες", "ποιον", "πόσο", "πόσα", "πόσοι",
            "πόσες", "τι"}
NEG_WORDS = {"δεν", "δε", "μην", "μη"}       # sentential negation particles (not "όχι" as an answer)
# Koraka 2021: plain EFFECTIVE verbs (make, build) are SVO; SPATIAL verbs (go, fly) show no preference.
KEEP_ORDER_VERBS = {"ΚΑΝΩ", "ΦΤΙΑΧΝΩ", "ΧΤΙΖΩ", "ΔΗΜΙΟΥΡΓΩ", "ΠΗΓΑΙΝΩ", "ΕΡΧΟΜΑΙ", "ΠΕΤΑΩ", "ΤΡΕΧΩ", "ΓΥΡΙΖΩ",
                     "ΦΕΥΓΩ", "ΜΠΑΙΝΩ", "ΒΓΑΙΝΩ"}
EVIDENCE = {
    "wh_final": ("published-GSL", "Koraka 2021; Gavrilescu et al. 2024; GSL Dataset 42/51"),
    "neg_post": ("published-GSL", "Antzakas 2006"),
    "sov": ("preliminary-GSL", "Koraka 2021 (9 signers, preliminary)"),
    "pronoun": ("corpus-pattern", "GSL Dataset train 162/276"),
    # [RULE] unreviewed: cross-linguistic sign-language grammar patterns, not yet checked by a Deaf ΕΝΓ signer.
    "clock_time": ("[RULE] unreviewed", "cross-linguistic clock time (στις N -> N ΩΡΑ); unreviewed by Deaf signer"),
    "time_first": ("[RULE] unreviewed", "cross-linguistic time-first framing; unreviewed by Deaf signer"),
    "loc_ground_first": ("[RULE] unreviewed", "cross-linguistic figure-ground spatial order; unreviewed by Deaf signer"),
    "quant_post": ("[RULE] unreviewed", "post-nominal quantifier order; unreviewed by Deaf signer"),
}
RULES = ("wh_final", "neg_post", "sov", "pronoun", "clock_time", "time_first", "loc_ground_first", "quant_post")
# On by default. "sov" and "quant_post" are implemented but OFF by default: on the GSL Dataset splits
# they lowered gloss-order agreement with the reference corpus; until a Deaf ΕΝΓ signer says otherwise,
# Greek order is kept for objects and pre-nominal quantifiers.
DEFAULT_RULES = ("wh_final", "neg_post", "pronoun", "clock_time", "time_first", "loc_ground_first")
# formulas and clause openers that stay in front of an inserted subject pronoun ("ΓΕΙΑ ΕΓΩ...", "ΑΝ ΕΣΥ...")
OPENERS = {"ΓΕΙΑ", "ΚΑΛΗΜΕΡΑ", "ΚΑΛΗΣΠΕΡΑ", "ΕΝΤΑΞΕΙ", "ΝΑΙ", "ΠΑΡΑΚΑΛΩ", "ΕΥΧΑΡΙΣΤΩ", "ΣΥΓΓΝΩΜΗ",
           "ΑΝ", "ΟΤΑΝ", "ΠΡΙΝ", "ΑΦΟΥ", "ΜΟΛΙΣ"}
NO_PRONOUN = {"ΕΥΧΑΡΙΣΤΩ", "ΠΑΡΑΚΑΛΩ", "ΚΑΛΗΜΕΡΑ", "ΚΑΛΗΣΠΕΡΑ", "ΣΥΓΓΝΩΜΗ"}
CONF_VIA = {"phrase": 0.95, "form": 0.95, "lemma": 0.85, "stem": 0.55, "llm": 0.6}
PENALTY = {"published-GSL": 0.97, "preliminary-GSL": 0.85, "corpus-pattern": 0.8, "[RULE] unreviewed": 0.85}

# [RULE] unreviewed lexical sets for time_first, clock_time, loc_ground_first, quant_post.
TIME_HEADS = {"ΣΗΜΕΡΑ", "ΑΥΡΙΟ", "ΧΘΕΣ", "ΤΩΡΑ", "ΦΕΤΟΣ"}
TIME_PARTS = {"ΠΡΩΙ", "ΒΡΑΔΥ"}
TIME_UNITS = {"ΩΡΑ", "ΜΕΡΑ", "ΗΜΕΡΑ", "ΛΕΠΤΟ", "ΜΗΝΑΣ", "ΕΒΔΟΜΑΔΑ", "ΧΡΟΝΟΣ"}
TIME_MODS = {"ΑΛΛΟΣ", "ΑΛΛΟ", "ΕΠΟΜΕΝΟΣ", "ΠΡΟΗΓΟΥΜΕΝΟΣ", "ΚΑΘΕ"}
LOC_MARKERS = {"ΠΑΝΩ", "ΚΑΤΩ", "ΜΕΣΑ", "ΕΞΩ", "ΔΙΠΛΑ", "ΚΟΝΤΑ", "ΠΙΣΩ", "ΜΠΡΟΣΤΑ", "ΑΠΕΝΑΝΤΙ"}
QUANTIFIERS = {"ΠΟΛΥ", "ΟΛΑ", "ΛΙΓΟ"}
_CLOCK_RE = re.compile(r"\b(?:στις|στη|στην)\s+(\d{1,2})\b", re.IGNORECASE)
_IN_TIME_RE = re.compile(r"\bσε\s+\d+\s+\w+", re.IGNORECASE)
_LOC_PREP_RE = re.compile(
    r"\b(?:πάνω|πανω|κάτω|κατω|μέσα|μεσα|έξω|εξω|δίπλα|διπλα|κοντά|κοντα|πίσω|πισω|μπροστά|μπροστα|απέναντι|απεναντι)"
    r"(?:\s+(?:από|απο|σε|στο|στη|στην|στον|στα|στου|στους|στις))?"
    r"(?:\s+(?:το|τη|την|τον|τα|του|της|των))?\s+(\w+)",
    re.IGNORECASE,
)


def enabled_rules():
    v = os.environ.get("GSL_RULES", "")
    if v.strip().lower() == "off":
        return set()
    if v.strip():
        return {r.strip() for r in v.split(",") if r.strip() in RULES}
    return set(DEFAULT_RULES)


# words that end in -ω but never inflect: adverbs and the currency (found on the test split, see phase5 doc)
NOT_VERBS = {"κατω", "πανω", "εξω", "πισω", "ανω", "μεσω", "ευρω", "εμπρος"}


def _person(raw: str):
    """1 / 2 from the Greek verb ending, else None. Polite plural 'εσείς' -> 2 (the corpus signs ΕΣΥ)."""
    w = normalize(raw)
    if re.search(r"(ουμε|ουμαστε|αμε|ομαστε)$", w):
        return None                 # 1st plural: ΕΜΕΙΣ is not in our evidence - no insertion
    if re.search(r"(εισ|ετε|ειτε|εστε|ασαι|εσαι|ατε)$", w):
        return 2
    if re.search(r"(ω|ομαι|ουμαι|αμαι)$", w):
        return 1
    return None


def _role(t, asked):
    g = t.get("gloss")
    w = str(t.get("word", "")).lower()
    if t.get("type") == "spell":
        return "name" if str(t.get("word", ""))[:1].isupper() else "unknown"
    if t.get("type") == "caption":
        return "name"                # shown as text where it was said: never moved by word-order rules
    if g in WH and asked:
        return "wh"
    if normalize(w) in NEG_WORDS or (g == "ΟΧΙ" and w not in ("όχι", "οχι")):
        return "neg"
    if t.get("composed") or t.get("digits") or w.isdigit():
        return "number"
    if t.get("inferred") == "possessive":
        return "possessive"
    if (" " not in w and normalize(w) not in NOT_VERBS and str(g or "").endswith(("Ω", "ΜΑΙ", "ΕΙ"))
            and (_verb_like(w) or _person(w) is not None)):
        # both: the Greek word inflects like a verb AND the sign is a verb's citation form
        # ("κανείς" = nobody inflects like "κάνεις" but is signed ΚΑΝΕΝΑΣ - not a verb)
        return "verb"
    return "content"


def _status(t):
    if t.get("type") == "spell":
        return "spelled"
    if t.get("type") == "caption":
        return "captioned"
    if t.get("composed"):
        return "composed"
    if t.get("digits"):
        return "digits"
    if t.get("inferred"):
        return "inferred"
    return "phrase" if t.get("via") == "phrase" else "signed"


def _item(t, asked):
    via = t.get("via") or ("spell" if t.get("type") == "spell" else "caption" if t.get("type") == "caption" else "form")
    return {"gloss": t.get("gloss"), "id": t.get("id"), "words": t.get("word"), "role": _role(t, asked),
            "status": _status(t), "via": via, "conf": CONF_VIA.get(via, 0.4 if t.get("type") == "spell" else 0.3 if t.get("type") == "caption" else 0.7),
            "token": t}


def plan_clause(lib, body, mark, items, rules):
    """items in Greek order -> (items in planned order, rule log)."""
    asked = bool(mark) and mark in prosody._QMARK
    kind = prosody.phrase_kind(body, mark)
    log = []
    seq = list(items)

    def moved(rule, what):
        level, src = EVIDENCE[rule]
        log.append({"rule": rule, "evidence": level, "source": src, "moved": what})
        for it in seq:
            if it["gloss"] in what:
                it["conf"] = round(it["conf"] * PENALTY[level], 3)

    # 0. clock_time ([RULE] unreviewed): "στις 10" / "Στις 12 τελειώνουμε" -> insert performable ΩΡΑ after hour
    clock_hours = {int(m.group(1)) for m in _CLOCK_RE.finditer(body) if 1 <= int(m.group(1)) <= 24}
    if "clock_time" in rules and clock_hours and "ΩΡΑ" not in {it["gloss"] for it in seq}:
        e_ora = lib.by_gloss.get("ΩΡΑ")
        if e_ora and (e_ora.get("pose") or e_ora.get("clip")):
            for idx, it in enumerate(seq):
                w_num = it.get("token", {}).get("composed") or it.get("words") or ""
                if it["role"] == "number" and str(w_num).isdigit() and int(w_num) in clock_hours:
                    # Skip to end of a composed multi-sign number (e.g. 20 + 2 for 22)
                    end_i = idx
                    while end_i + 1 < len(seq) and seq[end_i + 1].get("token", {}).get("composed") == w_num and w_num:
                        end_i += 1
                    tok_ora = dict(lib._sign(e_ora, ""), via="rule")
                    ora_it = {
                        "gloss": "ΩΡΑ", "id": e_ora["id"], "words": "", "role": "time",
                        "status": "inferred", "via": "rule", "conf": 0.75, "token": tok_ora,
                    }
                    seq.insert(end_i + 1, ora_it)
                    log.append({"rule": "clock_time", "evidence": EVIDENCE["clock_time"][0],
                                "source": EVIDENCE["clock_time"][1], "inserted": ["ΩΡΑ"], "from": f"στις {w_num}"})
                    break

    verbs = [i for i, it in enumerate(seq) if it["role"] == "verb"]
    # 1. pronoun: a 1st/2nd-person verb with no pronoun in the clause
    if "pronoun" in rules and verbs:
        v = seq[verbs[0]]
        p = _person(v["words"] or "")
        have = {it["gloss"] for it in seq}
        want = {1: "ΕΓΩ", 2: "ΕΣΥ"}.get(p)
        if want and v["gloss"] not in NO_PRONOUN and want not in have and not ({"ΕΓΩ", "ΕΣΥ"} & have) and want in lib.by_gloss \
                and (lib.by_gloss[want].get("pose") or lib.by_gloss[want].get("clip")):  # inferred: only if performable
            e = lib.by_gloss[want]
            tok = dict(lib._sign(e, ""), via="rule")
            it = {"gloss": want, "id": e["id"], "words": "", "role": "pronoun", "status": "inferred", "via": "rule",
                  "conf": 0.6, "token": tok}
            at = 0
            while at < len(seq) and seq[at]["gloss"] in OPENERS:
                at += 1                     # "ΓΕΙΑ ΕΓΩ ΜΠΟΡΩ ...": greetings/openers stay in front of the subject
            seq.insert(at, it)
            log.append({"rule": "pronoun", "evidence": EVIDENCE["pronoun"][0], "source": EVIDENCE["pronoun"][1],
                        "inserted": [want], "from": v["words"]})
    # 1b. time_first ([RULE] unreviewed): front temporal adverbials / phrases after openers
    # (requires >= 3 tokens so a bare 2-sign post-topic comment like "αρχίζει αύριο" keeps its focus order).
    if "time_first" in rules and len(seq) >= 3:
        front_at = 0
        while front_at < len(seq) and seq[front_at]["gloss"] in OPENERS:
            front_at += 1
        span = None
        # Case A: clock-time phrase "[number...] ΩΡΑ" from "στις <hour>"
        if clock_hours:
            for i in range(front_at, len(seq)):
                if seq[i]["gloss"] == "ΩΡΑ" and i > front_at and seq[i - 1]["role"] == "number":
                    s = i - 1
                    while s > front_at and seq[s - 1]["role"] == "number":
                        s -= 1
                    span = (s, i + 1)
                    break
        # Case B: "σε <number> <time_unit>" (e.g. "σε 3 μέρες")
        if span is None and _IN_TIME_RE.search(body):
            for i in range(front_at, len(seq) - 1):
                if seq[i]["role"] == "number" and seq[i + 1]["gloss"] in TIME_UNITS:
                    s = i
                    while s > front_at and seq[s - 1]["role"] == "number":
                        s -= 1
                    span = (s, i + 2)
                    break
        # Case C: explicit time adverbial (ΣΗΜΕΡΑ, ΑΥΡΙΟ, ΧΘΕΣ, ΤΩΡΑ, ΦΕΤΟΣ, ΜΕΤΑ, ΠΡΩΙ, ΒΡΑΔΥ) + adjacent time token,
        # or "<TIME_MOD> <TIME_UNIT>" (e.g. "άλλη εβδομάδα")
        if span is None:
            for i in range(front_at, len(seq)):
                g = seq[i]["gloss"]
                if g in TIME_HEADS and seq[i]["role"] != "wh":
                    e_i = i + 1
                    while e_i < len(seq) and seq[e_i]["gloss"] in (TIME_HEADS | TIME_PARTS | TIME_UNITS):
                        e_i += 1
                    span = (i, e_i)
                    break
                if g in TIME_MODS and i + 1 < len(seq) and seq[i + 1]["gloss"] in TIME_UNITS:
                    span = (i, i + 2)
                    break
        if span is not None and span[0] > front_at:
            chunk = seq[span[0]:span[1]]
            # In ΕΝΓ, "άλλη εβδομάδα" -> "ΕΒΔΟΜΑΔΑ ΑΛΛΟΣ" (noun before modifier)
            if len(chunk) == 2 and chunk[0]["gloss"] in TIME_MODS and chunk[1]["gloss"] in TIME_UNITS:
                chunk = [chunk[1], chunk[0]]
            del seq[span[0]:span[1]]
            seq[front_at:front_at] = chunk
            moved("time_first", [c["gloss"] for c in chunk if c.get("gloss")])
    # 1c. loc_ground_first ([RULE] unreviewed): spatial Ground + Locative before Figure/Action
    if "loc_ground_first" in rules and len(seq) >= 2:
        front_at = 0
        while front_at < len(seq) and seq[front_at]["gloss"] in (OPENERS | TIME_HEADS | TIME_UNITS):
            front_at += 1
        loc_idx = next((i for i in range(front_at, len(seq)) if seq[i]["gloss"] in LOC_MARKERS), None)
        if loc_idx is not None:
            # Check for a following ground content/name token ("έξω από την πόρτα" -> ΕΞΩ ΠΟΡΤΑ -> ΠΟΡΤΑ ΕΞΩ)
            g_idx = None
            if loc_idx + 1 < len(seq) and seq[loc_idx + 1]["role"] in ("content", "name", "unknown", "pronoun"):
                g_idx = loc_idx + 1
            if g_idx is not None:
                ground_it = seq.pop(g_idx)
                loc_it = seq.pop(loc_idx)
                seq[front_at:front_at] = [ground_it, loc_it]
                moved("loc_ground_first", [x["gloss"] for x in (ground_it, loc_it) if x.get("gloss")])
            elif loc_idx > front_at:
                # Locative sign present whose ground wasn't in the library ("κάτω από τη γραμμή" -> ΚΑΤΩ ΑΡΙΘΜΟΣ)
                loc_it = seq.pop(loc_idx)
                seq.insert(front_at, loc_it)
                moved("loc_ground_first", [loc_it["gloss"]])
        else:
            # Locative preposition in Greek text whose sign is missing ("πάνω στο τραπέζι", "δίπλα στον πίνακα")
            m_loc = _LOC_PREP_RE.search(body)
            if m_loc:
                g_norm = normalize(m_loc.group(1))
                g_idx = next(
                    (i for i in range(front_at, len(seq))
                     if i > front_at and seq[i]["role"] in ("content", "name")
                     and normalize(seq[i].get("words") or "") == g_norm),
                    None,
                )
                if g_idx is not None:
                    ground_it = seq.pop(g_idx)
                    seq.insert(front_at, ground_it)
                    moved("loc_ground_first", [ground_it["gloss"]])
    # 1d. quant_post ([RULE] unreviewed): post-nominal quantifier ("πολλά βιβλία" -> "ΒΙΒΛΙΟ ΠΟΛΥ")
    if "quant_post" in rules and len(seq) >= 2:
        swapped = []
        i = 0
        while i + 1 < len(seq):
            if seq[i]["gloss"] in QUANTIFIERS and seq[i + 1]["role"] == "content" and seq[i + 1]["gloss"] not in (QUANTIFIERS | TIME_HEADS | LOC_MARKERS):
                seq[i], seq[i + 1] = seq[i + 1], seq[i]
                swapped.append(seq[i + 1]["gloss"])
                i += 2
            else:
                i += 1
        if swapped:
            moved("quant_post", swapped)
    # 2. sov: objects (content/number/possessive after the verb) move before it - not for keep-order verbs
    if "sov" in rules:
        vi = next((i for i, it in enumerate(seq) if it["role"] == "verb"), None)
        if vi is not None and seq[vi]["gloss"] not in KEEP_ORDER_VERBS:
            j = vi + 1
            while j < len(seq) and seq[j]["role"] in ("content", "number", "possessive", "name", "unknown"):
                j += 1
            if j > vi + 1:
                verb = seq.pop(vi)
                seq.insert(j - 1, verb)
                moved("sov", [verb["gloss"]])
    # 3. neg_post: a negation particle before the predicate goes right after it
    if "neg_post" in rules:
        ni = next((i for i, it in enumerate(seq) if it["role"] == "neg"), None)
        vi = max((i for i, it in enumerate(seq) if it["role"] == "verb"), default=None)
        if ni is not None and vi is not None and ni < vi:
            neg = seq.pop(ni)
            vi = max(i for i, it in enumerate(seq) if it["role"] == "verb")
            seq.insert(vi + 1, neg)
            seq[vi]["neg_scope"] = True
            moved("neg_post", [neg["gloss"]])
    # 4. wh_final: in a content question, the (single) wh-sign goes last
    if "wh_final" in rules and asked:
        whs = [i for i, it in enumerate(seq) if it["role"] == "wh"]
        if len(whs) == 1 and whs[0] != len(seq) - 1:
            wh = seq.pop(whs[0])
            seq.append(wh)
            moved("wh_final", [wh["gloss"]])
    return seq, log, kind


def build(lib, text, improve=None):
    """text -> (plan, tokens). `improve` = glossify.improve (or None)."""
    rules = enabled_rules()
    phrases = prosody.split_phrases(text)
    alone = len(phrases) <= 1
    clauses, flat = [], []
    for body, mark in phrases:
        asked = bool(mark) and mark in prosody._QMARK
        inferred_q = False
        if not mark and not asked:
            # No punctuation (speech engines and the GSL Dataset often have none): a clause holding an
            # accented question word (πού/πώς/πότε/ποιος/πόσο/τι; "γιατί" only first, it is also "because")
            # is a content question - flagged as inferred, lower confidence.
            ws = [w.lower() for w in re.findall(r"\w+", body)]
            if ws and (any(w in WH_FORMS for w in ws) or ws[0] == "γιατί"):
                asked, inferred_q, mark = True, True, ";"
        toks = lib.match_words(body, alone, asked=asked)
        if improve:
            toks = improve(lib, body, toks)
        items = [_item(t, asked) for t in toks]
        seq, log, kind = plan_clause(lib, body, mark, items, rules)
        for it in seq:
            if it.get("neg_scope"):
                it["token"]["neg_scope"] = True
        conf = round(min((it["conf"] for it in seq), default=1.0), 3)
        if inferred_q:
            log.insert(0, {"rule": "question_from_wh_word", "evidence": "implementation-assumption",
                           "source": "no punctuation; the clause holds an accented wh-word"})
            conf = round(conf * 0.9, 3)
        clauses.append({"text": body, "mark": mark, "type": kind, "rules": log, "confidence": conf,
                        "items": [{k: v for k, v in it.items() if k != "token"} for it in seq]})
        flat.append((body, mark, [it["token"] for it in seq]))
    tokens = prosody.annotate(flat) if flat else []
    plan = {"version": VERSION, "input": text, "rules_enabled": sorted(rules), "clauses": clauses,
            "missing": [it["words"] for c in clauses for it in c["items"] if it["status"] == "spelled"],
            "confidence": min((c["confidence"] for c in clauses if c["items"]), default=0.0)}
    return plan, tokens
