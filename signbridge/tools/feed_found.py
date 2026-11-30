"""Dictionary videos you found (one sign each) -> a folder the feeder can read, named so nothing can mix up.

    python tools/feed_found.py FOLDER_OR_ZIP          -> to_record/feed/<sign id>/<video>

Each file name (greeklish, as downloaded) is looked up in NAMES; the sign it fills is found by its GLOSS
in your library, so the folder is named after the exact sign id and the feeder cannot attach the motion to
the wrong sign. The videos are copied UNCHANGED: upscaling, sharpening, denoising and brightening were
measured on these 34 clips (15/11) and every one of them made hand detection slightly worse, not better.

Not copied: names not in the table, names that are deliberately not mapped (see SKIP), and signs that
already have a recording (use --replace to feed them anyway).
"""
import argparse
import os
import re
import shutil
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(ROOT, "server"))

import matcher  # noqa: E402

FEED = os.path.join(ROOT, "to_record", "feed")
VIDEO = {".mp4", ".webm", ".mov", ".mkv", ".avi", ".m4v"}
NAMES = {
    "kanw": "ΚΑΝΩ", "kano": "ΚΑΝΩ", "panepisthmio": "ΠΑΝΕΠΙΣΤΗΜΙΟ", "pinakas": "ΠΙΝΑΚΑΣ", "ypologisths": "ΥΠΟΛΟΓΙΣΤΗΣ",
    "dialeksi": "ΔΙΑΛΕΞΗ", "xronia": "ΧΡΟΝΙΑ", "kathe": "ΚΑΘΕ", "algorithmos": "ΑΛΓΟΡΙΘΜΟΣ", "apopsi": "ΑΠΟΨΗ",
    "diaforetika": "ΔΙΑΦΟΡΕΤΙΚΟ", "diskolia": "ΔΥΣΚΟΛΟ", "efarmogi": "ΕΦΑΡΜΟΓΗ", "empeiria": "ΕΜΠΕΙΡΙΑ",
    "grigora": "ΓΡΗΓΟΡΑ", "kapoios": "ΚΑΠΟΙΟΣ", "metavliti": "ΜΕΤΑΒΛΗΤΗ", "moy_aresei": "ΑΡΕΣΕΙ", "otan": "ΟΤΑΝ",
    "pada": "ΠΑΝΤΑ", "panta": "ΠΑΝΤΑ", "periptosi": "ΠΕΡΙΠΤΩΣΗ", "pio_poly": "ΠΙΟ", "poly_endiaferon": "ΕΝΔΙΑΦΕΡΟΝ",
    "pragma": "ΠΡΑΓΜΑ", "programmatismos": "ΠΡΟΓΡΑΜΜΑΤΙΣΜΟΣ", "prospatho": "ΠΡΟΣΠΑΘΩ", "protimo": "ΠΡΟΤΙΜΩ",
    "simfono": "ΣΥΜΦΩΝΩ", "sinithos": "ΣΥΝΗΘΩΣ", "sizito": "ΣΥΖΗΤΩ", "stoixeio": "ΣΤΟΙΧΕΙΟ", "varetos": "ΒΑΡΕΤΟ",
    "xeirokrotima": "ΧΕΙΡΟΚΡΟΤΗΜΑ", "xristis": "ΧΡΗΣΤΗΣ",
    # the rest of the recording list, for videos found later
    "asxoloumai": "ΑΣΧΟΛΟΥΜΑΙ", "toulaxiston": "ΤΟΥΛΑΧΙΣΤΟΝ", "kati": "ΚΑΤΙ", "isos": "ΙΣΩΣ", "fora": "ΦΟΡΑ",
    "eksartatai": "ΕΞΑΡΤΑΤΑΙ", "epikoinono": "ΕΠΙΚΟΙΝΩΝΩ", "ginomai": "ΓΙΝΟΜΑΙ", "kanenas": "ΚΑΝΕΝΑΣ",
    "kalytera": "ΚΑΛΥΤΕΡΑ", "kalitera": "ΚΑΛΥΤΕΡΑ", "tote": "ΤΟΤΕ", "kalosorizo": "ΚΑΛΩΣΟΡΙΖΩ", "ara": "ΑΡΑ",
    "teleytaio": "ΤΕΛΕΥΤΑΙΟ", "teleutaio": "ΤΕΛΕΥΤΑΙΟ", "teleftaio": "ΤΕΛΕΥΤΑΙΟ",
}
SKIP = {"telos": "«τέλος» δεν είναι «τελευταίο»: δεν το βάζω στο ΤΕΛΕΥΤΑΙΟ. (Το «τέλος» πάει ήδη στο ΤΕΛΕΙΩΝΩ.)"}
CHECK = {"poly_endiaferon": "το βίντεο λέγεται «πολύ ενδιαφέρον»: δες αν δείχνει ΔΥΟ νοήματα (ΠΟΛΥ + ΕΝΔΙΑΦΕΡΟΝ)",
         "pio_poly": "το βίντεο λέγεται «πιο πολύ»: θα παίζεται για το «πιο»"}


def key(filename):
    stem = os.path.splitext(os.path.basename(filename))[0].lower()
    stem = re.sub(r"(mp4|webm)$", "", stem)            # "otanmp4.mp4"
    return re.sub(r"[\s\-]+", "_", stem).strip("_")


def plan(lib, files, replace=False):
    by_gloss = {}
    for e in lib.entries.values():
        by_gloss.setdefault(e["gloss"], e)
    rows = []
    for f in sorted(files):
        k = key(f)
        if k in SKIP:
            rows.append((f, None, "SKIP", SKIP[k]))
        elif k not in NAMES:
            rows.append((f, None, "UNKNOWN", "άγνωστο όνομα αρχείου"))
        else:
            e = by_gloss.get(NAMES[k])
            if e is None:
                rows.append((f, None, "UNKNOWN", f"δεν υπάρχει νόημα {NAMES[k]} στη βιβλιοθήκη"))
            elif (e.get("pose") or e.get("clip")) and not replace:
                rows.append((f, e, "HAVE", "έχει ήδη εγγραφή - δεν το πειράζω"))
            else:
                rows.append((f, e, "FEED", CHECK.get(k, "")))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--replace", action="store_true")
    a = ap.parse_args()
    src = a.source.strip('"')
    tmp = None
    if os.path.isfile(src) and src.lower().endswith(".zip"):
        tmp = tempfile.mkdtemp()
        zipfile.ZipFile(src).extractall(tmp)
        src = tmp
    if not os.path.isdir(src):
        sys.exit(f"Δεν βρήκα τον φάκελο: {src}")
    files = [os.path.join(d, f) for d, _, fs in os.walk(src) for f in fs if os.path.splitext(f)[1].lower() in VIDEO]
    rows = plan(matcher.SignLibrary(), files, a.replace)
    n = 0
    for f, e, what, note in rows:
        name = os.path.basename(f)
        if what == "FEED":
            dest = os.path.join(FEED, e["id"])
            os.makedirs(dest, exist_ok=True)
            shutil.copy2(f, os.path.join(dest, key(f) + os.path.splitext(f)[1].lower()))
            n += 1
            print(f"  OK    {name:26} -> {e['gloss']:16} ({e['id']}){'   ⚠ ' + note if note else ''}")
        else:
            print(f"  --    {name:26} {note}")
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{n} βίντεο έτοιμα στον φάκελο:\n   {FEED}\n(αυτή τη διαδρομή γράφεις στον feeder)")


if __name__ == "__main__":
    main()
