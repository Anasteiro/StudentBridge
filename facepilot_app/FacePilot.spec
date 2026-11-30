# PyInstaller spec for a native Apple Silicon macOS application bundle.
import os
from pathlib import Path
from PyInstaller.utils.hooks import collect_dynamic_libs


ROOT = Path(SPECPATH).resolve()
SRC = ROOT / "src"
MODEL = SRC / "face_landmarker.task"
CODESIGN_IDENTITY = os.environ.get("FACEPILOT_CODESIGN_IDENTITY") or None
ENTITLEMENTS_FILE = str(ROOT / "assets" / "FacePilot.entitlements")
# MediaPipe 0.10.21 (pinned, SPEC section 10): native code lives in mediapipe/python (*.so + bundled dylibs).
MEDIAPIPE_LIBRARIES = collect_dynamic_libs("mediapipe")

if not MODEL.is_file():
    raise FileNotFoundError(f"Required Face Landmarker model not found: {MODEL}")

# Place the model at the frozen application's root for main.py's
# Path(__file__).resolve().with_name("face_landmarker.task") lookup.
a = Analysis(
    [str(SRC / "main.py")],
    pathex=[str(SRC)],
    binaries=MEDIAPIPE_LIBRARIES,
    datas=[(str(MODEL), ".")],
    hiddenimports=[
        "AVFoundation",
        "ApplicationServices",
        "eye_gaze",
        "eye_tracking",
        "ocr_targets",
        "Vision",
        "pyautogui._pyautogui_osx",
        "Quartz",
        "Quartz.CoreGraphics",
        "AppKit",
        "Foundation",
        "objc",
        "CoreFoundation",
        "CoreMedia",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    argv_emulation=False,
    target_arch="arm64",
    codesign_identity=CODESIGN_IDENTITY,
    entitlements_file=ENTITLEMENTS_FILE,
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

app = BUNDLE(
    coll,
    name="FacePilot.app",
    icon=str(ROOT / "assets" / "FacePilot.icns"),
    codesign_identity=CODESIGN_IDENTITY,
    entitlements_file=ENTITLEMENTS_FILE,
    bundle_identifier="com.facepilot.app",
    info_plist={
        "CFBundleDisplayName": "FacePilot",
        "NSCameraUsageDescription": (
            "FacePilot uses the camera to track facial landmarks and gestures."
        ),
        "NSHighResolutionCapable": True,
    },
)
