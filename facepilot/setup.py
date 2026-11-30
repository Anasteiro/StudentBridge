"""FacePilot setup (once): puts the MediaPipe files next to FacePilot so it runs fully offline.

    python facepilot/setup.py

1. Copies @mediapipe/tasks-vision (Apache-2.0) from SignBridge's avatar-src/node_modules into facepilot/vendor/.
   (setup.bat / setup.command run `npm install` there first.)
2. Puts face_landmarker.task (Apache-2.0, Google) into facepilot/models/: copied from facepilot/legacy/src if the
   team's original folder has it, else downloaded ONCE from Google's official model storage. Nothing else is
   downloaded and FacePilot itself never goes online.
"""
import shutil
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TV = ROOT / "signbridge" / "avatar-src" / "node_modules" / "@mediapipe" / "tasks-vision"
VENDOR = HERE / "vendor" / "tasks-vision"
MODEL = HERE / "models" / "face_landmarker.task"
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/"
             "face_landmarker.task")


def model_only(out: Path) -> int:
    """`--model-only --out <file>`: just the face model, for building the FacePilot desktop app (CI or by hand)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    src = MODEL if MODEL.exists() else HERE / "legacy" / "src" / "face_landmarker.task"
    if src.exists():
        shutil.copy2(src, out)
    else:
        urllib.request.urlretrieve(MODEL_URL, out)
    print(f"OK  face model at {out} ({out.stat().st_size} bytes)")
    return 0


def main() -> int:
    if "--model-only" in sys.argv:
        args = sys.argv[1:]
        out = Path(args[args.index("--out") + 1]) if "--out" in args else MODEL
        return model_only(out.resolve())
    ok = True
    if TV.exists():
        (VENDOR / "wasm").mkdir(parents=True, exist_ok=True)
        shutil.copy2(TV / "vision_bundle.mjs", VENDOR / "vision_bundle.mjs")
        for f in (TV / "wasm").iterdir():
            shutil.copy2(f, VENDOR / "wasm" / f.name)
        print("OK  MediaPipe tasks-vision copied to facepilot/vendor")
    else:
        print("--  MediaPipe tasks-vision not found: run `npm install` in signbridge/avatar-src, then this again")
        ok = False
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    legacy = HERE / "legacy" / "src" / "face_landmarker.task"
    if MODEL.exists():
        print("OK  face model already in facepilot/models")
    elif legacy.exists():
        shutil.copy2(legacy, MODEL)
        print("OK  face model copied from facepilot/legacy/src")
    else:
        try:
            urllib.request.urlretrieve(MODEL_URL, MODEL)
            print("OK  face model downloaded from Google's model storage")
        except OSError as e:
            print(f"--  could not download the face model ({e}); copy face_landmarker.task into facepilot/models/")
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
