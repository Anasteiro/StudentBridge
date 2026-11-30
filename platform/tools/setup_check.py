"""End of setup.bat: what is installed, what is optional and missing, what failed, each with the one thing to do.
Standard library only, nothing online.   python platform/tools/setup_check.py   (exit 1 if a required part is missing)
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIN = sys.platform == "win32"


def script(*parts: str) -> str:
    """A setup/start script spelled for this system: setup.bat on Windows, setup.command on macOS/Linux."""
    return ("\\" if WIN else "/").join(parts) + (".bat" if WIN else ".command")


def venv_python(folder: Path) -> Path:
    return folder / ".venv" / ("Scripts/python.exe" if WIN else "bin/python")


def imports(py: Path, *mods: str) -> bool:
    if not py.exists():
        return False
    code = "import " + ", ".join(mods)
    return subprocess.run([str(py), "-c", code], capture_output=True).returncode == 0


def checks() -> list[tuple[str, str, str]]:
    """(mark, what, what to do). mark: ✓ ok · ○ optional, missing · ✗ required, missing."""
    out = []
    p = venv_python(ROOT / "platform" / "server")
    out.append(("✓", "ClearNotes / platform", "") if imports(p, "fastapi", "pypdf", "pptx") else
               ("✗", "ClearNotes / platform", f"run {script('setup')} again and read the red lines"))
    s = venv_python(ROOT / "signbridge" / "server")
    out.append(("✓", "SignBridge (speech → sign)", "") if imports(s, "fastapi", "faster_whisper") else
               ("✗", "SignBridge (speech → sign)", f"run {script('signbridge', 'server', 'setup')} and read its error"))
    data = ROOT / "signbridge" / "server" / "signs" / "library.json"
    out.append(("✓", "Sign language data", "") if data.exists() else
               ("○", "Sign language data", f"optional: Releases → SignBridge_data_….zip → {script('signbridge', 'server', 'install_data')}"))
    node = shutil.which("node")
    fp_vendor = (ROOT / "facepilot" / "vendor" / "tasks-vision").is_dir()
    fp_model = (ROOT / "facepilot" / "models" / "face_landmarker.task").exists()
    if fp_vendor and fp_model:
        out.append(("✓", "FacePilot in the browser", ""))
    elif not node:
        out.append(("○", "FacePilot in the browser", f"optional: install Node.js LTS, then run {script('setup')} again"))
    else:
        out.append(("○", "FacePilot in the browser", ("run: py -3.12 facepilot\\setup.py" if WIN else "run: python3 facepilot/setup.py")))
    try:
        import urllib.request
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        opener.open("http://127.0.0.1:11434/api/tags", timeout=1).read()
        out.append(("✓", "Local AI (Ollama)", ""))
    except Exception:
        out.append(("○", "Local AI (Ollama)", f"optional: install Ollama, then {script('platform', 'server', 'llm')}"))
    gpu = shutil.which("nvidia-smi")
    out.append(("✓" if gpu else "○", "NVIDIA GPU (fast captions)", "" if gpu else "optional: captions work on the CPU, slower"))
    return out


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    rows = checks()
    print("\n  StudentBridge setup")
    print("  " + "-" * 60)
    for mark, what, todo in rows:
        print(f"  {mark} {what}" + (f"\n      → {todo}" if todo else ""))
    print("  " + "-" * 60)
    bad = [r for r in rows if r[0] == "✗"]
    print(("  Ready: double-click start.bat" if WIN else "  Ready: bash start.command") if not bad else "  Not ready yet: fix the ✗ lines above.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
