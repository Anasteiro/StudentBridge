"""What to do with words the sign library can't take as they are: English and other Latin-script words, speech
disfluencies (stutters, fillers) and repetition from the speech recogniser.

Why (found on lecture-style text, see tests/test_wordpolicy.py):
  * Greek lectures are full of English terms ("data", "AI", "deadline", "Dijkstra"). They were fingerspelled with
    letters the avatar has no movement for (only the 24 Greek letters are recorded), so the character froze while
    the "spelling" ran, and fell behind the speaker.
  * Whisper repeats words when the speaker stutters or speaks fast ("μάθημα μάθημα μάθημα").

Policy, safest first:
  1. a known English term       -> its usual Greek word, then the normal Greek matching (sign, lemma or spelling)
  2. any other Latin-script word -> shown as a short caption card (never letters the avatar can't make)
  3. a word repeated 2+ times in a row -> signed once (except intensifiers like "πολύ πολύ", which mean something)
  4. pure hesitation sounds (εεε, εμμ, μμμ, χμ...) -> skipped
The English list is a vocabulary aid, not a translation engine: [RULE] unreviewed by a Deaf signer; each Greek
word is the ordinary Greek term a Greek lecturer would use for the English one.
"""
from __future__ import annotations

import re
import unicodedata

LATIN = re.compile(r"[A-Za-z]")
# Preserves symbols that carry meaning in lecture text: C++, C#, Node.js, e-mail, TCP/IP, 87.5%, 3,14, 10:30.
TOKEN_RE = re.compile(
    r"[A-Za-z][A-Za-z0-9]*(?:\+\+|#)"
    r"|\d+(?:[.,:]\d+)*%?"
    r"|[A-Za-z][A-Za-z0-9]*(?:[.\-/][A-Za-z0-9]+)+"
    r"|\w+"
)

# English (lower case) -> Greek word. Lecture / university / computing vocabulary heard in Greek classes.
EN_TERMS = {
    "algorithm": "αλγόριθμος", "algorithms": "αλγόριθμος", "data": "δεδομένα", "dataset": "δεδομένα",
    "database": "βάση δεδομένων", "computer": "υπολογιστής", "computers": "υπολογιστής", "pc": "υπολογιστής",
    "laptop": "υπολογιστής", "program": "πρόγραμμα", "programs": "πρόγραμμα", "programming": "προγραμματισμός",
    "code": "κώδικας", "coding": "προγραμματισμός", "software": "λογισμικό", "hardware": "υλικό",
    "function": "συνάρτηση", "functions": "συνάρτηση", "variable": "μεταβλητή", "variables": "μεταβλητή",
    "graph": "γράφος", "graphs": "γράφος", "tree": "δέντρο", "list": "λίστα", "array": "πίνακας",
    "table": "πίνακας", "set": "σύνολο", "string": "συμβολοσειρά", "loop": "βρόχος", "input": "είσοδος",
    "output": "έξοδος", "error": "λάθος", "bug": "λάθος", "debug": "διόρθωση", "test": "τεστ", "tests": "τεστ",
    "network": "δίκτυο", "internet": "ίντερνετ", "online": "ίντερνετ", "web": "ίντερνετ", "server": "διακομιστής",
    "file": "αρχείο", "files": "αρχείο", "folder": "φάκελος", "email": "μέιλ", "mail": "μέιλ", "e-mail": "μέιλ",
    "link": "σύνδεσμος", "video": "βίντεο", "slide": "διαφάνεια", "slides": "διαφάνεια", "notes": "σημειώσεις",
    "project": "εργασία", "assignment": "εργασία", "homework": "εργασία", "deadline": "προθεσμία",
    "exam": "εξέταση", "exams": "εξέταση", "quiz": "τεστ", "lab": "εργαστήριο", "lecture": "διάλεξη",
    "course": "μάθημα", "class": "μάθημα", "teacher": "καθηγητής", "professor": "καθηγητής",
    "student": "φοιτητής", "students": "φοιτητής", "university": "πανεπιστήμιο", "team": "ομάδα",
    "meeting": "συνάντηση", "example": "παράδειγμα", "problem": "πρόβλημα", "solution": "λύση",
    "result": "αποτέλεσμα", "results": "αποτέλεσμα", "method": "μέθοδος", "model": "μοντέλο",
    "models": "μοντέλο", "system": "σύστημα", "systems": "σύστημα", "application": "εφαρμογή",
    "app": "εφαρμογή", "apps": "εφαρμογή", "user": "χρήστης", "users": "χρήστης", "language": "γλώσσα",
    "number": "αριθμός", "numbers": "αριθμός", "theory": "θεωρία", "theorem": "θεώρημα", "proof": "απόδειξη",
    "definition": "ορισμός", "time": "χρόνος", "memory": "μνήμη", "machine": "μηχανή", "learning": "μάθηση",
    "ok": "εντάξει", "okay": "εντάξει", "yes": "ναι", "no": "όχι", "thanks": "ευχαριστώ", "sorry": "συγγνώμη",
    "hello": "γεια", "hi": "γεια", "bye": "γεια", "please": "παρακαλώ", "question": "ερώτηση",
    "questions": "ερώτηση", "answer": "απάντηση", "fast": "γρήγορα", "easy": "εύκολο", "hard": "δύσκολο",
    "difficult": "δύσκολο", "important": "σημαντικό", "simple": "απλό", "basic": "βασικό",
}
# Two-word English terms, checked before single words.
EN_PHRASES = {("machine", "learning"): "μηχανική μάθηση", ("deep", "learning"): "μηχανική μάθηση",
              ("artificial", "intelligence"): "τεχνητή νοημοσύνη", ("data", "structures"): "δομές δεδομένων",
              ("open", "source"): "ανοιχτός κώδικας", ("source", "code"): "κώδικας"}

# Pure hesitation sounds (compared without accents, lower case). Real words like "λοιπόν" are handled by the matcher.
FILLERS = {"εε", "εεε", "εεεε", "εμ", "εμμ", "εμμμ", "μμ", "μμμ", "μμμμ", "αα", "ααα", "χμ", "χμμ", "ωω", "um", "uh",
           "uhm", "erm", "hmm", "mm"}
# Repeated on purpose: "πολύ πολύ σημαντικό" is emphasis, not a stutter.
INTENSIFIERS = {"πολυ", "λιγο", "σιγα", "γρηγορα", "ναι", "οχι", "ελα", "παρα", "τοσο", "μαλλον"}


def _norm(w: str) -> str:
    t = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn").replace("ς", "σ")


def tokenize(text: str) -> list[str]:
    """Split text into tokens without silently dropping tech symbols (C++, C#, e-mail, Node.js, 87.5%, 10:30)."""
    return TOKEN_RE.findall(text or "")


def is_latin(word: str) -> bool:
    return bool(LATIN.search(word))


def is_acronym(word: str) -> bool:
    parts = word.split("/")
    if len(parts) > 1:
        return all(1 <= len(p) <= 5 and p.isupper() and p.isalpha() for p in parts)
    return 2 <= len(word) <= 5 and word.isupper() and word.isalpha()


def is_formatted_number(word: str) -> bool:
    """True for decimals, percentages and times (87.5%, 3,14, 10:30, 50%) that cannot be signed as plain integers."""
    return bool(word) and not word.isdigit() and any(c.isdigit() for c in word) and all(c.isdigit() or c in ".,:%" for c in word)


def is_code(word: str) -> bool:
    """True for alphanumeric codes mixing letters and digits (e.g. Α2, Β1) that cannot be fingerspelled cleanly."""
    return any(c.isalpha() for c in word) and any(c.isdigit() for c in word)


def clean(words: list[str]) -> list[str]:
    """Drop hesitation sounds and collapse stutters/recogniser repeats. `words` keep their original spelling."""
    out = []
    for w in words:
        n = _norm(w)
        if n in FILLERS:
            continue
        if out and _norm(out[-1]) == n and n not in INTENSIFIERS and not n.isdigit():
            continue
        out.append(w)
    return out


def english(words: list[str], i: int):
    """English at words[i] -> (greek_text, n_words_used) for a known term, else None."""
    a = words[i].lower()
    if i + 1 < len(words):
        g = EN_PHRASES.get((a, words[i + 1].lower()))
        if g:
            return g, 2
    g = EN_TERMS.get(a)
    if g:
        return g, 1
    if a.endswith("s") and a[:-1] in EN_TERMS:
        return EN_TERMS[a[:-1]], 1
    return None


def caption(word: str, reason: str) -> dict:
    """A token the player shows as text for a moment: the avatar has no honest way to sign it."""
    return {"type": "caption", "word": word, "reason": reason, "letters": []}


def uncertain(word: str, reason: str = "non_word", confidence: float = 0.0) -> dict:
    """A likely misheard non-word (no Greek lemma, not in library, not a name/number):
    shown as a short visible '?' mark, never signed or fingerspelled (R0-1)."""
    return {
        "type": "uncertain",
        "word": word,
        "mark": "?",
        "reason": reason,
        "confidence": round(float(confidence), 3),
        "letters": [],
    }
