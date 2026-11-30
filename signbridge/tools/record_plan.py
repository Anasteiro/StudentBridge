"""Everything left to record for the lectures, in one list - and the videos that can do it for you.

Reads server/signs/meta/lecture_plan.json (merged into the library at start-up) and the user's own
library, and splits what is still missing into:

  A  signs with a Dicta-Sign video: downloaded into to_record\\videos\\<id>.mp4, ready for the recorder
     ("from sign videos": choose them all at once - each is converted and saved by its file name)
  B  signs to perform yourself, copying an official dictionary video

Signs that already have a recording are listed as done. Run it again after recording: the list shrinks.

    python tools/record_plan.py              -> record_list.txt (+ downloads)
    python tools/record_plan.py --no-download
"""
import argparse
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(ROOT, "server"))

import matcher  # noqa: E402

VIDEOS = os.path.join(ROOT, "to_record", "videos")
DICTIONARY = "http://prosvasimo.iep.edu.gr/el/  (Λεξικό Ελληνικής Νοηματικής Γλώσσας)"


def plan_items(lib, plan):
    by_gloss = {}
    for e in lib.entries.values():
        by_gloss.setdefault(e["gloss"], e)
    items = []
    for n in plan.get("new") or []:
        e = by_gloss.get(n["gloss"]) or lib.entries.get(n["id"])
        if e:
            items.append({"id": e["id"], "gloss": e["gloss"], "words": e.get("words", [])[:5],
                          "video": n.get("video"), "done": bool(e.get("pose") or e.get("clip")), "note": n.get("note")})
    for g in plan.get("check_recorded") or []:
        e = by_gloss.get(g)
        if e and not any(i["id"] == e["id"] for i in items):
            items.append({"id": e["id"], "gloss": g, "words": e.get("words", [])[:5], "video": None,
                          "done": bool(e.get("pose") or e.get("clip")), "note": None})
    return items


def download(items):
    os.makedirs(VIDEOS, exist_ok=True)
    ok, failed = 0, []
    for i in items:
        dest = os.path.join(VIDEOS, f"{i['id']}.mp4")
        if os.path.exists(dest) and os.path.getsize(dest) > 10000:
            ok += 1
            continue
        try:
            req = urllib.request.Request(i["video"], headers={"User-Agent": "SignBridge/1.0 (educational)"})
            with urllib.request.urlopen(req, timeout=60) as r, open(dest + ".part", "wb") as f:
                f.write(r.read())
            os.replace(dest + ".part", dest)
            ok += 1
            print(f"  downloaded {i['id']}.mp4  ({i['gloss']})", flush=True)
        except OSError as e:
            failed.append((i, str(e)[:80]))
    return ok, failed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-download", action="store_true")
    ap.add_argument("--out", default="record_list.txt")
    a = ap.parse_args()
    lib = matcher.SignLibrary()
    plan = json.load(open(matcher.PLAN_FILE, encoding="utf-8"))
    items = plan_items(lib, plan)
    done = [i for i in items if i["done"]]
    by_video = [i for i in items if not i["done"] and i["video"]]
    by_hand = [i for i in items if not i["done"] and not i["video"]]
    failed = []
    if by_video and not a.no_download:
        print(f"Downloading {len(by_video)} Dicta-Sign videos into to_record\\videos ...", flush=True)
        _, failed = download(by_video)
    L = [f"ΛΙΣΤΑ ΚΑΤΑΓΡΑΦΗΣ ΝΟΗΜΑΤΩΝ - {len(items)} συνολικά: "
         f"{len(done)} έτοιμα, {len(by_video)} από βίντεο (αυτόματα), {len(by_hand)} με το χέρι", ""]
    L.append(f"=== Α. ΑΥΤΟΜΑΤΑ ΑΠΟ ΒΙΝΤΕΟ ({len(by_video)}) - τα αρχεία είναι στο to_record\\videos ===")
    L.append("    Στον recorder: «Από βίντεο» → διάλεξε ΟΛΑ τα αρχεία του φακέλου μαζί → περίμενε.")
    for i in by_video:
        L.append(f"  [ ] {i['gloss']:18} {i['id']}.mp4")
    for i, err in failed:
        L.append(f"      ! δεν κατέβηκε το {i['id']}.mp4 ({err}) - κατέβασέ το από: {i['video']}")
    L += ["", f"=== Β. ΜΕ ΤΟ ΧΕΡΙ ΜΠΡΟΣΤΑ ΣΤΗΝ ΚΑΜΕΡΑ ({len(by_hand)}) ===",
          f"    Βρες το νόημα στο {DICTIONARY}, δες το βίντεο, και κάν' το ίδιο.",
          "    Στον recorder γράφεις το «κωδικό» (2η στήλη), ΟΧΙ την ελληνική λέξη."]
    for n, i in enumerate(by_hand, 1):
        note = f"   ({i['note']})" if i.get("note") else ""
        L.append(f"  [ ] {n:2}. {i['gloss']:18} κωδικός: {i['id']:18} λέξεις: {', '.join(w.replace('_', ' ') for w in i['words'])}{note}")
    if done:
        L += ["", f"=== ΕΤΟΙΜΑ ({len(done)}) ===", "  " + ", ".join(i["gloss"] for i in done)]
    text = "\n".join(L) + "\n"
    open(a.out, "w", encoding="utf-8").write(text)
    print("\n" + text + f"-> {a.out}")


if __name__ == "__main__":
    main()
