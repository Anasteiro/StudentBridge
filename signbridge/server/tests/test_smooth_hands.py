import random

import clipprep


def _frames(vals, side="Right"):
    return [{"h": {side: [v] * 63}} if v is not None else {} for v in vals]


def test_off_is_identity():
    f = _frames([0, 1, 0])
    assert clipprep.smooth_hands(f, 0) is f


def test_noise_reduced_without_lag_or_drift():
    random.seed(0)
    clean = [i / 10 for i in range(40)]                     # a steady ramp: zero-phase smoothing keeps it in place
    noisy = [c + random.uniform(-0.05, 0.05) for c in clean]
    out = clipprep.smooth_hands(_frames(noisy), 1.0)
    got = [f["h"]["Right"][0] for f in out]
    err_in = sum(abs(a - b) for a, b in zip(noisy[5:-5], clean[5:-5]))
    err_out = sum(abs(a - b) for a, b in zip(got[5:-5], clean[5:-5]))
    assert err_out < 0.6 * err_in


def test_zero_phase_no_lag():
    clean = [i / 10 for i in range(40)]                      # a causal filter would trail a ramp; this one must not
    got = [f["h"]["Right"][0] for f in clipprep.smooth_hands(_frames(clean), 1.2)]
    assert all(abs(g - c) < 1e-4 for g, c in zip(got[4:-4], clean[4:-4]))


def test_gaps_split_runs_and_input_untouched():
    f = _frames([0, 0, None, 9, 9])
    out = clipprep.smooth_hands(f, 1.0)
    assert out[1]["h"]["Right"][0] == 0 and out[3]["h"]["Right"][0] == 9     # nothing leaks across the gap
    assert "h" not in out[2]
    assert f[0]["h"]["Right"][0] == 0 and out[0] is not f[0]
