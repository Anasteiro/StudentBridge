"""PyInstaller spec for the Linux X11 desktop application."""

from pathlib import Path
from PyInstaller.utils.hooks import collect_dynamic_libs


ROOT = Path(SPECPATH).resolve()
SRC = ROOT / "src"
MODEL = SRC / "face_landmarker.task"

if not MODEL.is_file():
    raise FileNotFoundError(f"Required Face Landmarker model not found: {MODEL}")

MEDIAPIPE_TASKS_C_LIBRARIES = collect_dynamic_libs("mediapipe.tasks.c")

a = Analysis(
    [str(SRC / "main.py")],
    pathex=[str(SRC)],
    binaries=MEDIAPIPE_TASKS_C_LIBRARIES,
    datas=[(str(MODEL), ".")],
    hiddenimports=[
        "mediapipe.tasks.c",
        "pyautogui._pyautogui_x11",
        "Xlib",
        "Xlib.display",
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
    [],
    exclude_binaries=True,
    name="FacePilot",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="FacePilot",
)
