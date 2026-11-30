"""Check that StudentBridge reads the REAL Uniflix pages correctly. Run it on your computer (needs internet):

    platform\\server\\.venv\\Scripts\\python platform\\tools\\uniflix_check.py        (Windows)
    platform/server/.venv/bin/python platform/tools/uniflix_check.py        (Mac)

It reads the same public pages the platform reads (no login) and prints what it understood. Paste the output into an issue if something looks wrong.
"""
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # Windows consoles (cp1252) crashed on Greek
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))
from unibridge import uniflix as U  # noqa: E402

COURSE = "6973d135dac3b95f9358c612"     # Εισαγωγή στον Προγραμματισμό (ΤμΠληρ)
ok = True
ux = U.Uniflix(U.Fetcher(Path(tempfile.mkdtemp()), enabled=lambda: True))


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("OK   " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))


cat = ux.catalogue()
check("catalogue", len(cat) > 100, f"{len(cat)} courses")
lecs = ux.lectures(COURSE)
check("lectures of Εισαγωγή στον Προγραμματισμό", len(lecs) > 10, f"{len(lecs)} lectures")
if lecs:
    x = lecs[0]
    print("     newest:", x)
    check("date, lecturer, duration read", x["date"] and x["lecturers"] and x["seconds"])
    p = ux.player(x["id"])
    check("player page: playable video address", p["media"], (p["media"] or ["none found"])[0])
    print("     captions on Uniflix:", p["captions"] or "none", "| licence:", p["licence"] or "?")
m = ux.match("K04 Εισαγωγή στον Προγραμματισμό (2026)", ["Θανάσης Αυγερινός", "Παναγιώτης Σταματόπουλος"])
check("match K04 by title + lecturers", m and m[0]["id"] == COURSE and U.best(m), m[0]["verdict"] if m else "")
m = ux.match("K03 Γραμμική Άλγεβρα", ["Νάκος Βασίλειος"])
print("     K03 Γραμμική Άλγεβρα ->", [(c["title"], c["department"], c["verdict"], c["lecturers"][:3]) for c in m[:3]])
print("\nALL GOOD" if ok else "\nSomething did not read right: open an issue with this output.")
if not ok and lecs:
    print("\n--- first 3000 characters of the player page ---")
    print(ux.f.get(f"/vod/player?id={lecs[0]['id']}")[:3000])
