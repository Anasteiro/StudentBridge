"""Downloads the tracking models (OpenMMLab RTMPose-hand and RTMW-x whole-body, both Apache-2.0) once, in the background.

The model itself runs in the browser (onnxruntime-web), so no Python machine-learning packages and no
NVIDIA card are needed. If the download fails the app keeps working with MediaPipe only.
"""
import io
import threading
import zipfile
from pathlib import Path

import requests

MODELS_DIR = Path(__file__).resolve().parent / "models"
HAND = MODELS_DIR / "rtmpose_hand.onnx"
HAND_URL = "https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/rtmpose-m_simcc-hand5_pt-aic-coco_210e-256x256-74fb594_20230320.zip"
# RTMW-x, 384x288, 133 whole-body points (70.2 AP on COCO-WholeBody). Used by the feeder for the sign dictionary.
WHOLEBODY = MODELS_DIR / "rtmw_x.onnx"
WHOLEBODY_URL = "https://download.openmmlab.com/mmpose/v1/projects/rtmw/onnx_sdk/rtmw-x_simcc-cocktail13_pt-ucoco_270e-384x288-0949e3a9_20230925.zip"

# RTMW3D-x (OpenMMLab RTMPose3D, Apache-2.0; ONNX conversion published for rtmlib). 133 points with depth.
# Research only (Phase 3 idea 1): downloaded on request, never in the background; ~400 MB.
RTMW3D = MODELS_DIR / "rtmw3d_x.onnx"
RTMW3D_URL = "https://huggingface.co/Soykaf/RTMW3D-x/resolve/main/onnx/rtmw3d-x_8xb64_cocktail14-384x288-b0a0eab7_20240626.onnx"

# The same files are mirrored on Hugging Face (as used by rtmlib) in case download.openmmlab.com is down.
OPENMMLAB = "https://download.openmmlab.com/mmpose/v1/projects/"
MIRROR = "https://huggingface.co/Tau-J/RTMPose/resolve/main/"

STATE = {"hand": "missing", "wholebody": "missing", "error": None}


def mirror_of(url: str):
    return MIRROR + url[len(OPENMMLAB):] if url.startswith(OPENMMLAB) else None


def extract_onnx(zip_bytes: bytes, target: Path) -> None:
    """The OpenMMLab zip holds the network as end2end.onnx (plus config files)."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".onnx")]
        if not names:
            raise RuntimeError("The model zip has no .onnx file inside.")
        names.sort(key=lambda n: ("end2end" not in n, len(n)))
        tmp = target.with_suffix(".part")
        tmp.write_bytes(z.read(names[0]))
        tmp.replace(target)


def _fetch(url: str, tag: str) -> bytes:
    r = requests.get(url, timeout=60, stream=True)
    r.raise_for_status()
    buf, total, got, last = io.BytesIO(), int(r.headers.get("content-length", 0)), 0, -1
    for chunk in r.iter_content(1 << 20):
        buf.write(chunk)
        got += len(chunk)
        pct = int(100 * got / total) if total else got >> 20
        if pct != last and (pct % 10 == 0 or not total):
            print(f"  [{tag}] downloading… {pct}{'%' if total else ' MB'}", flush=True)
            last = pct
    return buf.getvalue()


def _download_one(key: str, url: str, target: Path, tag: str, ready_msg: str):
    try:
        STATE[key] = "downloading"
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        try:
            data = _fetch(url, tag)
        except Exception:
            alt = mirror_of(url)
            if not alt:
                raise
            print(f"  [{tag}] main site failed, trying the mirror…", flush=True)
            data = _fetch(alt, tag)
        extract_onnx(data, target)
        STATE[key] = "ready"
        print(f"  [{tag}] ready ({ready_msg}).", flush=True)
    except Exception as e:  # never stop the app because of this
        STATE[key], STATE["error"] = "failed", f"{type(e).__name__}: {e}"
        print(f"  [{tag}] download failed ({STATE['error']}). The app still works without it.", flush=True)


def _download():
    if not (HAND.exists() and HAND.stat().st_size > 1_000_000):
        _download_one("hand", HAND_URL, HAND, "hand model", "better finger tracking is now on")
    if not (WHOLEBODY.exists() and WHOLEBODY.stat().st_size > 10_000_000):
        _download_one("wholebody", WHOLEBODY_URL, WHOLEBODY, "RTMW-x whole-body model", "the feeder can now use it")


def ensure_background():
    """Start the one-time download without blocking the server."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    hand_ok = HAND.exists() and HAND.stat().st_size > 1_000_000
    body_ok = WHOLEBODY.exists() and WHOLEBODY.stat().st_size > 10_000_000
    if hand_ok:
        STATE["hand"] = "ready"
    if body_ok:
        STATE["wholebody"] = "ready"
    if not (hand_ok and body_ok):
        threading.Thread(target=_download, daemon=True).start()


def rtmw3d_ready() -> bool:
    return RTMW3D.exists() and RTMW3D.stat().st_size > 50_000_000


def download_rtmw3d() -> bool:
    """Blocking one-time download of RTMW3D-x (a plain .onnx, not a zip). Writes via a temporary file."""
    if rtmw3d_ready():
        print("RTMW3D-x already downloaded.")
        return True
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    data = _fetch(RTMW3D_URL, "RTMW3D-x")
    if len(data) < 50_000_000:                  # an error page, not a 400 MB network
        raise RuntimeError(f"the download does not look like the model ({len(data)} bytes)")
    tmp = RTMW3D.with_suffix(".part")
    tmp.write_bytes(data)
    tmp.replace(RTMW3D)
    print(f"RTMW3D-x ready ({len(data) >> 20} MB): {RTMW3D}")
    return True


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["rtmw3d"]:
        sys.exit(0 if download_rtmw3d() else 1)
    print("usage: python server/models.py rtmw3d")
