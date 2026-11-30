import io, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wilor_setup as st


def test_unpack_takes_only_the_package_folder(tmp_path):
    z = tmp_path / "repo.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("WiLoR-mini-abc/README.md", "x")
        f.writestr("WiLoR-mini-abc/setup.py", "x")
        f.writestr("WiLoR-mini-abc/wilor_mini/__init__.py", "")
        f.writestr("WiLoR-mini-abc/wilor_mini/models/wilor.py", "A = 1")
        f.writestr("WiLoR-mini-abc/wilor_mini/../../evil.py", "boom")
    site = tmp_path / "site"
    site.mkdir()
    (site / "wilor_mini").mkdir()
    (site / "wilor_mini" / "old.py").write_text("stale")
    st.unpack("wilor_mini", z.as_uri(), site)
    assert (site / "wilor_mini" / "models" / "wilor.py").read_text() == "A = 1"
    assert not (site / "wilor_mini" / "old.py").exists()            # replaced, not merged
    assert not (tmp_path / "evil.py").exists() and not (site / "evil.py").exists()
    assert sorted(p.name for p in site.iterdir()) == ["wilor_mini"]


def test_python_version_gate():
    v = st.version_of([sys.executable])
    assert v == sys.version_info[:2]
    assert st.version_of(["definitely-not-a-python"]) is None
