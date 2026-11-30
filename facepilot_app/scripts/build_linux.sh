#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ "$(uname -s)" != "Linux" ]]; then
    echo "Build FacePilot.AppImage on Linux; this script requires Linux." >&2
    exit 1
fi

if [[ "$(uname -m)" != "x86_64" ]]; then
    echo "Build on an x86_64 Linux machine." >&2
    exit 1
fi

if ! command -v objdump >/dev/null 2>&1; then
    echo "objdump was not found. Install the binutils package first." >&2
    exit 1
fi

PYTHON_BIN="${PYTHON:-python3.12}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    echo "Python 3.12 was not found. Install it or set PYTHON to its executable." >&2
    exit 1
fi

"$PYTHON_BIN" -c '
import platform
import sys
if sys.version_info[:2] != (3, 12):
    raise SystemExit("FacePilot packaging requires Python 3.12.")
if platform.machine() != "x86_64":
    raise SystemExit("The selected Python interpreter must be native x86_64.")
'

APPIMAGETOOL="${APPIMAGETOOL:-appimagetool}"
if ! command -v "$APPIMAGETOOL" >/dev/null 2>&1; then
    echo "appimagetool was not found. Install it from AppImageKit or set APPIMAGETOOL." >&2
    exit 1
fi

BUILD_ENV="$ROOT_DIR/.build/linux-x86_64-venv"
if [[ ! -x "$BUILD_ENV/bin/python" ]]; then
    mkdir -p "$(dirname "$BUILD_ENV")"
    "$PYTHON_BIN" -m venv "$BUILD_ENV"
fi

"$BUILD_ENV/bin/python" -m pip install \
    --requirement requirements.txt \
    --requirement requirements-linux-build.txt

"$BUILD_ENV/bin/python" -m PyInstaller \
    --noconfirm \
    --clean \
    --distpath "$ROOT_DIR/dist/linux-x86_64" \
    --workpath "$ROOT_DIR/build/linux-x86_64" \
    "$ROOT_DIR/FacePilot.linux.spec"

APPDIR="$ROOT_DIR/build/linux-x86_64/FacePilot.AppDir"
PYINSTALLER_DIST="$ROOT_DIR/dist/linux-x86_64/FacePilot"
OUTPUT="$ROOT_DIR/dist/FacePilot-x86_64.AppImage"

rm -rf "$APPDIR"
mkdir -p \
    "$APPDIR/usr/lib/facepilot" \
    "$APPDIR/usr/share/applications" \
    "$APPDIR/usr/share/icons/hicolor/scalable/apps"
cp -a "$PYINSTALLER_DIST/." "$APPDIR/usr/lib/facepilot/"
install -m 755 assets/linux/AppRun "$APPDIR/AppRun"
install -m 644 assets/linux/FacePilot.desktop "$APPDIR/FacePilot.desktop"
install -m 644 assets/linux/FacePilot.desktop \
    "$APPDIR/usr/share/applications/FacePilot.desktop"
install -m 644 assets/FacePilot.svg "$APPDIR/facepilot.svg"
install -m 644 assets/FacePilot.svg \
    "$APPDIR/usr/share/icons/hicolor/scalable/apps/facepilot.svg"
ln -sfn facepilot.svg "$APPDIR/.DirIcon"

mkdir -p "$ROOT_DIR/dist"
APPIMAGE_EXTRACT_AND_RUN=1 ARCH=x86_64 "$APPIMAGETOOL" "$APPDIR" "$OUTPUT"
chmod +x "$OUTPUT"

echo "Built: $OUTPUT"
