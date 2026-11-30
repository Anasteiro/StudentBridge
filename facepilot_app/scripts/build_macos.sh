#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "Build FacePilot.app on macOS; this script requires Darwin." >&2
    exit 1
fi

if [[ "$(uname -m)" != "arm64" ]]; then
    echo "Build on an Apple Silicon (arm64) Mac." >&2
    exit 1
fi

if [[ -z "${FACEPILOT_CODESIGN_IDENTITY:-}" ]]; then
    echo "WARNING: FACEPILOT_CODESIGN_IDENTITY is unset; the app will be ad-hoc signed." >&2
    echo "Accessibility permission may not persist across builds." >&2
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
if platform.machine() != "arm64":
    raise SystemExit("The selected Python interpreter must be native arm64.")
'

BUILD_ENV="$ROOT_DIR/.build/macos-arm64-venv"
if [[ ! -x "$BUILD_ENV/bin/python" ]]; then
    mkdir -p "$(dirname "$BUILD_ENV")"
    "$PYTHON_BIN" -m venv "$BUILD_ENV"
fi

"$BUILD_ENV/bin/python" -m pip install \
    --requirement requirements.txt \
    --requirement requirements-macos-build.txt
"$BUILD_ENV/bin/python" -m PyInstaller --noconfirm --clean FacePilot.spec

echo "Built: $ROOT_DIR/dist/FacePilot.app"
