"""Called by start.bat / start.command in the background: waits until StudentBridge really answers, says in plain
Greek what works and what is missing (and how to fix it), then opens the browser. Standard library only, talks to
127.0.0.1 only.

    python platform/tools/start_check.py [--no-browser] [--timeout 120]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLATFORM = "http://127.0.0.1:8100"
SIGN = "http://127.0.0.1:8000"
OLLAMA = "http://127.0.0.1:11434"


def get(url: str, timeout: float = 2.0):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))      # never through a proxy
    try:
        with opener.open(url, timeout=timeout) as r:
            return json.loads(r.read() or b"{}") if r.status == 200 else None
    except Exception:
        return None


def wait(url: str, seconds: float):
    end = time.time() + seconds
    while time.time() < end:
        got = get(url)
        if got is not None:
            return got
        time.sleep(1.0)
    return None


def report(timeout: float) -> tuple[bool, list[str]]:
    lines = []
    plat = wait(PLATFORM + "/api/status", timeout)
    if plat is None:
        return False, ["✗ Το StudentBridge δεν ξεκίνησε σε " + str(int(timeout)) + " δευτερόλεπτα.",
                       "  Δες το μαύρο παράθυρο για το σφάλμα. Αν λέει «address already in use», κάποιο άλλο "
                       "StudentBridge τρέχει ήδη: κλείσε το ή άνοιξε το " + PLATFORM]
    lines.append("✓ StudentBridge: έτοιμο στο " + PLATFORM)
    sign_venv = (ROOT / "signbridge" / "server" / ".venv").exists()
    sign_data = (ROOT / "signbridge" / "server" / "signs" / "library.json").exists()
    if not sign_venv:
        lines.append("○ Νοηματική: δεν έχει εγκατασταθεί (τρέξε setup.bat). Όλα τα άλλα δουλεύουν.")
    else:
        sb = wait(SIGN + "/api/health", 60)
        if sb is None:
            lines.append("✗ Νοηματική: δεν απαντά. Δες το παράθυρο «SignBridge» για σφάλμα.")
        elif not sign_data:
            lines.append("○ Νοηματική: τρέχει, αλλά λείπει η βιβλιοθήκη νοημάτων. Κατέβασε το SignBridge_data_….zip "
                         "από τα Releases του StudentBridge και τρέξε signbridge\\server\\install_data.bat.")
        else:
            lines.append("✓ Νοηματική: έτοιμη (" + str(sb.get("engine", "")) + ")")
    ai = get(OLLAMA + "/api/tags")
    if ai is None:
        lines.append("○ Τοπικό AI (Ollama): δεν τρέχει. Το ClearNotes και η «Ρώτα τη διάλεξη» δουλεύουν χωρίς AI "
                     "(κανόνες και αποσπάσματα). Για AI: platform\\server\\llm.bat.")
    elif plat.get("llm") == "on":
        lines.append("✓ Τοπικό AI: έτοιμο (" + str(plat.get("llm_model", "")) + ")")
    else:
        lines.append("○ Τοπικό AI: το Ollama τρέχει αλλά λείπει το μοντέλο. Τρέξε platform\\server\\llm.bat.")
    face = list((ROOT / "facepilot" / "models").glob("*.task")) if (ROOT / "facepilot" / "models").exists() else []
    lines.append("✓ FacePilot: έτοιμο (ενεργοποιείται από τις Ρυθμίσεις)" if face else
                 "○ FacePilot: λείπει το μοντέλο προσώπου (facepilot\\models\\face_landmarker.task, από το setup).")
    return True, lines


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--timeout", type=float, default=120)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ok, lines = report(a.timeout)
    print("\n  ── StudentBridge ──────────────────────────────")
    for ln in lines:
        print("  " + ln)
    print("  ───────────────────────────────────────────────")
    print("  Όλα μένουν σε αυτόν τον υπολογιστή. Κλείσε τα παράθυρα για να σταματήσει.\n", flush=True)
    if ok and not a.no_browser:
        webbrowser.open(PLATFORM)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
