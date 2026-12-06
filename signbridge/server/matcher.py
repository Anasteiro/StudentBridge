"""Turns Greek text into a list of sign tokens.

Each token is one of:
  {"type": "sign",  "id", "gloss", "word", "clip"}   -> a sign from the library
  {"type": "spell", "word", "letters": [...]}        -> fingerspell unknown words
Function words (articles, "και", "να", ...) are dropped, as GSL usually does.
"""
import json
import os
import re
import unicodedata
from pathlib import Path

import clipprep
import homonyms
import lemma
import wordcheck
import wordpolicy
import lexicon

BASE = Path(__file__).resolve().parent
SIGNS_DIR = BASE / "signs"
CLIPS_DIR = SIGNS_DIR / "clips"
LETTERS_DIR = SIGNS_DIR / "letters"
POSES_DIR = SIGNS_DIR / "poses"
AVATARS_DIR = SIGNS_DIR / "avatars"
LIBRARY_FILE = SIGNS_DIR / "library.json"
CLIP_EXTS = (".mp4", ".webm", ".gif")


def normalize(text: str) -> str:
    """Lowercase, remove accents, make final sigma a normal sigma."""
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return t.replace("ς", "σ")


# Words that are skipped. Checked after removing accents.
_STOP = """
ο η το οι τα τον την τη του της των τους τις
στο στη στην στον στα στους στις στης στου σε με για απο προς
και κι η ή να θα ας οτι δηλαδη λοιπον ε εε εεε εμ
μου σου μας σας τους τον την τα το
ειναι ηταν ειμαι εισαι ειμαστε ειστε
οποιος οποια οποιο οποιοι οποιες οποιου οποιας οποιων οποιους οποιον
"""
STOP_NORM = {normalize(w) for w in _STOP.split()}
# Ambiguous words only skipped when written WITHOUT accent
# ("που" = that/which, but "πού" = where; "πως" = that, "πώς" = how).
STOP_RAW = {"που", "πως"}
# Closed set of real Greek conjunctions/prepositions/particles absent from spaCy's open-class lemma index
# (noun/verb/adj/adv) so R0-1 never flags real Greek connectors like "εφόσον"/"είτε"/"λοιπόν" as non-words.
REAL_GREEK_CONNECTORS = frozenset({
    "εφοσον", "ειτε", "ουτε", "επι", "επειδη", "ωστε", "αφου", "καθωσ",
    "ενω", "μηπωσ", "ισωσ", "αρα", "ομωσ", "λοιπον", "δηλαδη", "παρα",
    "μεχρι", "ωσ", "κατω", "πανω", "εκτοσ", "μεσω", "κατα", "υπερ",
})

# Small words the skip list would lose although they carry meaning (Phase 5 audit):
#   "ή" (or) normalises to "η" (the article) and was dropped: "καφέ ή τσάι;" lost its choice. Written WITH its
#   accent it can only be "or"; the GSL Dataset glosses it as a sign of its own (Η, e.g. "ιδιώτη ή δημόσιο").
#   "δε" is the short form of "δεν" and was fingerspelled while "δεν" was signed.
# raw (lower-case, as typed) -> the word whose sign it takes, or the gloss to look up.
#   "κανείς" (nobody, stress on the last syllable) was read as "κάνεις" (you do) and signed ΚΑΝΩ.
MEANINGFUL_RAW = {"ή": ("gloss", "Η"), "δε": ("word", "δεν"), "μα": ("word", "αλλά"), "κανείς": ("word", "κανένας")}
CLITICS = {"μου": "ΜΟΥ", "σου": "ΣΟΥ", "του": "ΤΟΥ", "της": "ΤΗΣ", "μας": "ΜΑΣ", "σας": "ΣΑΣ", "τους": "ΤΟΥΣ"}
# Greek clitics that are ALSO definite articles ("του πίνακα", "της βάσης", "τους φοιτητές"):
# when immediately followed by a non-verb content word, they are articles, NOT possessives (SA5).
AMBIG_ARTICLE_CLITICS = frozenset({"του", "της", "τους"})

# Common Greek endings, for matching other forms of a word (after normalize).
ENDINGS = sorted({
    "ουμε", "ουνε", "ετε", "ειτε", "ουν", "εισ", "ει", "ω", "εσ", "ων", "ου", "οσ",
    "ησ", "ασ", "ια", "ιο", "ιου", "ιων", "ιεσ", "ιοι", "οι", "α", "η", "ο", "ε",
    "ι", "υ", "ομαι", "εται", "ονται", "ομαστε", "ηκε", "ησε", "ισε", "αμε", "ατε",
    "ανε", "ουσα", "μενοσ", "μενη", "μενο", "μενα", "σεισ", "σει", "σουμε", "στε",
    "ματα", "ματοσ", "μα", "εων", "εωσ", "ισ",
}, key=len, reverse=True)


# Fingerspelling pose files use Latin names (Greek file names break when unzipped on Windows).
LETTER_NAMES = dict(zip("αβγδεζηθικλμνξοπρστυφχψω",
    "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron "
    "pi rho sigma tau upsilon phi chi psi omega".split()))


def letter_id(ch: str) -> str:
    """'ώ' -> 'letter-omega'. Non-Greek letters keep their own character."""
    n = normalize(ch)
    return f"letter-{LETTER_NAMES.get(n, n)}"


# How much of a word a suffix rule is allowed to eat. The library is indexed at 3 because its own
# words are dictionary forms and chopping them back is safe. A word arriving from speech is matched
# at 4, deliberately stricter: at 3 the rule turns "πάρα" into "παρ" and finds ΠΑΙΡΝΩ, "άλλος" into
# "αλλ" and finds ΑΛΛΑ. On one real lecture that one character of slack produced 49 confidently
# wrong signs. Longer words are unaffected, because their stem is over the floor either way.
STEM_FLOOR_LIBRARY = 3
STEM_FLOOR_MATCH = 4

# A library word shorter than this is not indexed by its dictionary form. The lemma tables have no
# entry for Greek conjunctions, so a rule meant for nouns rewrites "αλλά" ("but") into the noun
# "αλλάς" - and "άλλες" ("other") lands on the same invented lemma, which would hand every form of
# "άλλος" the sign for "but". Short words need no bridge anyway: they are matched word for word.
LEMMA_FLOOR_LIBRARY = 5

# Verb endings may leave a 3-letter stem standing even at match time. "πάρω", "έρθει", "δώσει", "μάθει"
# are subjunctives the lemma tables do not list, so only the suffix guess finds them - and a floor of
# 4 had cut them off along with "πάρα" and "άλλος". A noun or adjective ending (-α, -ο, -ες, -η) gets
# no such allowance, which is what keeps "πάρα" and "άλλος" away from ΠΑΙΡΝΩ and ΑΛΛΑ.
VERB_ENDINGS = ("ουμε", "ουνε", "ειτε", "ετε", "ουν", "εισ", "ει", "ω", "ε")


def guess_stems(word: str):
    """The suffix guesses for a word off the microphone, most trusted first; empty if nothing strips.

    A word that IS a bare stem ("καν" in "ούτε καν") is not evidence of anything: it would land on
    ΚΑΝΩ only because "κάνω" happens to start the same way, so it yields no guess at all.
    """
    out = []
    s = stem(word, STEM_FLOOR_MATCH)
    if s != word:
        out.append(s)
    for v in VERB_ENDINGS:
        if word.endswith(v) and len(word) - len(v) >= STEM_FLOOR_LIBRARY:
            if word[: -len(v)] not in out:
                out.append(word[: -len(v)])
            break
    return out


def stem(word: str, floor: int = STEM_FLOOR_LIBRARY) -> str:
    for e in ENDINGS:
        if word.endswith(e) and len(word) - len(e) >= floor:
            return word[: -len(e)]
    return word


def coverage(tokens) -> int:
    """Percent of shown tokens the character can really SIGN: a known sign that also has a recording.
    A known word with no recording yet only shows a word card, so it does not count."""
    if not tokens:
        return 0
    signed = sum(1 for t in tokens if t["type"] == "sign" and (t.get("pose") or t.get("clip")))
    return round(100 * signed / len(tokens))


CORE_LIBRARY_FILE = SIGNS_DIR / "library.core.json"


PLAN_FILE = Path(__file__).resolve().parent / "signs" / "meta" / "lecture_plan.json"


def with_plan(signs, plan_file=PLAN_FILE):
    """The lecture plan (signs/meta/lecture_plan.json) on top of the user's own library.json.

    library.json is theirs and never shipped, so new vocabulary arrives in this file instead: signs that
    are not there yet (same id or same gloss = already there, theirs wins), extra trigger words for signs
    that exist, and filler words to skip. A broken or missing plan changes nothing.
    """
    try:
        plan = json.loads(Path(plan_file).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return signs
    signs = [dict(e) for e in signs]
    ids, by_gloss = {e["id"] for e in signs}, {}
    for e in signs:
        by_gloss.setdefault(e["gloss"], e)
    for gloss, extra in (plan.get("words") or {}).items():
        e = by_gloss.get(gloss)
        if e:
            have = {normalize(w) for w in e.get("words", [])}
            e["words"] = list(e.get("words", [])) + [w for w in extra if normalize(w) not in have]
    for n in plan.get("new") or []:
        e = by_gloss.get(n["gloss"])
        if e is not None:                                  # they have this sign: it only learns the word forms
            have = {normalize(w) for w in e.get("words", [])}
            e["words"] = list(e.get("words", [])) + [w for w in n["words"] if normalize(w) not in have]
        elif n["id"] not in ids:
            signs.append({"id": n["id"], "gloss": n["gloss"], "words": list(n["words"]), "pack": n.get("pack", "lecture")})
            ids.add(n["id"])
            by_gloss[n["gloss"]] = signs[-1]
    STOP_NORM.update(normalize(w) for w in plan.get("stop") or [])
    return signs


def collections_count(items):
    out = {}
    for i in items:
        out[i] = out.get(i, 0) + 1
    return out


def media_for(sign_id, lex, poses_dir, clips, poses=None):
    """(pose URL, clip URL) that may play for this sign, or None for each.

    No lexicon (before Phase 1, or rolled back): poses/<id>.json or clips/<id>.* plays, as it always did.
    With a lexicon: ONLY the active version, and only if it is unreviewed or approved. A pending, rejected or
    needs-correction recording never plays, and a recording the lexicon does not know never plays either.
    """
    if poses is None:
        poses = {p.name for p in Path(poses_dir).iterdir()} if Path(poses_dir).exists() else set()
    if lex is None:
        clip = next((f"/clips/{sign_id}{ext}" for ext in CLIP_EXTS if f"{sign_id}{ext}" in clips), None)
        pose = f"/poses/{sign_id}.json" if f"{sign_id}.json" in poses else None
        return pose, clip
    f = lexicon.active_file(lex["signs"].get(sign_id))
    if not f:
        return None, None
    kind, name = f.split("/", 1)
    if kind == "poses" and name in poses:
        return f"/poses/{name}", None
    if kind == "clips" and name in clips:
        return None, f"/clips/{name}"
    return None, None


def compose_number(n: int, have):
    """A number as a sequence of the number signs we have, by place value, the way the GSL Dataset glosses
    them: 23 -> 20 3, 63 -> 60 3, 405 -> 400 5, 1200 -> 1000 200; a two-digit ending with a sign of its own
    stays whole (115 -> 100 15). `have` = the values that have a sign. Returns None when a part has no sign
    (2000 needs a "2000" or a rule for thousands that is not in our evidence) - the caller then shows digits."""
    if n in have:
        return [n]
    parts, digits = [], str(n)
    tail = n % 100
    if tail in have and tail >= 10:
        head = n - tail
        digits = str(head) if head else ""
        parts_tail = [tail]
    else:
        parts_tail = []
    for k, d in enumerate(digits):
        v = int(d) * 10 ** (len(digits) - 1 - k)
        if v:
            parts.append(v)
    parts += parts_tail
    if not parts or any(v not in have for v in parts):
        return None
    return parts


def _verb_like(word: str) -> bool:
    """Does the word look like a verb? Its dictionary forms end like Greek verb lemmas (-ω, -ώ, -ομαι, -άμαι)."""
    for base in lemma.lemmas(word):
        b = normalize(base)
        if b.endswith(("ω", "ομαι", "αμαι", "ουμαι")):
            return True
    return False


class SignLibrary:
    poses_dir, clips_dir = POSES_DIR, CLIPS_DIR   # overridden in reload() by the folder of library.json
    def __init__(self, path: Path = LIBRARY_FILE):
        self.path = path
        # library.json holds the vocabulary as it grows, so an update of the project must never
        # replace it. Only the pristine copy ships; the live one is created from it once.
        if not path.exists() and CORE_LIBRARY_FILE.exists():
            path.write_text(CORE_LIBRARY_FILE.read_text(encoding="utf-8"), encoding="utf-8")
        self.reload()

    def reload(self):
        data = json.loads(self.path.read_text(encoding="utf-8"))
        data["signs"] = with_plan(data["signs"])
        # Built on the side and swapped in at the end: speech is matched on other threads while a page
        # load asks for a reload, and a half-filled table would fingerspell words it actually knows.
        entries, phrases, words, stems, lemmas = {}, {}, {}, {}, {}
        # Media and the quality gate live NEXT TO this library.json (they were read from the app's own
        # folder, so a library copy was checked against the wrong recordings). Same folder for the app itself.
        here = Path(self.path).parent
        self.poses_dir, self.clips_dir = here / "poses", here / "clips"
        clips = {p.name for p in self.clips_dir.iterdir()} if self.clips_dir.exists() else set()
        poses = {p.name for p in self.poses_dir.iterdir()} if self.poses_dir.exists() else set()   # one listing, not one check per sign
        # The quality gate (lexicon.json, Phase 1). Absent = everything plays as before.
        lex, self.lexicon_warning = lexicon.load_for_playback(here)
        self.lexicon = lex
        # Recordings signcheck.py found broken are never played: the sign behaves as if nothing were recorded.
        import signcheck
        self.quarantine = signcheck.load_quarantine(here)
        for raw in data["signs"]:
            e = dict(raw)
            e["pose"], e["clip"] = media_for(e["id"], lex, self.poses_dir, clips, poses)
            if e["id"] in self.quarantine:
                e["pose"], e["quarantined"] = None, True
            rec = lex["signs"].get(e["id"]) if lex else None
            e["status"] = lexicon.sign_status(rec) if lex else "legacy"
            # Kept out of the language model's choices: a sign that exists but may not play (pending,
            # rejected, needs correction). Signs with no recording at all stay offered, as before.
            e["blocked"] = bool(lex) and rec is not None and bool(rec.get("versions")) and not (e["pose"] or e["clip"])
            entries[e["id"]] = e
            for w in e.get("words", []):
                # Dataset labels join the words of a phrase with underscores (ΑΠΟ_ΠΑΝΩ, ΚΑΛΑ_ΔΕΝ).
                # Treated as one long word, nobody could ever type them: split them like spaces.
                toks = tuple(normalize(x) for x in w.replace("_", " ").split())
                if not toks:
                    continue
                if len(toks) > 1:
                    phrases[toks] = e
                else:
                    words.setdefault(toks[0], e)
                    stems.setdefault(stem(toks[0]), e)
                    # Both the written word and its dictionary form, so that any inflection of it
                    # which lemmatises to the same place finds this sign.
                    if len(toks[0]) >= LEMMA_FLOOR_LIBRARY:
                        for base in lemma.lemmas(w.replace("_", " ")):
                            lemmas.setdefault(normalize(base), e)
        letter_imgs = {}
        if LETTERS_DIR.exists():
            for p in LETTERS_DIR.iterdir():
                if p.suffix.lower() in (".png", ".jpg", ".gif", ".webp"):
                    letter_imgs[normalize(p.stem)] = f"/letters/{p.name}"
        self.max_phrase = max((len(k) for k in phrases), default=1)
        self.entries, self.phrases, self.words, self.stems = entries, phrases, words, stems
        self.by_gloss = {}
        for e in entries.values():
            self.by_gloss.setdefault(e["gloss"], e)
        self.numbers = {int(w): e for w, e in words.items() if w.isdigit()}
        self.lemmas, self.letter_imgs = lemmas, letter_imgs

    def _find_clip(self, sign_id: str):
        for ext in CLIP_EXTS:
            if (self.clips_dir / f"{sign_id}{ext}").exists():
                return f"/clips/{sign_id}{ext}"
        return None

    def _find_pose(self, sign_id: str):
        if sign_id in getattr(self, "quarantine", ()):
            return None
        if (self.poses_dir / f"{sign_id}.json").exists():
            return f"/poses/{sign_id}.json"
        return None

    def list(self):
        return [
            {"id": e["id"], "gloss": e["gloss"], "words": e["words"][:4], "pack": e.get("pack", "core"),
             "clip": e["clip"], "pose": e["pose"]}
            for e in self.entries.values()
        ]

    def stats(self):
        packs = {}
        for e in self.entries.values():
            packs[e.get("pack", "core")] = packs.get(e.get("pack", "core"), 0) + 1
        missing = [e["id"] for e in self.entries.values() if not e["clip"]]
        return {
            "signs": len(self.entries),
            "with_clips": len(self.entries) - len(missing),
            "packs": packs,
            "with_poses": sum(1 for e in self.entries.values() if e["pose"]),
            "missing_clips": missing,
            "lexicon": {"present": self.lexicon is not None, "warning": self.lexicon_warning,
                        "statuses": dict(sorted(collections_count(e["status"] for e in self.entries.values()).items()))},
        }

    def _sign(self, e, word):
        t = {"type": "sign", "id": e["id"], "gloss": e["gloss"], "word": word, "clip": e["clip"], "pose": e["pose"]}
        if e["pose"]:
            t["ms"] = self._pose_ms(e["pose"])          # the player needs it to know how far behind it is
            t["tempo"] = self._pose_tempo(e["pose"])    # 1.3 for an isolated (citation-form) recording, else 1.0
        if not (e["pose"] or e["clip"]):
            # Known sign, nothing recorded yet: the character fingerspells the word instead of standing still.
            t["letters"] = self._spell(word)["letters"]
        return t

    def _pose_tempo(self, pose_url):
        self._pose_ms(pose_url)
        return self.__dict__.setdefault("_tempo_cache", {}).get(pose_url, 1.0)

    def _pose_ms(self, pose_url):
        """How long a recorded sign plays: its own frames at its own frame rate (read once)."""
        cache = self.__dict__.setdefault("_ms_cache", {})
        if pose_url not in cache:
            ms = 1200
            try:
                path = Path(self.path).parent / "poses" / os.path.basename(pose_url)
                clip = clipprep.load(path)                 # as it is served: preparation / retraction cut
                n, fps = len(clip.get("frames") or []), clip.get("fps") or 25
                self.__dict__.setdefault("_tempo_cache", {})[pose_url] = clip.get("tempo", 1.0)
                if n:
                    ms = round(1000.0 * n / fps)
            except (OSError, ValueError):
                pass
            cache[pose_url] = ms
        return cache[pose_url]

    def _spell(self, word):
        letters = []
        for ch in word:
            n = normalize(ch)
            if n.isalnum():
                # Shown as a capital WITHOUT accent: in Greek all-caps no letter takes a tonos.
                letters.append({"ch": n.upper(), "img": self.letter_imgs.get(n), "pose": self._find_pose(letter_id(ch))})
        return {"type": "spell", "word": word, "letters": letters}

    def match(self, text: str):
        """Greek text -> sign tokens, annotated with sentence timing and non-manual markers.

        The text is cut into phrases first (see prosody.split_phrases), because the
        punctuation is what tells us where to pause, what is a question and what is
        negated. Dropping it, as the word matcher alone would, turns a sentence into
        a playlist.
        """
        # The local language model may turn spelled words into signs; it never touches anything else,
        # and when it is off or slow this is exactly the matcher's result (see glossify.py).
        # gslplan then puts the signs in GSL order with logged, evidence-backed rules (GSL_RULES=off: Greek order).
        return self.plan(text)[1]

    def plan(self, text: str):
        """(plan, tokens): the structured GSL plan (gslplan-1) and the tokens the player gets.
        Built per call (no shared state): the live socket and /api/match run in different threads."""
        import glossify
        import gslplan
        import salience
        plan, tokens = gslplan.build(self, text, improve=glossify.improve)
        return plan, salience.mark(self, tokens)          # "key": what the player keeps signed when behind

    def _number(self, r):
        """Digits -> number signs (composed when needed), else each digit's sign, else spelled."""
        n = int(r)
        parts = compose_number(n, set(self.numbers)) if len(r) <= 7 else None
        if parts:
            out = [self._sign(self.numbers[v], str(v)) for v in parts]
            if len(parts) > 1:
                for t in out:
                    t["composed"] = r          # the player / review can show that 25 was built as 20 + 5
            return out
        if all(int(ch) in self.numbers for ch in r):
            out = [self._sign(self.numbers[int(ch)], ch) for ch in r]
            for t in out:
                t["digits"] = r
            return out
        return [self._spell(r)]

    def _is_verb_entry(self, e: dict) -> bool:
        """True if library entry represents a verb (used to keep suffix stem fallback safe for unlisted verb forms)."""
        for w in e.get("words") or []:
            nw = normalize(w)
            if nw.endswith(("ω", "ομαι", "αμαι", "ιεμαι", "ουμαι", "ωμαι")):
                return True
        g = normalize(e.get("gloss") or "")
        return g.endswith(("ω", "ομαι", "αμαι", "ιεμαι", "ουμαι", "ωμαι"))

    def match_words(self, text: str, alone: bool = True, asked: bool = False,
                    word_conf: dict[str, float] | None = None):
        """The word-by-word matching of one phrase, with no sentence-level markers.

        `word_conf` (optional): normalized word -> ASR confidence (0..1). When a word is not in the sign
        library and has no Greek lemma (and is not a proper name, number, or safe unlisted verb form), it is
        emitted as a short visible '?' uncertain token instead of being signed or fingerspelled (R0-1).
        """
        # wordpolicy: drop hesitation sounds and stutters, keep the original spelling (English acronyms/symbols need it)
        orig = wordpolicy.clean(wordpolicy.tokenize(text))
        raw = [t.lower() for t in orig]
        norm = [normalize(t) for t in raw]
        out, i = [], 0
        while i < len(raw):
            # 1) multi-word phrases, longest first
            hit = None
            for n in range(min(self.max_phrase, len(raw) - i), 1, -1):
                e = self.phrases.get(tuple(norm[i:i + n]))
                if e:
                    hit = (e, n)
                    break
            if hit:
                tok = dict(self._sign(hit[0], " ".join(raw[i:i + hit[1]])), via="phrase", confidence=1.0)
                out.append(tok)
                i += hit[1]
                continue
            orig_w, r, w = orig[i], raw[i], norm[i]
            first = i == 0
            i += 1
            # English and other Latin-script words: the avatar can only fingerspell the 24 Greek letters.
            if wordpolicy.is_latin(orig_w):
                en = wordpolicy.english(orig, i - 1)
                if en and not wordpolicy.is_latin(en[0]):
                    heard = " ".join(orig[i - 1:i - 1 + en[1]])
                    for t in self.match_words(en[0], alone=False, asked=asked, word_conf=word_conf):
                        t = dict(t)
                        t["via"], t["heard"] = "english", heard
                        out.append(t)
                    i += en[1] - 1
                else:
                    out.append(wordpolicy.caption(orig_w, "acronym" if wordpolicy.is_acronym(orig_w) else "english"))
                continue
            # Formatted numbers (87.5%, 3,14, 10:30) and mixed letter+digit codes (Α2): keep intact as captions
            # so symbols/decimal points are never silently dropped and digits are never sent as missing letter poses.
            if wordpolicy.is_formatted_number(orig_w):
                out.append(wordpolicy.caption(orig_w, "number"))
                continue
            if wordpolicy.is_code(orig_w):
                out.append(wordpolicy.caption(orig_w, "code"))
                continue
            # B3: numbers. "25" used to become two digit "letters" with no motion at all.
            if r.isdigit():
                if int(r) in self.numbers:
                    out.append(dict(self._sign(self.numbers[int(r)], r), confidence=1.0))
                else:
                    for nt in self._number(r):
                        nt.setdefault("confidence", 1.0)
                        out.append(nt)
                continue
            # B1/B2: small words with meaning, before the skip list can drop them
            if r in MEANINGFUL_RAW:
                how, key = MEANINGFUL_RAW[r]
                e = self.by_gloss.get(key) if how == "gloss" else (self.words.get(normalize(key)))
                if e:
                    out.append(dict(self._sign(e, r), confidence=1.0))
                else:
                    out.append(self._spell(r))         # visible, never silently dropped
                continue
            # B4: "πως"/"που" without accents are "that"/"which" - except as the first word, or in a
            # question, where they can only be "how"/"where" ("πως σε λενε" from an engine without accents).
            if r in STOP_RAW and (first or asked):
                e = self.words.get(w)
                if e:
                    out.append(dict(self._sign(e, r), confidence=1.0))
                    continue
            # B5: a weak pronoun right after a noun is a possessive ("το βιβλίο μου" = my book). It is signed
            # when the library has the possessive sign (the GSL Dataset glosses ΔΙΚΟ_ΣΟΥ); otherwise it is
            # skipped as before. Before a verb it is an object ("μου αρέσει") and stays skipped.
            # SA5: "του"/"της"/"τους" before a non-verb content word ("του πίνακα", "της βάσης", "του διαβατηρίου")
            # is the Greek definite article, NOT a possessive clitic ("ΔΙΚΟ_ΤΟΥ" / "ΔΙΚΟ_ΤΗΣ").
            if r in CLITICS and out and out[-1].get("type") == "sign" and i - 2 >= 0 and not _verb_like(raw[i - 2]):
                is_article_before_noun = False
                if r in AMBIG_ARTICLE_CLITICS and i < len(raw):
                    nxt_raw, nxt_norm = raw[i], norm[i]
                    if nxt_norm and nxt_norm not in STOP_NORM and nxt_raw not in STOP_RAW and not _verb_like(nxt_raw):
                        is_article_before_noun = True
                if not is_article_before_noun:
                    e = self.by_gloss.get("ΔΙΚΟ_" + CLITICS[r])
                    if e and (e["pose"] or e["clip"]):   # an inferred sign must be performable, never a bare card
                        t = self._sign(e, r)
                        t["inferred"] = "possessive"
                        t["confidence"] = 1.0
                        out.append(t)
                        continue
            # 2) skip function words - but never the only thing there is.
            if (len(raw) > 1 or not alone) and (r in STOP_RAW or (w in STOP_NORM and w not in ("που", "πωσ"))):
                continue
            # 3) the word itself, then its dictionary form, then safe verb-only stem fallback when lemma tables
            #    miss an inflected verb (e.g. "βλέπεις", "έρθει"). Never guess noun/adj signs from stems of
            #    unknown non-words, and never sign/spell non-words (R0-1).
            asr_conf = word_conf.get(w) if word_conf else None
            e, via = self.words.get(w), "form"
            known = []
            if not e:
                known = lemma.lemmas(r)
                via = "lemma"
                for base in known:
                    e = self.lemmas.get(normalize(base)) or self.words.get(normalize(base))
                    if e:
                        break
                if not e and not known:
                    via = "stem"
                    # Safe fallback: only allow verb-ending stem matches against verb entries (keeps
                    # unlisted Greek verb forms like βλέπεις->ΒΛΕΠΩ, έρθει->ΕΡΧΟΜΑΙ while blocking bogus
                    # noun/adj matches from Whisper mishearings like σχόλος->ΠΑΝΕΠΙΣΤΗΜΙΟ, φορείες->ΦΟΡΕΜΑ).
                    is_verb_form = any(w.endswith(ve) and len(w) - len(ve) >= STEM_FLOOR_LIBRARY for ve in VERB_ENDINGS)
                    if is_verb_form:
                        for guess in guess_stems(w):
                            cand = self.stems.get(guess)
                            if cand and self._is_verb_entry(cand):
                                e = cand
                                break
            # SA5: context-aware homonym disambiguation — never sign an everyday physical sense when the
            # surrounding phrase clearly uses a conflicting technical/idiomatic sense (e.g. σώμα R, ρίζα πολυωνύμου,
            # τελών κυκλοφορίας, βιβλιάριο απορίας).
            hrule = homonyms.check_homonym(norm, i - 1, e.get("gloss", "")) if e else None
            if hrule is not None:
                pref = self.by_gloss.get(hrule.preferred_gloss) if hrule.preferred_gloss else None
                if pref and (pref.get("pose") or pref.get("clip")):
                    e, via = pref, "homonym"
                else:
                    sp = self._spell(r)
                    sp["confidence"] = round(float(asr_conf), 3) if asr_conf is not None else 0.9
                    sp["homonym_blocked"] = hrule.name
                    out.append(sp)
                    continue
            if e:
                tok_conf = float(asr_conf) if asr_conf is not None else (0.7 if via == "stem" else 1.0)
                if asr_conf is not None and asr_conf < 0.35 and via != "form":
                    out.append(wordpolicy.uncertain(orig_w, reason="low_confidence", confidence=asr_conf))
                else:
                    tok = dict(self._sign(e, r), via=via, confidence=round(tok_conf, 3))
                    if hrule is not None:
                        tok["homonym_rule"] = hrule.name
                    out.append(tok)
            else:
                # Word not in library:
                # - Known Greek word (has lemma or in el_words.txt.gz), proper name (capitalised mid-sentence),
                #   or short 1-2 letter symbol -> fingerspell
                # - Otherwise (no lemma, not in Greek word list, not a name/number, len >= 3) -> short visible '?' mark (R0-1)
                is_proper_name = (not first) and bool(orig_w) and orig_w[0].isupper() and not orig_w.isupper()
                is_connector = w in REAL_GREEK_CONNECTORS
                in_el_words = len(w) >= 4 and wordcheck.is_real_word(r)
                if asr_conf is not None and asr_conf < 0.35:
                    out.append(wordpolicy.uncertain(orig_w, reason="low_confidence", confidence=asr_conf))
                elif not known and not in_el_words and not is_connector and lemma.available() and not is_proper_name and len(w) >= 3:
                    out.append(wordpolicy.uncertain(orig_w, reason="non_word", confidence=0.0))
                else:
                    sp = self._spell(r)
                    sp["confidence"] = round(float(asr_conf), 3) if asr_conf is not None else (0.9 if (known or in_el_words) else 0.6)
                    out.append(sp)
        if not out and raw and alone:
            # everything was a function word ("και να"): better to spell the first one than to show nothing
            if wordpolicy.is_latin(orig[0]):
                return [wordpolicy.caption(orig[0], "english")]
            e = self.words.get(norm[0])
            out.append(dict(self._sign(e, raw[0]), confidence=1.0) if e else self._spell(raw[0]))
        return out
