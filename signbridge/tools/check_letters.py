"""How telling-apart are the letters, as the camera sees them?

The camera looks straight at the character, so what the eye gets is the hand flattened onto the screen.
This drops the depth and measures how far apart any two letters are in that flat picture. Points hidden
behind the hand still count, so the score is optimistic - which is why the bar is set high.

    python tools/check_letters.py            # worst pairs
    python tools/check_letters.py --all      # every pair under the bar
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_letters as ml  # noqa: E402

BAR = 0.34          # below this, two letters read as the same shape


def flat(ch):
    """The letter as seen on screen: 21 points, depth dropped, wrist at the origin."""
    return ml.hand(ch)[:, :2]


def distance(a, b):
    """How different two letters look, in palm lengths.

    Averaging over all 21 points is the wrong measure: a single finger sticking out of a fist is
    unmistakable to the eye but moves only 4 of the 21 points, so the average stays tiny. What the eye
    catches is the BIGGEST change, so this takes the six points that moved furthest.
    """
    d = np.sort(np.linalg.norm(a - b, axis=1))[::-1]
    return float(d[:6].mean())


def pairs():
    keys = list(ml.L)
    f = {k: flat(k) for k in keys}
    out = [(distance(f[a], f[b]), a, b) for i, a in enumerate(keys) for b in keys[i + 1:]]
    out.sort()
    return out


def main():
    p = pairs()
    bad = [x for x in p if x[0] < BAR]
    show = p if "--all" in sys.argv else p[:12]
    print(f"{len(bad)} of {len(p)} pairs under the bar of {BAR}\n")
    for d, a, b in (bad if "--all" in sys.argv else show):
        print(f"  {a} / {b}   {d:.3f}{'   <-- too alike' if d < BAR else ''}")
    print(f"\nclosest pair: {p[0][1]} / {p[0][2]} at {p[0][0]:.3f}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
