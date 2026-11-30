"""A local language model (Krikri, through Ollama) that finds a sign for words the matcher cannot place.

The matcher is exact: a word reaches a sign through its own form, its dictionary form or a
listed phrase. Everything else is fingerspelled - in real lectures that is most of the signing
time. This module asks the model one narrow question per sentence:

    for each word the matcher would fingerspell: which of OUR signs means the same thing,
    or should it be left out, or should it stay spelled?

and then distrusts the answer. The rules that make it safe:

  * The model only CHOOSES. Its reply is constrained by a JSON schema whose only allowed values
    are our glosses plus two keywords, so it cannot invent a sign.
  * It only acts on words the matcher would SPELL. A word the matcher already signs keeps its
    sign: an exact or dictionary-form match beats a model's opinion.
  * Protected words are never touched: numbers, names (capitalised inside a sentence),
    negation and question words. Losing "not" or "where" turns a sentence into its opposite.
  * Leaving a word out is allowed only for discourse fillers on a fixed list (SKIPPABLE);
    a model that wants to drop a content word is ignored and the word stays spelled.
  * A sign is used only when the model says it is sure the meaning is the SAME, not similar.
  * If the model is off, slow (LLM_TIMEOUT), down or answers nonsense, the matcher's result
    is used unchanged. The model can only ever turn a spelled word into a sign or a silence.

Settings (server/settings.txt):
    LLM=off | auto           auto = use Ollama if it answers on LLM_URL
    LLM_URL=http://127.0.0.1:11434
    LLM_MODEL=hf.co/ilsp/Llama-Krikri-8B-Instruct-GGUF
    LLM_TIMEOUT=2.5          seconds; past this the sentence is signed without the model
"""
import collections
import json
import os
import shutil
import re
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from matcher import normalize
import lemma


def _load_settings():
    """settings.txt -> environment, the same way speech.py does (real environment variables win)."""
    f = Path(__file__).resolve().parent / "settings.txt"
    if not f.exists():
        try:                                   # first run: the user's copy is made from the shipped example
            shutil.copyfile(f.with_name("settings.example.txt"), f)
        except OSError:
            return
    for line in f.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            if v.strip():
                os.environ.setdefault(k.strip(), v.strip())


_load_settings()

SKIP, SPELL = "_ΠΑΡΑΛΕΙΨΗ", "_ΣΥΛΛΑΒΙΣΜΟΣ"
PAIRS_FILE = Path(__file__).resolve().parent / "data" / "gsl_pairs.json"

# Words that carry no content a Deaf reader would miss: lecture fillers and discourse markers.
# The ONLY words the model may drop. Accent-free, final sigma folded (see normalize).
SKIPPABLE = {normalize(w) for w in """
λοιπόν δηλαδή βασικά ουσιαστικά απλά απλώς κάπως ακριβώς εντάξει ε εε εεε εμ μμ αα ωπ
ας πούμε κιόλας βέβαια φυσικά τέλος πάντων γενικά πραγματικά
όμως ωστόσο επίσης ακόμη ακόμα πια δα
""".split()}
# Never changed by the model, whatever it says.
PROTECTED = {normalize(w) for w in """
δεν δε μη μην όχι ούτε καθόλου ποτέ τίποτα κανένας κανείς καμία κανένα
τι ποιος ποια ποιο ποιοι ποιες ποιον πόσο πόσα πόσοι πόσες πότε πού πώς γιατί
""".split()}

SETTINGS = {
    "mode": os.environ.get("LLM", "off").strip().lower(),
    "url": os.environ.get("LLM_URL", "http://127.0.0.1:11434").rstrip("/"),
    "model": os.environ.get("LLM_MODEL", "hf.co/ilsp/Llama-Krikri-8B-Instruct-GGUF"),
    "timeout": float(os.environ.get("LLM_TIMEOUT", "2.5") or 2.5),
    "verify": os.environ.get("LLM_VERIFY", "on").strip().lower(),
}
STATE = {"errors": {}, "ok": None, "down_until": 0.0, "last_error": None, "calls": 0, "hits": 0, "fallbacks": 0, "ms": 0.0}
_cache = collections.OrderedDict()
_lock = threading.Lock()
CACHE_SIZE = 2000


def enabled():
    return SETTINGS["mode"] not in ("", "off", "0", "no", "false")


# ---------------------------------------------------------------- talking to Ollama

def ollama_chat(messages, schema, timeout):
    """One non-streaming chat call with a JSON-schema constrained reply. Raises on any failure."""
    body = {
        "model": SETTINGS["model"], "messages": messages, "stream": False, "format": schema,
        "keep_alive": "30m", "options": {"temperature": 0, "num_ctx": 8192},
    }
    req = urllib.request.Request(SETTINGS["url"] + "/api/chat", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        reply = json.loads(r.read().decode("utf-8"))
    return json.loads(reply["message"]["content"])


# ---------------------------------------------------------------- the prompt

def vocabulary(library):
    """Every gloss we can perform, with a few Greek words that trigger it - sorted for a stable prompt."""
    seen = {}
    for e in library.entries.values():
        if e.get("blocked"):        # pending / rejected / needs correction: may not play, so never offered
            continue
        g = e["gloss"]
        if g not in seen:
            seen[g] = [w.replace("_", " ") for w in e.get("words", [])[:3]]
    return dict(sorted(seen.items()))


# One prompt cannot carry thousands of glosses (and a JSON schema with thousands of allowed values makes
# the model crawl), so past this many signs only a shortlist is offered: everything that looks related to
# the words being asked about, plus the signs a real signer uses most (from the GSL pairs).
VOCAB_LIMIT = 350
_core = None


def core_glosses():
    """Glosses ordered by how often Deaf signers actually used them in the GSL pairs (most used first)."""
    global _core
    if _core is None:
        counts = collections.Counter()
        try:
            for p in json.loads(PAIRS_FILE.read_text(encoding="utf-8"))["pairs"]:
                counts.update(x for g in p["gloss"].split()
                              if (x := re.sub(r"\(.*?\)|\d+$", "", g).strip("_")))
        except (OSError, ValueError, KeyError):
            pass
        _core = [g for g, _ in counts.most_common()]
    return _core


def _related(key, names):
    """Same word family, cheaply: a shared four-letter start, or one name inside the other."""
    return any(len(n) >= 4 and (key[:4] == n[:4] or key in n or n in key) for n in names)


def shortlist(library, words, limit=VOCAB_LIMIT):
    """The glosses to offer for THIS sentence. Small library: all of them, exactly as before."""
    v = vocabulary(library)
    if len(v) <= limit:
        return v
    keys = {k for w in words for k in [normalize(w)] + [normalize(x) for x in lemma.lemmas(w)] if len(k) >= 4}
    names = {g: [normalize(g.replace("_", " "))] + [normalize(x) for x in ws] for g, ws in v.items()}
    picked = {g: v[g] for g in sorted(v) if any(_related(k, names[g]) for k in keys)}
    for g in list(picked)[limit:]:
        picked.pop(g)
    for g in core_glosses() + sorted(v):
        if len(picked) >= limit:
            break
        if g in v:
            picked.setdefault(g, v[g])
    return dict(sorted(picked.items()))


_pairs = None


def train_pairs():
    global _pairs
    if _pairs is None:
        try:
            data = json.loads(PAIRS_FILE.read_text(encoding="utf-8"))
            _pairs = [p for p in data["pairs"] if p["split"] == "train"]
        except (OSError, ValueError, KeyError):
            _pairs = []
    return _pairs


def examples(words, k=5):
    """The k training sentences sharing most words with this one: they show how GSL drops and condenses."""
    have = {normalize(w)[:5] for w in words}
    scored = []
    for p in train_pairs():
        o = len(have & {normalize(w)[:5] for w in re.findall(r"\w+", p["text"])})
        if o:
            scored.append((-o, p["text"], p["gloss"]))
    return [(t, g) for _, t, g in sorted(scored)[:k]]


SYSTEM = """Είσαι βοηθός μετάφρασης από τα ελληνικά στην Ελληνική Νοηματική Γλώσσα (ΕΝΓ).
Ένας χαρακτήρας ξέρει να κάνει ΜΟΝΟ τα νοήματα της λίστας. Για όσες λέξεις δεν έχει νόημα, συλλαβίζει γράμμα-γράμμα, που είναι αργό.
Για κάθε λέξη που σου δίνεται, απάντησε:
- ένα νόημα από τη λίστα, ΜΟΝΟ αν ένας σημαίνων θα το χρησιμοποιούσε για αυτή τη λέξη σε αυτή την πρόταση, με την ίδια σημασία (άλλος τύπος της λέξης, συνώνυμο, ή όπως δείχνουν τα παραδείγματα). Όχι κάτι απλώς συγγενικό ή γενικότερο.
- "{skip}" αν η λέξη δεν προσθέτει νόημα (γέμισμα, π.χ. «λοιπόν», «βασικά»).
- "{spell}" σε κάθε άλλη περίπτωση. Όταν έχεις αμφιβολία, "{spell}".
Πρώτα γράψε στο "meaning" τι σημαίνει η λέξη σε αυτή την πρόταση, με δικά σου λόγια (π.χ. «ιατρικές» → «του γιατρού»).
Μετά διάλεξε νόημα με βάση αυτή τη σημασία, ΟΧΙ επειδή μοιάζει στα γράμματα (το «ιατρικές» ΔΕΝ είναι ΙΑΝΟΥΑΡΙΟΣ).
Το "sure" είναι true μόνο όταν είσαι βέβαιος ότι το νόημα είναι το ίδιο.

Νοήματα (νόημα: λέξεις που το ενεργοποιούν):
{vocab}"""


def build_messages(library, sentence, words, offered=None):
    vocab = "\n".join(f"{g}: {', '.join(ws)}" for g, ws in (offered or vocabulary(library)).items())
    sys_msg = SYSTEM.format(skip=SKIP, spell=SPELL, vocab=vocab)
    ex = examples(re.findall(r"\w+", sentence))
    shots = "".join(f"- «{t}» → {g}\n" for t, g in ex)
    user = (
        (f"Παραδείγματα από σημαίνοντες (πώς η ΕΝΓ συμπυκνώνει τις προτάσεις):\n{shots}\n" if shots else "")
        + f"Πρόταση: «{sentence}»\nΛέξεις: " + ", ".join(f"«{w}»" for w in words)
    )
    return [{"role": "system", "content": sys_msg}, {"role": "user", "content": user}]


def schema(library, n, offered=None):
    allowed = sorted(offered or vocabulary(library)) + [SKIP, SPELL]
    return {
        "type": "object",
        "properties": {"words": {
            "type": "array", "minItems": n, "maxItems": n,
            "items": {"type": "object", "properties": {
                "word": {"type": "string"},
                "meaning": {"type": "string"},
                "sign": {"type": "string", "enum": allowed},
                "sure": {"type": "boolean"},
            }, "required": ["word", "meaning", "sign", "sure"]},
        }},
        "required": ["words"],
    }


# ---------------------------------------------------------------- deciding, and distrusting

def candidates(text, tokens):
    """Indices of the tokens the model may change: spelled, single, not protected, not a number or a name."""
    names = {w.lower() for i, w in enumerate(re.findall(r"\w+", text)) if i and w[:1].isupper()}
    out = []
    for i, t in enumerate(tokens):
        w = t.get("word", "")
        if t["type"] != "spell" or " " in w or not w:
            continue
        n = normalize(w)
        if n in PROTECTED or any(c.isdigit() for c in w) or w.lower() in names:
            continue
        out.append(i)
    return out


# Glosses the model may never introduce: a number, a person or a question/negation are facts of the
# sentence, not translations of a word - the matcher already signs them when they are really there.
NOT_FROM_MODEL = {normalize(g) for g in """
ΕΓΩ ΕΣΥ ΑΥΤΟΣ ΑΥΤΗ ΑΥΤΟ ΕΜΕΙΣ ΕΣΕΙΣ ΑΥΤΟΙ ΕΜΕΝΑ ΕΣΕΝΑ
ΤΙ ΠΟΙΟΣ ΠΟΙΑ ΠΟΣΟ ΠΟΣΑ ΠΟΤΕ ΠΟΥ ΠΩΣ ΓΙΑΤΙ ΟΧΙ ΔΕΝ ΜΗ ΝΑΙ ΤΙΠΟΤΑ ΚΑΝΕΝΑΣ
""".split()}


def allowed_from_model(gloss):
    g = normalize(gloss.split("(")[0])
    return g not in NOT_FROM_MODEL and not any(c.isdigit() for c in gloss)


def _prefix(a, b):
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n


def looks_alike_only(library, word, gloss):
    """True for the classic small-model mistake: a sign chosen because it STARTS like the word
    (προχωρήσουμε -> ΠΡΟΣΕΧΩ, ιατρικές -> ΙΑΝΟΥΑΡΙΟΣ) while the word's dictionary form is another word.
    A real match shares (almost) the whole dictionary form: φέρω -> ΦΕΡΝΩ, αρρώστησα -> ΑΡΡΩΣΤΟΣ."""
    w = normalize(word)
    forms = [normalize(gloss.replace("_", " ").split()[0])] + [normalize(x) for x in vocabulary(library).get(gloss, [])]
    if max(_prefix(w, f) for f in forms) < 2:
        return False                                  # nothing in common: not this kind of mistake
    known = [normalize(x) for x in lemma.lemmas(word)]
    if not known:
        return False                                  # cannot tell; the second check decides
    return not any(_prefix(L, f) >= max(3, len(L) - 2) for L in known for f in forms)


def _same_word(a, b):
    a, b = normalize(a), normalize(b)
    return a[:3] == b[:3] or a in b or b in a


def note(reason):
    STATE["errors"][reason] = STATE["errors"].get(reason, 0) + 1


def check(library, words, reply):
    """The model's reply -> {word index: gloss | SKIP}, keeping only what passes every rule."""
    items = reply.get("words") if isinstance(reply, dict) else None
    if not isinstance(items, list) or len(items) != len(words):
        raise ValueError("reply does not have one answer per word")
    known = vocabulary(library)
    out = {}
    for k, (w, it) in enumerate(zip(words, items)):
        if not isinstance(it, dict):
            continue
        if not _same_word(str(it.get("word", "")), w):
            note("answer about another word")       # misaligned: drop this answer only
            continue
        sign = it.get("sign")
        if sign == SKIP:
            if normalize(w) in SKIPPABLE:
                out[k] = SKIP
        elif sign in known and it.get("sure") is True:
            if not allowed_from_model(sign):
                note("number/person/question sign refused")
            elif looks_alike_only(library, w, sign):
                note("only looks alike")
            else:
                out[k] = sign
    return out


VERIFY = """Ελέγχεις μια μετάφραση στην Ελληνική Νοηματική Γλώσσα. Για κάθε ζεύγος, απάντησε true ΜΟΝΟ αν
το νόημα (που δίνεται με λέξεις που το ενεργοποιούν) σημαίνει ΤΟ ΙΔΙΟ με τη λέξη μέσα στην πρόταση,
ώστε ένας κωφός θεατής να καταλάβει σωστά. Λέξεις που απλώς μοιάζουν στα γράμματα: false. Αμφιβολία: false."""


def verify(library, sentence, words, got):
    """A second, independent yes/no question for every sign the model proposed. Unconfirmed -> spelled."""
    ks = [k for k, v in got.items() if v != SKIP]
    if not ks or SETTINGS["verify"] in ("0", "off", "no", "false"):
        return got
    vocab = vocabulary(library)
    lines = "\n".join(f"{n + 1}. λέξη «{words[k]}» → νόημα {got[k]} ({', '.join(vocab.get(got[k], [])) or got[k].lower()})"
                      for n, k in enumerate(ks))
    sch = {"type": "object", "properties": {"checks": {"type": "array", "minItems": len(ks), "maxItems": len(ks),
           "items": {"type": "object", "properties": {"same": {"type": "boolean"}}, "required": ["same"]}}},
           "required": ["checks"]}
    reply = ollama_chat([{"role": "system", "content": VERIFY},
                         {"role": "user", "content": f"Πρόταση: «{sentence}»\n{lines}"}], sch, SETTINGS["timeout"])
    checks = reply.get("checks") if isinstance(reply, dict) else None
    if not isinstance(checks, list) or len(checks) != len(ks):
        raise ValueError("verification reply has the wrong length")
    out = dict(got)
    for k, c in zip(ks, checks):
        if not (isinstance(c, dict) and c.get("same") is True):
            out.pop(k)
            note("refused by the second check")
    return out


def ask(library, sentence, words):
    """Decisions for these words, from the cache or the model. None = no usable answer."""
    key = (sentence, tuple(words), len(library.entries))
    with _lock:
        if key in _cache:
            _cache.move_to_end(key)
            STATE["hits"] += 1
            return _cache[key]
    if time.monotonic() < STATE["down_until"]:
        return None
    t0 = time.monotonic()
    try:
        offered = shortlist(library, words)
        reply = ollama_chat(build_messages(library, sentence, words, offered),
                            schema(library, len(words), offered), SETTINGS["timeout"])
        got = verify(library, sentence, words, check(library, words, reply))
        STATE.update(ok=True, last_error=None)
    except (OSError, urllib.error.URLError, ValueError, KeyError, TypeError) as e:
        STATE.update(ok=False, last_error=f"{type(e).__name__}: {e}")
        note(type(e).__name__ + ": " + str(e)[:60])
        STATE["fallbacks"] += 1
        # A model that is not running costs nothing for the next half minute; a slow answer is retried next time.
        if not isinstance(e, (ValueError, KeyError, TypeError)) and "timed out" not in str(e):
            STATE["down_until"] = time.monotonic() + 30
        return None
    STATE["calls"] += 1
    STATE["ms"] = round((time.monotonic() - t0) * 1000)
    with _lock:
        _cache[key] = got
        while len(_cache) > CACHE_SIZE:
            _cache.popitem(last=False)
    return got


def by_gloss(library):
    out = {}
    for e in library.entries.values():
        if not e.get("blocked"):
            out.setdefault(e["gloss"], e)
    return out


def improve(library, text, tokens):
    """One phrase's matcher tokens -> the same tokens with model-found signs. Never worse than the input."""
    idx = candidates(text, tokens)
    if not idx or not enabled():
        return tokens
    words = [tokens[i]["word"] for i in idx]
    got = ask(library, text, words)
    if not got:
        return tokens
    entries = by_gloss(library)
    change = {idx[k]: v for k, v in got.items()}
    out = []
    for i, t in enumerate(tokens):
        v = change.get(i)
        if v is None:
            out.append(t)
        elif v == SKIP:
            continue
        else:
            prev = out[-1] if out else None
            if prev is not None and prev.get("via") == "llm" and prev["gloss"] == v and change.get(i - 1) == v:
                prev["word"] += " " + t["word"]          # two words, one sign ("έχει κλείσει" -> ΚΛΕΙΣΤΟ)
                continue
            nxt = tokens[i + 1] if i + 1 < len(tokens) else None
            if (prev is not None and prev.get("gloss") == v) or (nxt is not None and nxt.get("gloss") == v
                                                                and change.get(i + 1) is None):
                continue                                  # the same sign twice in a row says nothing more
            s = library._sign(entries[v], t["word"])
            s["via"] = "llm"
            out.append(s)
    return out or tokens


def warm_up(library):
    """Load the model in the background at start-up, so the first sentence of the demo is not the slow one."""
    if not enabled():
        return

    def run():
        old = SETTINGS["timeout"]
        try:
            SETTINGS["timeout"] = 120                     # the first load from disk can take a minute
            improve(library, "λοιπόν ξεκινάμε το μάθημα", library.match_words("λοιπόν ξεκινάμε το μάθημα"))
        finally:
            SETTINGS["timeout"] = old
            STATE["down_until"] = 0.0
    threading.Thread(target=run, daemon=True).start()


def status():
    return {"enabled": enabled(), "model": SETTINGS["model"], **STATE}
