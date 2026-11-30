"""Builds the 24 Greek fingerspelling letters (server/signs/poses/letter-*.json).

Earlier versions described every letter in words - how far each finger bends at each joint, where the
thumb sits - read off a printed alphabet chart, and too many came out wrong: Ι was the index finger
instead of the little one, Π was two fingers side by side instead of the two legs the letter actually
draws, Γ had no thumb bar at all, and four letters were written as one handshape pointed four ways when
they are four different handshapes. The shapes now come from photographs of a signer making each
letter - see tools/letter_poses.json for how they were measured. Nothing in this file is guessed.

Several letters are drawings: the hand and the forearm together trace the letter, so where the arm is
matters as much as the fingers. Γ hangs one finger off the end of a level forearm; Π drops the index
and the little finger as the letter's two legs; Τ drops one finger from the middle of the forearm. That
is why each letter carries its own arm placement and not just a handshape.

Run from the project folder:   python tools/make_letters.py
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "server", "signs", "poses")
DATA = os.path.join(HERE, "letter_poses.json")

# letter -> the name of its file
L = {"Α": "alpha", "Β": "beta", "Γ": "gamma", "Δ": "delta", "Ε": "epsilon", "Ζ": "zeta",
     "Η": "eta", "Θ": "theta", "Ι": "iota", "Κ": "kappa", "Λ": "lambda", "Μ": "mu",
     "Ν": "nu", "Ξ": "xi", "Ο": "omicron", "Π": "pi", "Ρ": "rho", "Σ": "sigma",
     "Τ": "tau", "Υ": "upsilon", "Φ": "phi", "Χ": "chi", "Ψ": "psi", "Ω": "omega"}

CHAIN = {"thumb": [0, 1, 2, 3, 4], "index": [0, 5, 6, 7, 8], "middle": [0, 9, 10, 11, 12],
         "ring": [0, 13, 14, 15, 16], "little": [0, 17, 18, 19, 20]}

MEASURED = json.load(open(DATA, encoding="utf-8"))["letters"]

# Every letter now has a photograph of its own, Ξ included, so nothing is flagged unverified.
DERIVED = {}
UNVERIFIED = {}

def _points(ch):
    return np.asarray(MEASURED[ch]["h"], float).reshape(21, 3)


def _refold(base, finger, like):
    """`base`'s hand with one finger bent the way `like` bends it, keeping base's own bone lengths.

    `like` is another finger of the same hand, so the copied finger joins the ones already hanging
    instead of borrowing a bend from a letter whose hand is turned some other way.
    """
    out = _points(base).copy()
    src, dst = CHAIN[like], CHAIN[finger]
    for a, b, sa, sb in zip(dst[1:], dst[2:], src[1:], src[2:]):
        d = out[sb] - out[sa]
        out[b] = out[a] + d / np.linalg.norm(d) * np.linalg.norm(_points(base)[b] - _points(base)[a])
    return out


def hand(ch):
    """The letter's 21 hand points: relative to the wrist, in palm lengths, the tracker's own format."""
    if ch in DERIVED:
        return _refold(*DERIVED[ch])
    return _points(ch)


def arm(ch):
    """Where the wrist and the elbow sit, relative to the shoulder, in shoulder-widths."""
    src = MEASURED[DERIVED[ch][0]] if ch in DERIVED else MEASURED[ch]
    return src["t"], src["e"]


def frame(ch):
    t, e = arm(ch)
    return {"a": {"Right": {"t": list(t), "e": list(e), "l": 1.3421}},
            "h": {"Right": [round(float(v), 4) for v in hand(ch).reshape(-1)]}}


SOURCE = ("Measured from photographs of a signer making the Greek manual alphabet, one still per "
          "letter (her left hand, mirrored onto the character's right). Hand and body landmarks by "
          "MediaPipe; see tools/letter_poses.json.")


def main():
    n = 0
    for ch, name in L.items():
        clip = {"id": f"letter-{name}", "fps": 25, "frames": [frame(ch)] * 12, "letter": ch,
                "source": SOURCE + (f" UNVERIFIED - {UNVERIFIED[ch]}." if ch in UNVERIFIED else "")}
        if ch in UNVERIFIED:
            clip["verified"] = False
        with open(os.path.join(OUT, f"letter-{name}.json"), "w", encoding="utf-8") as fh:
            json.dump(clip, fh, ensure_ascii=False, separators=(",", ":"))
        n += 1
    print(n, "letters written")


if __name__ == "__main__":
    main()
