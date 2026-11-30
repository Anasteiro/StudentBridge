"""Shared test setup: tests must never change tracked files (project principles)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def _keep_smplx_config_out_of_the_repo(tmp_path, monkeypatch):
    # smplx_import remembers its .pkl folder in server/signs/meta/smplx_import.json (a tracked file);
    # point it at a temporary file so running the tests leaves the repository unchanged.
    try:
        import smplx_import
    except Exception:          # module needs optional packages: nothing to protect
        return
    monkeypatch.setattr(smplx_import, "CONFIG", tmp_path / "smplx_import.json")
