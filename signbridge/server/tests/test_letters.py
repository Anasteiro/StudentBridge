"""The Greek fingerspelling alphabet.

The shapes are measured from photographs of a signer, so these tests say what the photographs say:
which finger stands out of each letter, which way the pointing letters point, that the two ring
letters close their ring, and that no two letters collapse into each other on screen. The alphabet
before this one was written by hand from a printed chart and got eight letters wrong - Ι stood its
index finger up instead of its little one, Π put two fingers side by side instead of the two legs the
letter actually draws, Γ had no thumb bar - and several pairs were indistinguishable on the character.
These keep all of that from coming back.
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "server"))

import check_letters as cl  # noqa: E402
import make_letters as ml  # noqa: E402

POSES = os.path.join(ROOT, "server", "signs", "poses")
TIP = {"index": 8, "middle": 12, "ring": 16, "little": 20}
KNUCKLE = {"index": 5, "middle": 9, "ring": 13, "little": 17}


def out(ch, finger):
    """How far that fingertip gets from the wrist, in palm lengths. A finger standing out of a letter
    reaches about 1.6 to 2.1; one shut into the palm or folded at the knuckle stays under 1.1."""
    h = ml.hand(ch)
    return float(np.linalg.norm(h[TIP[finger]] - h[0]))


def direction(ch, finger):
    h = ml.hand(ch)
    d = h[TIP[finger]] - h[KNUCKLE[finger]]
    return d / np.linalg.norm(d)


# letter -> the fingers the photograph stands out of it. Letters whose fingers all do the same thing
# (Α Β Ε Μ Ν Ξ Ο Σ Ω) are not in here; they are checked separately below.
STANDS = {
    "Γ": ("index",), "Δ": ("index",), "Ζ": ("index", "little"), "Η": ("index", "little"),
    "Θ": ("index", "middle"), "Ι": ("little",), "Κ": ("index", "middle"),
    "Λ": ("index", "middle"), "Ν": ("index", "middle"), "Π": ("index", "little"),
    "Ρ": ("index", "middle"),
    "Τ": ("index",), "Υ": ("little",), "Φ": ("middle", "ring", "little"),
    "Χ": ("index", "middle"), "Ψ": ("index", "middle", "ring"),
}


def test_the_right_finger_stands_out_of_every_letter():
    for ch, stands in STANDS.items():
        rest = [f for f in TIP if f not in stands]
        lo = min(out(ch, f) for f in stands)
        hi = max(out(ch, f) for f in rest)
        assert lo > hi + 0.25, (f"{ch} should stand out its {', '.join(stands)}: those reach {lo:.2f} "
                                f"from the wrist and the rest reach {hi:.2f}")


def test_the_open_and_the_closed_hands():
    for ch in ("Β", "Ω"):
        assert min(out(ch, f) for f in TIP) > 1.2, f"{ch} is an open hand"
    for ch in ("Α", "Ε", "Σ"):
        assert max(out(ch, f) for f in TIP) < 1.3, f"{ch} is a closed hand"


def test_the_letters_that_draw_themselves():
    """Several letters are pictures: the hand and the forearm together trace the letter, so which way
    a finger points IS the letter. Γ hangs one finger off a level forearm, Λ opens two downwards, Π
    drops its index and little finger as the letter's two legs, Τ drops one. Δ and Ι each stand one
    finger up - a different finger, which is exactly what used to make them read as each other."""
    for ch, finger in (("Γ", "index"), ("Λ", "index"), ("Λ", "middle"),
                       ("Π", "index"), ("Π", "little"), ("Τ", "index")):
        assert direction(ch, finger)[1] < -0.55, f"{ch}: the {finger} finger must point down"
    for ch, finger in (("Δ", "index"), ("Ι", "little"), ("Η", "index"), ("Η", "little")):
        assert direction(ch, finger)[1] > 0.55, f"{ch}: the {finger} finger must point up"
    for ch, finger in (("Θ", "middle"), ("Ζ", "index")):
        assert direction(ch, finger)[0] > 0.55, f"{ch}: the {finger} finger must point across the body"
    h = ml.hand("Π")
    assert np.linalg.norm(h[8] - h[20]) > 0.7, "Π: its two legs must stand apart"


def test_the_two_ring_letters_close_their_ring():
    for ch in ("Ο", "Φ"):
        d = float(np.linalg.norm(ml.hand(ch)[8] - ml.hand(ch)[4]))
        assert d < 0.32, f"{ch}: the index and the thumb must meet, they are {d:.2f} apart"


def test_the_thumb_is_stretched_out_where_the_letter_needs_it():
    """Γ's thumb is the letter's top bar and Υ is thumb and little finger together: without the thumb
    they are just a pointing finger and a fist."""
    for ch in ("Γ", "Υ", "Κ"):
        d = float(np.linalg.norm(ml.hand(ch)[4] - ml.hand(ch)[0]))
        assert d > 0.85, f"{ch}: the thumb must be stretched out, it only reaches {d:.2f}"


def test_every_pair_of_letters_is_telling_apart():
    """Μ and Ν are the one pair with a lower bar: Μ lays three fingers over the thumb and Ν two, so
    the whole difference is one finger. Every other pair must be clearly different."""
    bad = [(round(d, 3), a, b) for d, a, b in cl.pairs()
           if d < (0.25 if {a, b} == {"Μ", "Ν"} else 0.30)]
    assert not bad, f"these letters look alike: {bad}"


def test_the_pairs_that_were_reported_as_looking_the_same():
    """Α and Σ get a lower bar than the rest: both are a closed fist and the only thing that tells
    them apart is where the thumb sits - standing up beside the hand, or folded across the front - so
    four of the twenty-one points carry the whole difference. The rest are different handshapes and
    have no such excuse."""
    for a, b in (("Ν", "Τ"), ("Α", "Τ"), ("Σ", "Τ"), ("Δ", "Ι"), ("Γ", "Τ"), ("Λ", "Π")):
        d = cl.distance(cl.flat(a), cl.flat(b))
        assert d >= 0.6, f"{a} and {b} look alike ({d:.3f})"
    assert cl.distance(cl.flat("Α"), cl.flat("Σ")) >= 0.5


def test_written_letters_are_complete_and_in_the_tracker_format():
    assert len(ml.L) == 24
    for ch, name in ml.L.items():
        p = os.path.join(POSES, f"letter-{name}.json")
        assert os.path.exists(p), f"{ch} was never written - run python tools/make_letters.py"
        clip = json.load(open(p, encoding="utf-8"))
        f = clip["frames"][0]
        assert clip["letter"] == ch and len(clip["frames"]) >= 6
        assert len(f["h"]["Right"]) == 63 and "t" in f["a"]["Right"] and "e" in f["a"]["Right"]
        assert all(abs(v) < 6 for v in f["h"]["Right"]), "hand points should be a few palm lengths at most"


def test_every_letter_has_a_photograph_and_none_is_flagged_unverified():
    """Ξ used to be the one letter without its own photograph; it now has one."""
    for name in ml.L.values():
        clip = json.load(open(os.path.join(POSES, f"letter-{name}.json"), encoding="utf-8"))
        assert clip.get("verified") is not False and "UNVERIFIED" not in clip["source"], name


def test_a_hand_keeps_its_bones_the_same_length_in_every_letter():
    """One skeleton serves all 24, so a letter can change what the hand DOES, never what it IS."""
    ref = ml.hand("Β")
    bones = [(a, b) for c in ([0, 1, 2, 3, 4], [0, 5, 6, 7, 8], [0, 9, 10, 11, 12],
                              [0, 13, 14, 15, 16], [0, 17, 18, 19, 20]) for a, b in zip(c, c[1:])]
    want = {p: np.linalg.norm(ref[p[1]] - ref[p[0]]) for p in bones}
    for ch in ml.L:
        h = ml.hand(ch)
        for p, L in want.items():
            got = np.linalg.norm(h[p[1]] - h[p[0]])
            assert abs(got - L) < 0.08 * max(L, 0.25), f"{ch}: bone {p} is {got:.2f}, want {L:.2f}"
