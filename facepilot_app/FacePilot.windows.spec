"""PyInstaller spec for the Windows x64 desktop application."""

from pathlib import Path
from PyInstaller.utils.hooks import collect_dynamic_libs, collect_submodules


ROOT = Path(SPECPATH).resolve()
SRC = ROOT / "src"
MODEL = SRC / "face_landmarker.task"

if not MODEL.is_file():
    raise FileNotFoundError(f"Required Face Landmarker model not found: {MODEL}")

# MediaPipe 0.10.21 (pinned, SPEC section 10): native code lives in mediapipe/python (*.pyd + opencv_world dll).
MEDIAPIPE_LIBRARIES = collect_dynamic_libs("mediapipe")

a = Analysis(
    [str(SRC / "main.py")],
    pathex=[str(SRC)],
    binaries=MEDIAPIPE_LIBRARIES,
    datas=[(str(MODEL), ".")],
    hiddenimports=[
        "pyautogui._pyautogui_win",
        "eye_gaze",
        "eye_tracking",
        "ocr_targets",
        *collect_submodules("winrt"),
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["mouseinfo"],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="FacePilot",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)
