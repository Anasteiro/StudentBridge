"""The main app's side of the WiLoR 3D-hand service (see wilor_service.py).

The service lives in its own Python environment (.venv-wilor). If that folder does not exist the feature is simply
"not installed" and everything else works as before. The service is started the first time the feeder asks for
it and stopped when the app closes.
"""
import asyncio
import atexit
import os
import subprocess
import threading
import time
from pathlib import Path

import requests
from fastapi import APIRouter, HTTPException, Request

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv-wilor"
PORT = 8011
URL = f"http://127.0.0.1:{PORT}"

router = APIRouter(prefix="/api/wilor")
_proc = None
_lock = threading.Lock()
_http = requests.Session()
_started_at = 0.0


def python_path() -> Path:
    return VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def installed() -> bool:
    return python_path().exists() and (ROOT / "wilor_service.py").exists()


def _health():
    try:
        return _http.get(f"{URL}/health", timeout=2).json()
    except Exception:
        return None


def start():
    """Start the service if it is installed and not already running. Returns immediately; loading takes a while."""
    global _proc, _started_at
    with _lock:
        if not installed() or (_proc and _proc.poll() is None) or _health():
            return
        _proc = subprocess.Popen([str(python_path()), str(ROOT / "wilor_service.py"), "--port", str(PORT)], cwd=str(ROOT))
        _started_at = time.time()


def stop():
    global _proc
    if _proc and _proc.poll() is None:
        _proc.terminate()
    _proc = None


atexit.register(stop)


def status() -> dict:
    if not installed():
        return {"state": "not_installed"}
    h = _health()
    if h:
        return h
    if _proc and _proc.poll() is None:
        return {"state": "loading", "seconds": int(time.time() - _started_at)}
    if _proc and _proc.poll() is not None:
        return {"state": "failed", "error": f"the WiLoR process stopped (exit code {_proc.returncode}); see the server window"}
    return {"state": "stopped"}


@router.get("/status")
def get_status(start_it: int = 0):
    if start_it:
        start()
    return status()


@router.post("/predict")
async def predict(request: Request, hints: str = ""):
    body = await request.body()
    if not body:
        raise HTTPException(400, "No picture.")
    try:
        r = await asyncio.to_thread(_http.post, f"{URL}/predict", params={"hints": hints}, data=body,
                                    headers={"Content-Type": "image/jpeg"}, timeout=60)
    except requests.RequestException as e:
        raise HTTPException(503, f"WiLoR is not running ({type(e).__name__}).")
    if r.status_code != 200:
        try:
            detail = r.json().get("detail", r.text)
        except Exception:
            detail = r.text
        raise HTTPException(r.status_code if r.status_code in (400, 503) else 502, str(detail)[:300])
    return r.json()
