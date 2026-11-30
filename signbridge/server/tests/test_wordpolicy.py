"""English terms, acronyms, stutters and hesitations in lecture speech (wordpolicy.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import matcher  # noqa: E402
import wordpolicy  # noqa: E402

LIB = matcher.SignLibrary()


def toks(text):
    return LIB.match(text)


def test_no_token_ever_asks_the_avatar_for_a_letter_it_cannot_make():
    # Before: "Dijkstra" and "AI" were fingerspelled with Latin letters that have no movement, so the avatar froze.
    for text in ["Ο αλγόριθμος του Dijkstra", "Θα μιλήσουμε για AI και CPU", "Το React είναι framework", "C++ και Java"]:
        for t in toks(text):
            for L in t.get("letters", []):
                assert L.get("pose") or L.get("img") or not L["ch"].isascii(), (text, t["word"], L)


def test_unknown_english_and_acronyms_become_short_captions():
    t = {x["word"]: x for x in toks("Ο αλγόριθμος του Dijkstra στο AI")}
    assert t["Dijkstra"]["type"] == "caption" and t["Dijkstra"]["reason"] == "english"
    assert t["AI"]["type"] == "caption" and t["AI"]["reason"] == "acronym"


def test_known_english_terms_are_signed_as_their_greek_word():
    out = toks("Παραδίδουμε το project και ελέγχουμε τα data")
    heard = {t.get("heard"): t for t in out if t.get("via") == "english"}
    assert heard["project"]["word"] == "εργασία"
    assert heard["data"]["word"] == "δεδομένα"
    assert all(t["type"] != "caption" for t in heard.values())


def test_two_word_english_terms():
    out = [t for t in toks("Κάνουμε machine learning") if t.get("via") == "english"]
    assert [t["word"] for t in out] == ["μηχανική", "μάθηση"]
    assert all(t["heard"] == "machine learning" for t in out)


def test_stutters_and_recogniser_repeats_are_signed_once():
    words = [t["word"] for t in toks("το μάθημα μάθημα μάθημα ξεκινάει")]
    assert words.count("μάθημα") == 1


def test_emphasis_repeats_are_kept():
    assert [t["word"] for t in toks("πολύ πολύ σημαντικό")].count("πολύ") == 2


def test_hesitation_sounds_are_dropped():
    words = [t["word"].lower() for t in toks("Εεε, το μάθημα, εμμ, ξεκινάει, μμμ")]
    assert not {"εεε", "εμμ", "μμμ"} & set(words)


def test_clean_keeps_numbers_and_spelling():
    assert wordpolicy.clean(["5", "5", "Το", "το", "AI"]) == ["5", "5", "Το", "AI"]


def test_planner_keeps_captions_where_they_were_said():
    plan, tokens = LIB.plan("Ποιος έγραψε το Dijkstra;")
    assert any(t["type"] == "caption" for t in tokens)
    item = next(i for c in plan["clauses"] for i in c["items"] if i["words"] == "Dijkstra")
    assert item["status"] == "captioned" and item["role"] == "name" and item["conf"] < 0.5


def test_tech_symbols_are_never_silently_dropped():
    words = [t["word"] for t in toks("Κώδικας σε C++, C# και Node.js μέσω TCP/IP")]
    assert "C++" in words and "C#" in words and "Node.js" in words and "TCP/IP" in words
    by_word = {t["word"]: t for t in toks("Κώδικας σε C++, C# και Node.js μέσω TCP/IP")}
    assert by_word["C++"]["type"] == "caption"
    assert by_word["C#"]["type"] == "caption"
    assert by_word["Node.js"]["type"] == "caption"
    assert by_word["TCP/IP"]["type"] == "caption" and by_word["TCP/IP"]["reason"] == "acronym"


def test_hyphenated_email_maps_without_stray_e_caption():
    out = toks("Στείλτε το e-mail σήμερα")
    assert not any(t["word"].lower() == "e" for t in out)
    hit = next(t for t in out if t.get("heard") == "e-mail")
    assert hit["word"] == "μέιλ" and hit["via"] == "english"


def test_decimals_percentages_times_and_room_codes_stay_intact():
    out = toks("Η αίθουσα Α2 στις 10:30 έχει 87.5% ή 3,14 επιτυχία")
    by_word = {t["word"]: t for t in out}
    assert by_word["Α2"]["type"] == "caption" and by_word["Α2"]["reason"] == "code"
    assert by_word["10:30"]["type"] == "caption" and by_word["10:30"]["reason"] == "number"
    assert by_word["87.5%"]["type"] == "caption" and by_word["87.5%"]["reason"] == "number"
    assert by_word["3,14"]["type"] == "caption" and by_word["3,14"]["reason"] == "number"
    # Plain integers still use number signs
    # Plain integers are SIGNED: as one sign when the installed library has it ("16"), else composed in order
    # ("10", "6"). Never a caption, spelling or drop. Holds with and without the private sign data.
    out = toks("Η RAM είναι 16 GB και έχει 8 πυρήνες")
    signed = [t["word"] for t in out if t["type"] == "sign" and t["word"].isdigit()]
    assert signed in (["16", "8"], ["10", "6", "8"]), signed
    assert not any(t["word"] in ("16", "10", "6", "8") and t["type"] != "sign" for t in out)
