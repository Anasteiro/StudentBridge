import os
import sys
import tempfile
from pathlib import Path

import pytest

SERVER = Path(__file__).resolve().parent.parent
ROOT = SERVER.parent
sys.path.insert(0, str(SERVER))
sys.path.insert(0, str(ROOT / "tools"))

# Tests never touch the real settings or a real language model.
os.environ.setdefault("UNIBRIDGE_DATA_DIR", tempfile.mkdtemp(prefix="ub-test-"))
os.environ.setdefault("UNIBRIDGE_LLM", "off")
os.environ.setdefault("UNIBRIDGE_SETTINGS", str(SERVER / "settings.does-not-exist.txt"))


@pytest.fixture(scope="session")
def samples(tmp_path_factory):
    import make_samples
    out = tmp_path_factory.mktemp("samples")
    make_samples.OUT = out
    make_samples.main()
    return out


class FakeLLM:
    """Scripted stand-in for the language model. `rewrite` is a function (system, user, attempt) -> answer."""

    def __init__(self, rewrite=None, summary=None, glossary=None, alt=None):
        self.rewrite, self.summary, self.glossary, self.alt = rewrite, summary, glossary, alt
        self.calls = []

    def chat(self, system, user, *, as_json=False, temperature=0.2, images=None, model=None, tag=""):
        self.calls.append(tag)
        if images:
            return self.alt or ""
        if as_json and "summary" in tag:
            return self.summary or "{}"
        if as_json and "glossary" in tag:
            return self.glossary or "{}"
        attempt = int(tag.rsplit(":", 1)[-1]) if tag.count(":") >= 3 else 0
        return self.rewrite(system, user, attempt) if self.rewrite else ""


@pytest.fixture
def fake_llm():
    return FakeLLM
