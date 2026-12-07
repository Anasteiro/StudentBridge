"""One-time installer for the WiLoR 3D-hand feature. Run it by double-clicking wilor_setup.bat.

It builds a SEPARATE Python environment in the folder .venv-wilor, so nothing in the main app can break:
  1. finds Python 3.10 - 3.12                4. unpacks WiLoR-mini and chumpy (plain Python code) into it
  2. creates .venv-wilor                      5. downloads the models (about 2.6 GB) and runs a self-test
  3. installs PyTorch (GPU build when an NVIDIA card is present) and the other packages
Safe to run again: finished steps are skipped. Uses only Python's standard library.
"""
import io
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv-wilor"
WIN = os.name == "nt"
VPY = VENV / ("Scripts/python.exe" if WIN else "bin/python")

# Exact versions that are known to work together (WiLoR-mini asks for torch <= 2.5 and Python 3.10).
TORCH = ["torch==2.5.1", "torchvision==0.20.1"]
PACKAGES = ["numpy==1.26.4", "scipy==1.13.1", "six", "dill", "opencv-python==4.10.0.84", "smplx==0.1.28", "timm==0.9.16",
            "einops", "ultralytics==8.1.34", "huggingface_hub", "scikit-image", "roma"]
# Pure-Python projects that have no proper installer; pinned to the exact commits that were reviewed.
ZIPS = {
    "wilor_mini": "https://github.com/warmshao/WiLoR-mini/archive/ebec42f94c389070cdd7dda6fd1bf0b4a659c960.zip",
    "chumpy": "https://github.com/mattloper/chumpy/archive/580566eafc9ac68b2614b64d6f7aaa84eebb70da.zip",
}

LICENCE = """
  Αυτό το βήμα κατεβάζει δύο ερευνητικά μοντέλα με ΔΙΚΕΣ ΤΟΥΣ άδειες:
    - WiLoR  (Imperial College London): CC-BY-NC-ND  -> μόνο ΜΗ εμπορική χρήση
    - MANO   (Max Planck Institute):    ερευνητική άδεια, μόνο ΜΗ εμπορική χρήση
      (το σωστό είναι να κάνεις και δωρεάν εγγραφή στο https://mano.is.tue.mpg.de για να αποδεχτείς τους όρους)
  Για εκπαιδευτικό / ερευνητικό project είναι εντάξει. ΔΕΝ επιτρέπεται σε εμπορικό προϊόν.
"""


def say(msg):
    print(msg, flush=True)


def step(n, msg):
    say(f"\n[{n}/6] {msg}")


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], **kw)


def version_of(cmd):
    """(major, minor) of a Python command, or None if it does not run or is 32-bit."""
    try:
        r = run(list(cmd) + ["-c", "import sys;print(sys.version_info[0],sys.version_info[1],int(sys.maxsize>2**32))"],
                capture_output=True, text=True, timeout=30)
        a, b, bits = r.stdout.split()
        return (int(a), int(b)) if bits == "1" else None
    except Exception:
        return None


def find_python():
    cands = []
    if WIN:
        cands += [["py", "-3.11"], ["py", "-3.10"], ["py", "-3.12"]]
    cands += [[getattr(sys, "_base_executable", None) or sys.executable], ["python3.11"], ["python3.10"], ["python3.12"],
              ["python3"], ["python"]]
    for c in cands:
        v = version_of(c)
        if v and (3, 10) <= v <= (3, 12):
            return c, v
    return None, None


def pip(*args):
    r = run([VPY, "-m", "pip", "install", "--disable-pip-version-check", *args])
    if r.returncode != 0:
        raise RuntimeError("pip install " + " ".join(a for a in args if not a.startswith("-"))[:120] + " απέτυχε")


def can_import(mods):
    return run([VPY, "-c", "import " + ", ".join(mods)], capture_output=True).returncode == 0


def unpack(name, url, site):
    """Copy the folder <name>/ from a GitHub zip into site-packages (the projects are plain Python files)."""
    say(f"   κατεβάζω {name}…")
    req = urllib.request.Request(url, headers={"User-Agent": "SignBridge-setup"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    dest = (site / name).resolve()
    tmp = site / f"_{name}_new"
    shutil.rmtree(tmp, ignore_errors=True)
    n = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for m in z.namelist():
            parts = Path(m).parts
            if len(parts) < 3 or parts[1] != name or m.endswith("/"):
                continue
            out = (tmp / Path(*parts[2:])).resolve()
            if tmp.resolve() not in out.parents:            # never write outside the target folder
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(z.read(m))
            n += 1
    if not (tmp / "__init__.py").exists():
        raise RuntimeError(f"το αρχείο του {name} δεν έχει την αναμενόμενη μορφή")
    shutil.rmtree(dest, ignore_errors=True)
    tmp.rename(dest)
    say(f"   {name}: {n} αρχεία")


def main():
    say("=" * 70)
    say("  SignBridge - εγκατάσταση 3D χεριών (WiLoR)")
    say("=" * 70)
    say(LICENCE)
    if "--yes" not in sys.argv:
        ans = input("  Γράψε  yes  (ή ναι) και πάτα Enter για να συνεχίσω (οτιδήποτε άλλο = ακύρωση): ").strip().lower()
        if ans not in ("ναι", "nai", "yes", "y", "ν"):
            say("  Ακυρώθηκε. Δεν εγκαταστάθηκε τίποτα.")
            return 1

    step(1, "Ψάχνω κατάλληλη Python (3.10 - 3.12)…")
    free = shutil.disk_usage(ROOT).free / 1e9
    if free < 9:
        say(f"   ΠΡΟΣΟΧΗ: ελεύθερος χώρος {free:.0f} GB. Χρειάζονται περίπου 9 GB. Ελευθέρωσε χώρο και ξανατρέξε.")
        return 1
    if VPY.exists() and version_of([VPY]):
        say(f"   υπάρχει ήδη το περιβάλλον .venv-wilor (Python {'.'.join(map(str, version_of([VPY])))})")
    else:
        py, v = find_python()
        if not py:
            say("   Δεν βρέθηκε Python 3.10, 3.11 ή 3.12 (64-bit).")
            say("   Λύση: κατέβασε την Python 3.11 από  https://www.python.org/downloads/release/python-3119/")
            say("   (Windows installer 64-bit), εγκατάστησέ την με τις προεπιλογές, και ξανατρέξε το wilor_setup.bat.")
            say("   Η υπάρχουσα Python σου ΔΕΝ πειράζεται - μπορούν να υπάρχουν και οι δύο.")
            return 1
        say(f"   βρέθηκε Python {v[0]}.{v[1]}: {' '.join(py)}")
        step(2, "Φτιάχνω το ξεχωριστό περιβάλλον .venv-wilor…")
        shutil.rmtree(VENV, ignore_errors=True)
        if run(py + ["-m", "venv", VENV]).returncode != 0 or not VPY.exists():
            say("   Δεν μπόρεσα να φτιάξω το περιβάλλον.")
            return 1
    run([VPY, "-m", "pip", "install", "--disable-pip-version-check", "-q", "--upgrade", "pip", "setuptools", "wheel"])

    step(3, "PyTorch (μεγάλο: περίπου 2.5 GB, μπορεί να πάρει 5-15 λεπτά)…")
    nvidia = shutil.which("nvidia-smi") is not None
    if can_import(["torch", "torchvision"]):
        say("   υπάρχει ήδη")
    elif nvidia:
        say("   βρέθηκε κάρτα NVIDIA -> έκδοση για GPU (CUDA 12.1)")
        pip(*TORCH, "--index-url", "https://download.pytorch.org/whl/cu121")
    elif sys.platform == "darwin":
        pip(*TORCH)
    else:
        say("   ΔΕΝ βρέθηκε κάρτα NVIDIA -> έκδοση για CPU (θα δουλεύει, αλλά αργά)")
        pip(*TORCH, "--index-url", "https://download.pytorch.org/whl/cpu")
    if nvidia:
        r = run([VPY, "-c", "import torch;print(int(torch.cuda.is_available()))"], capture_output=True, text=True)
        if r.stdout.strip() != "1":
            say("   ΠΡΟΣΟΧΗ: το PyTorch δεν βλέπει την κάρτα γραφικών. Ενημέρωσε τους οδηγούς NVIDIA και ξανατρέξε.")

    step(4, "Υπόλοιπα πακέτα…")
    pip(*PACKAGES)
    site = Path(run([VPY, "-c", "import sysconfig;print(sysconfig.get_paths()['purelib'])"], capture_output=True,
                    text=True).stdout.strip())
    if not site.is_dir():
        say("   Δεν βρήκα τον φάκελο site-packages του περιβάλλοντος.")
        return 1
    for name, url in ZIPS.items():
        if not (site / name / "__init__.py").exists():
            unpack(name, url, site)
    mods = ["torch", "torchvision", "cv2", "scipy", "smplx", "timm", "einops", "ultralytics", "roma", "skimage",
            "huggingface_hub", "chumpy", "wilor_mini"]
    r = run([VPY, "-c", "import " + ", ".join(mods)], capture_output=True, text=True)
    if r.returncode != 0:
        say("   Κάποιο πακέτο δεν φορτώνει. Στείλε αυτές τις γραμμές:")
        say("   " + "\n   ".join((r.stderr or "").strip().splitlines()[-8:]))
        return 1
    say("   όλα τα πακέτα φορτώνουν")

    step(5, "Κατεβάζω τα μοντέλα (περίπου 2.6 GB την πρώτη φορά) και κάνω δοκιμή…")
    r = run([VPY, ROOT / "wilor_service.py", "--selftest"], cwd=ROOT)
    if r.returncode != 0:
        say("\n   Η δοκιμή ΑΠΕΤΥΧΕ. Στείλε φωτογραφία από τις τελευταίες ~20 γραμμές αυτού του παραθύρου.")
        return 1

    step(6, "Έτοιμο!")
    say("   Τώρα: τρέξε feeder.bat. Στη σελίδα θα δεις το κουτάκι «WiLoR 3D χέρια» τσεκαρισμένο.")
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except Exception as e:
        say(f"\n   ΣΦΑΛΜΑ: {type(e).__name__}: {e}")
        say("   Στείλε φωτογραφία από αυτό το παράθυρο. Η κανονική εφαρμογή δεν έχει πειραχτεί.")
        code = 1
    sys.exit(code)
