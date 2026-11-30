"""Privacy & data-hygiene regression tests (Hard Rules 2 & 4).

Verifies:
  1. signbridge/tools/eval/requirements.txt pins mediapipe==0.10.21 (versions >= 0.10.35 embed
     a Google Clearcut analytics logger in libmediapipe.dll).
  2. If mediapipe is installed in the active Python environment, none of its native binaries
     (.dll/.pyd/.so/.dylib) contain known telemetry markers (clearcut, play.googleapis.com, etc.).
  3. signbridge/.gitignore ignores overlay & run output folders so private/STS data never enters git.
"""
from __future__ import annotations

import importlib.util
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
MARKERS = (b"clearcut", b"play.googleapis.com", b"firebaselogging", b"google-analytics.com", b"app-measurement.com")
BIN_SUFFIXES = {".dll", ".pyd", ".so", ".dylib"}


def test_eval_requirements_pins_clean_mediapipe():
    req = (ROOT / "tools" / "eval" / "requirements.txt").read_text(encoding="utf-8")
    lines = [ln.strip() for ln in req.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    mp_lines = [ln for ln in lines if re.match(r"^mediapipe(\b|[=<>!~])", ln, re.I)]
    assert mp_lines == ["mediapipe==0.10.21"], f"mediapipe must be pinned to 0.10.21, found {mp_lines}"


def test_installed_mediapipe_has_no_telemetry_markers():
    spec = importlib.util.find_spec("mediapipe")
    if spec is None or not spec.origin:
        return  # mediapipe not installed in app venv (browser WASM used instead)
    pkg_dir = Path(spec.origin).resolve().parent
    hits = []
    for p in pkg_dir.rglob("*"):
        if p.is_file() and p.suffix.lower() in BIN_SUFFIXES:
            blob = p.read_bytes()
            for m in MARKERS:
                if m in blob:
                    hits.append((str(p.relative_to(pkg_dir)), m.decode()))
    assert not hits, f"Telemetry markers found in mediapipe binaries: {hits}"


def test_gitignore_covers_overlay_and_run_folders():
    gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in ("server/signs/meta/runs/", "server/signs/poses_*/", "server/signs/sts_*/"):
        assert pattern in gi, f"Missing {pattern} in signbridge/.gitignore"
    # Verify with git check-ignore when inside a git worktree
    probe_paths = [
        "signbridge/server/signs/meta/runs/sts_inventory_plan_test.json",
        "signbridge/server/signs/poses_repaired/test.json",
        "signbridge/server/signs/poses_sts2/test.json",
        "signbridge/server/signs/sts_out/test.json",
    ]
    res = subprocess.run(["git", "check-ignore", *probe_paths], cwd=str(REPO), capture_output=True, text=True)
    if res.returncode in (0, 1) and "not a git repository" not in res.stderr.lower():
        ignored = {ln.strip().replace("\\", "/") for ln in res.stdout.splitlines() if ln.strip()}
        for p in probe_paths:
            assert p in ignored, f"git check-ignore did not ignore {p} (ignored={ignored})"
