"""Turn photographs of the Greek manual alphabet into the project's hand frames.

MediaPipe reads a hand two ways and neither works on its own. Its 3D hand is always a hand that could
exist, but it invents fingers it cannot see: in the photograph of Γ the middle, ring and little fingers
are shut into the palm, and the 3D reading has them half open. Its image landmarks sit exactly on the
photograph, but they are flat, so a finger shut into the palm and a finger pointing straight at the
lens look identical - which is how letters ended up with fingers sticking out of the screen.

So the photograph is followed wherever it is sure, and only the one thing it cannot see is reasoned
about. Every bone keeps its true length and takes x and y straight from the photograph; the depth left
over, z = sqrt(L^2 - x^2 - y^2), is signed by the 3D reading. That is exact for the palm and for any
finger the camera can see, which is most of them. A finger that has collapsed in the photograph is the
ambiguous case, and it is not left to the 3D reading: it is rebuilt as a finger shut into the palm -
bending at its three joints towards the palm, by exactly as much as the photograph says it reaches,
and in the direction the photograph shows it leaving the knuckle. Fingers only bend one way, so this
is the only reading that is a hand.

One skeleton serves every letter and is calibrated from the photographs themselves: a bone can never
look longer than it is, only shorter, so the longest each bone ever looks across the 23 photographs is
its true length, and each photograph's scale is whatever stops its own bones overrunning.

Writes the project's frame format: chest frame, +X to the character's left, +Y up, +Z out of the chest
towards the viewer; t and e place the wrist and the elbow relative to the shoulder in shoulder-widths;
h is the 21 hand points relative to the wrist, in palm lengths.
"""
import sys, json
import numpy as np
from scipy.optimize import least_squares

src, out = sys.argv[1], sys.argv[2]
D = json.load(open(src))
L_SH, R_SH, L_EL, L_WR, L_HIP, R_HIP = 11, 12, 13, 15, 23, 24
FINGERS = {"index": [5, 6, 7, 8], "middle": [9, 10, 11, 12],
           "ring": [13, 14, 15, 16], "little": [17, 18, 19, 20]}
CHAIN = [[0, 1, 2, 3, 4]] + [[0] + v for v in FINGERS.values()]
PARENT = {b: a for c in CHAIN for a, b in zip(c, c[1:])}
BONES = [b for c in CHAIN for b in c[1:]]
SHUT = 0.45          # a finger reaching less than this out of its knuckle is shut, not pointing at us
BEND = (1.0, 1.15, 0.62)      # how a finger shares a curl between its three joints
# The tightest curl a hand actually has. Past this the knuckle, middle and end joints are being asked
# for more than they bend, so the character clamps them and the finger comes out STRAIGHT - which is
# how Σ ended up an open hand instead of a fist. 1.45 keeps all three inside their range.
MAX_BEND = 1.45

def cam(v):
    v = np.asarray(v, float)
    return np.stack([v[..., 0], -v[..., 1], -v[..., 2]], -1)

def rot(axis, a):
    axis = np.asarray(axis, float); axis = axis / np.linalg.norm(axis)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)

keys = sorted(D)
IMG, WORLD = {}, {}
for ch in keys:
    px, py = D[ch].get("size", (1280, 720))
    a = np.asarray(D[ch]["hand_img"], float)
    IMG[ch] = np.stack([a[:, 0] * px, -a[:, 1] * py], 1)
    w = cam(D[ch]["hand_world"]); WORLD[ch] = (w - w[0]) / np.linalg.norm(w[9] - w[0])

seg = {ch: np.array([np.linalg.norm(IMG[ch][b] - IMG[ch][PARENT[b]]) for b in BONES]) for ch in keys}
scale = {ch: float(np.linalg.norm(IMG[ch][9] - IMG[ch][0])) for ch in keys}
for _ in range(8):
    bone = np.percentile(np.stack([seg[ch] / scale[ch] for ch in keys]), 92, axis=0)
    for ch in keys:
        scale[ch] = float(np.percentile(seg[ch] / bone, 92))
BONE = dict(zip(BONES, bone))
A = {ch: (IMG[ch] - IMG[ch][0]) / scale[ch] for ch in keys}

def lift(a_from, a_to, L, zsign):
    """One bone: x and y from the photograph, the depth that is left over."""
    d = np.asarray(a_to - a_from, float); n = float(np.linalg.norm(d))
    if n > L:
        d, n = d / n * L, L
    z = float(np.sqrt(max(L * L - n * n, 0.0)))
    return np.array([d[0], d[1], z if zsign >= 0 else -z])



def is_fist(pts):
    """All four fingers shut into the palm. Then the thumb is lying ON them, already touching, and
    must not be reached for: pulling a finger out to meet it only opens the fist."""
    out = 0
    for js in FINGERS.values():
        full = sum(float(np.linalg.norm(pts[b] - pts[a])) for a, b in zip(js, js[1:]))
        if float(np.linalg.norm(pts[js[3]] - pts[js[0]])) > 0.5 * full:
            out += 1
    return out == 0


def bend(base, yh, zh, lengths, p):
    """One finger: how far it fans at the knuckle, how far the knuckle folds, how far the rest curls.

    Three numbers, because that is what a finger has. The knuckle fold and the curl are kept apart on
    purpose: Μ, Ν and Ξ hang straight fingers off folded knuckles, while Σ and Ε fold the knuckle AND
    curl everything after it, and a model with one bend cannot be both. Nothing here can bend a finger
    backwards or sideways out of its joint, so whatever it fits is a shape a hand can make.
    """
    spread, mcp, curl = p
    S = rot(zh, spread)
    d = S @ yh
    axis = np.cross(zh, d); axis /= max(np.linalg.norm(axis), 1e-9)
    pts, cur, acc = [base], base, np.eye(3)
    for L, ang in zip(lengths, (mcp, curl, curl * 0.6)):
        acc = rot(axis, ang) @ acc
        cur = cur + (acc @ d) * L
        pts.append(cur)
    return np.array(pts)


FLO = np.array([-0.45, -0.20, -0.10])
FHI = np.array([0.45, 1.60, 1.75])


def bend_thumb(base, d0, zh, lengths, p):
    """The thumb. It leaves the hand sideways and folds ACROSS the palm rather than into it, so its
    joints turn about the palm's own normal; one number lifts it out of the palm, two bend it."""
    lift, m, c = p
    ax = np.cross(zh, d0); ax /= max(np.linalg.norm(ax), 1e-9)
    d = rot(ax, lift) @ d0
    pts, cur, acc = [base], base, np.eye(3)
    for L, ang in zip(lengths, (m, c, c * 0.7)):
        acc = rot(zh, ang) @ acc
        cur = cur + (acc @ d) * L
        pts.append(cur)
    return np.array(pts)


TLO = np.array([-1.1, -1.3, -0.4])
THI = np.array([1.1, 1.3, 1.3])


def fit_thumb(base, d0, zh, lengths, target):
    best, bp = None, None
    for l0 in (-0.5, 0.0, 0.5):
        for m0 in (-0.8, 0.0, 0.8):
            for c0 in (0.0, 0.6, 1.1):
                r = least_squares(
                    lambda p: (bend_thumb(base, d0, zh, lengths, p)[1:, :2] - target).reshape(-1),
                    np.clip([l0, m0, c0], TLO, THI), bounds=(TLO, THI), max_nfev=400)
                if best is None or r.cost < best:
                    best, bp = r.cost, r.x
    return bend_thumb(base, d0, zh, lengths, bp)


def fit_finger(base, yh, zh, lengths, target, reach):
    """Bend one finger onto the photograph.

    Where the camera can see the finger, its joints are followed one by one. Where it cannot - a
    finger shut into the palm, hidden behind the hand - the tracker is guessing, and following its
    guess is how Η ended up with its middle and ring fingers standing out of a letter that folds them
    away. For those, only the one thing the photograph really knows is used: how far the fingertip
    still reaches out of the knuckle. The shape that reaches that far and bends no joint the wrong way
    is a shut finger, because that is the only shape left.
    """
    full = float(sum(lengths))
    hidden = reach < SHUT
    want = reach * full

    def resid(p):
        q = bend(base, yh, zh, lengths, p)
        if hidden:
            # the knuckle is the one joint still in plain view on a shut finger, so its fold is kept
            # from the photograph; only what happens past it is solved from how far the tip reaches
            return np.array([(float(np.linalg.norm(q[-1] - base)) - want) * 3.0,
                             float(np.linalg.norm(q[1, :2] - target[0])) * 0.9,
                             (p[2] - 1.25) * 0.2])
        return (q[1:, :2] - target).reshape(-1)

    best, bp = None, None
    for s0 in (-0.3, 0.0, 0.3):
        for m0 in (0.1, 0.8, 1.4):
            for c0 in (0.1, 0.9, 1.6):
                r = least_squares(resid, np.clip([s0, m0, c0], FLO, FHI),
                                  bounds=(FLO, FHI), max_nfev=400)
                if best is None or r.cost < best:
                    best, bp = r.cost, r.x
    return bend(base, yh, zh, lengths, bp), hidden


res, fits, shut_log, ring_log, hold_log, cams = {}, [], [], [], [], {}
for ch in keys:
    a, W = A[ch], WORLD[ch]
    pts = np.zeros((21, 3))
    for c in CHAIN:                                   # straight off the photograph
        for b in c[1:]:
            p = PARENT[b]
            pts[b] = pts[p] + lift(a[p], a[b], BONE[b], W[b, 2] - W[p, 2])
    xh = pts[5] - pts[17]; xh /= np.linalg.norm(xh)
    yh = pts[9] - pts[0]; yh -= xh * (yh @ xh); yh /= np.linalg.norm(yh)
    zh = np.cross(xh, yh)
    nw = np.cross(W[5] - W[0], W[17] - W[0])
    if zh @ nw < 0:                                   # make it come out of the BACK of the hand
        zh = -zh
    shut_now = {}
    for name, js in FINGERS.items():
        base = pts[js[0]]
        d0 = base - pts[0]; d0 -= zh * (d0 @ zh)
        n = np.linalg.norm(d0)
        rest = d0 / n if n > 1e-6 else yh
        full = sum(BONE[b] for b in js[1:])
        reach = float(np.linalg.norm(a[js[3]] - a[js[0]])) / full
        pts[js], hid = fit_finger(base, rest, zh, [BONE[b] for b in js[1:]], a[js[1:]], reach)
        shut_now[name] = hid
        if hid:
            shut_log.append(f"{ch}:{name}={reach:.2f}")

    tb = pts[1]
    td = tb - pts[0]; td -= zh * (td @ zh)
    if np.linalg.norm(td) > 1e-6:
        pts[[1, 2, 3, 4]] = fit_thumb(tb, td / np.linalg.norm(td), zh,
                                      [BONE[b] for b in (2, 3, 4)], a[[2, 3, 4]])

    # A ring that does not close is the one thing the eye catches, and the photograph cannot say how
    # deep the gap is - only that there is none. So where the photograph shows the index tip on the
    # thumb tip, the index is bent until they actually meet. Not on a fist, though: there the thumb is
    # lying ON the shut fingers, so they are already touching and reaching for it only opens the fist.
    tb = pts[1]
    td = tb - pts[0]; td -= zh * (td @ zh)
    if np.linalg.norm(td) > 1e-6:
        pts[[1, 2, 3, 4]] = fit_thumb(tb, td / np.linalg.norm(td), zh,
                                      [BONE[b] for b in (2, 3, 4)], a[[2, 3, 4]])

    # A ring that does not close is the one thing the eye catches. The photograph cannot say how deep
    # the gap between the two tips is, only that on screen there is none - so the index is bent until
    # it meets the thumb WHERE THE CAMERA SEES IT, and the depth is left to the finger. Not on a fist:
    # there the thumb lies on the shut fingers already, and reaching for it would only open the hand.
    if float(np.linalg.norm(a[8] - a[4])) < 0.35 and not is_fist(pts):
        js = FINGERS["index"]
        base = pts[js[0]]
        d0 = base - pts[0]; d0 -= zh * (d0 @ zh); d0 /= np.linalg.norm(d0)
        want = pts[4]
        best, bp = None, None
        for s0 in (-0.3, 0.0, 0.3):
            for m0 in (0.3, 0.9, 1.4):
                for c0 in (0.3, 0.9, 1.5):
                    r = least_squares(
                        lambda p: np.concatenate([
                            (bend(base, d0, zh, [BONE[b] for b in js[1:]], p)[1:, :2] - a[js[1:]]).reshape(-1) * 0.4,
                            (bend(base, d0, zh, [BONE[b] for b in js[1:]], p)[-1] - want) * 3.0]),
                        np.clip([s0, m0, c0], FLO, FHI), bounds=(FLO, FHI), max_nfev=400)
                    if best is None or r.cost < best:
                        best, bp = r.cost, r.x
        pts[js] = bend(base, d0, zh, [BONE[b] for b in js[1:]], bp)
        ring_log.append(f"{ch}={float(np.linalg.norm(pts[8] - pts[4])):.2f}")

    # A thumb that HOLDS a folded finger - Ψ's thumb across the little finger, Χ's across the ring and
    # little - is in front of it from the camera's side, so on the photograph the two overlap. The 2D fit
    # cannot tell in front from behind and left the thumb a whole palm away from the finger it lies on.
    # Where the photograph shows the thumb tip on a folded finger, the thumb is brought down on it.
    # (Not on a fist, where everything already touches, and not on a ring, which has its own step.)
    if not is_fist(pts) and float(np.linalg.norm(a[8] - a[4])) >= 0.35:
        held, hd = None, 0.5
        for name, js in FINGERS.items():
            if name == "index" or not shut_now.get(name):
                continue
            for j in js[2:]:                           # middle joint, end joint, tip
                dd = float(np.linalg.norm(a[4] - a[j]))
                if dd < hd:
                    held, hd = j, dd
        if held is not None:
            tb = pts[1]
            td = tb - pts[0]; td -= zh * (td @ zh)
            want = pts[held].copy()
            if np.linalg.norm(td) > 1e-6 and float(np.linalg.norm(pts[4] - want)) > 0.3:
                td /= np.linalg.norm(td)
                lens = [BONE[b] for b in (2, 3, 4)]
                best, bp = None, None
                for l0 in (-0.5, 0.0, 0.5):
                    for m0 in (-0.8, 0.0, 0.8):
                        for c0 in (0.0, 0.6, 1.1):
                            r = least_squares(
                                lambda q: np.concatenate([
                                    (bend_thumb(tb, td, zh, lens, q)[1:, :2] - a[[2, 3, 4]]).reshape(-1) * 0.4,
                                    (bend_thumb(tb, td, zh, lens, q)[-1] - want) * 3.0]),
                                np.clip([l0, m0, c0], TLO, THI), bounds=(TLO, THI), max_nfev=400)
                            if best is None or r.cost < best:
                                best, bp = r.cost, r.x
                pts[[1, 2, 3, 4]] = bend_thumb(tb, td, zh, lens, bp)
                hold_log.append(f"{ch}={float(np.linalg.norm(pts[4] - want)):.2f}")

    P = cam(D[ch]["pose_world"])
    x = P[L_SH] - P[R_SH]; x /= np.linalg.norm(x)
    up = (P[L_SH] + P[R_SH]) / 2 - (P[L_HIP] + P[R_HIP]) / 2
    up -= x * (up @ x); up /= np.linalg.norm(up)
    B = np.stack([x, up, np.cross(x, up)])
    SW = float(np.linalg.norm(P[L_SH] - P[R_SH]))
    MIR = np.array([-1.0, 1.0, 1.0])
    fits.append((ch, float(np.abs(pts[:, :2] - a).max())))
    cams[ch] = [[round(float(v), 4) for v in q] for q in pts]
    res[ch] = {"t": [round(float(v), 4) for v in (B @ (P[L_WR] - P[L_SH])) / SW * MIR],
               "e": [round(float(v), 4) for v in (B @ (P[L_EL] - P[L_SH])) / SW * MIR],
               "h": [round(float(v), 4) for v in (((pts @ B.T) * MIR) / np.linalg.norm(pts[9])).reshape(-1)]}

json.dump(res, open(out, "w"), ensure_ascii=False, indent=0)
json.dump({'pts': cams, 'scale': scale}, open('/tmp/h/out/cam.json', 'w'))
MCP = {"I":5,"M":9,"R":13,"P":17}; TIP = {"I":8,"M":12,"R":16,"P":20}
print("how far each finger reaches out of its knuckle (1.0 straight out, ~0.2 shut into the palm)")
for ch in keys:
    p = np.array(res[ch]["h"]).reshape(21, 3)
    print(f"{ch}  " + " ".join(
        f"{k}={np.linalg.norm(p[TIP[k]]-p[MCP[k]])/sum(BONE[b] for b in range(MCP[k]+1, TIP[k]+1)):.2f}"
        for k in "IMRP"))
print("\nrings closed:", " ".join(ring_log))
print("thumbs holding a folded finger (gap left):", " ".join(hold_log) or "none")
print("rebuilt as shut:", " ".join(shut_log))
print("worst point off the photograph:", [(c, round(v, 3)) for c, v in sorted(fits, key=lambda r: -r[1])[:5]])
