"""tools/data_pack.py: the team's library travels as one zip. Keys never go in; install never escapes server/signs."""
import importlib.util
import json
import zipfile
from pathlib import Path

import pytest


def load(root):
    spec = importlib.util.spec_from_file_location("data_pack", Path(__file__).resolve().parents[2] / "tools/data_pack.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ROOT, m.SIGNS = root, root / "server" / "signs"
    return m


def make_lib(root, gloss="X"):
    s = root / "server" / "signs"
    (s / "poses").mkdir(parents=True)
    (s / "library.json").write_text(json.dumps({"signs": [{"id": "x", "gloss": gloss, "words": ["x"]}]}), encoding="utf-8")
    (s / "poses" / "x.json").write_text('{"frames": [{"b": {}}], "source": "dictasign:gsl_1"}', encoding="utf-8")
    (s / "settings.txt").write_text("GROQ_API_KEY=secret", encoding="utf-8")
    (s / "my.pem").write_text("-----BEGIN " + "PRIVATE KEY-----", encoding="utf-8")  # split so the packer's secret scan does not flag this file
    return s


def test_make_leaves_out_keys_and_counts_sources(tmp_path):
    m = load(tmp_path)
    make_lib(tmp_path)
    z = m.make(tmp_path / "d.zip")
    names = zipfile.ZipFile(z).namelist()
    assert "server/signs/library.json" in names and "server/signs/poses/x.json" in names
    assert not any(n.endswith(("settings.txt", ".pem")) for n in names)
    assert "README_DATA.md" in names
    info = m.info(z)
    assert info["library_signs"] == 1 and info["pose_sources"] == {"dictasign": 1}


def test_install_backs_up_first(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    make_lib(a, "NEW")
    z = load(a).make(tmp_path / "d.zip")
    make_lib(b, "OLD")
    load(b).install(z)
    assert "NEW" in (b / "server/signs/library.json").read_text(encoding="utf-8")
    backups = list((b / "server" / "backups").iterdir())
    assert backups and "OLD" in (backups[0] / "library.json").read_text(encoding="utf-8")


def test_install_refuses_paths_outside_signs(tmp_path):
    m = load(tmp_path)
    z = tmp_path / "evil.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("DATA_MANIFEST.json", "{}")
        f.writestr("server/signs/../../start.bat", "bad")
    with pytest.raises(SystemExit):
        m.install(z)
    assert not (tmp_path / "start.bat").exists()


def _wrapped(src_zip, dst_zip, prefix, junk=True):
    """Re-compress a data zip the way Finder / Windows do: everything inside one extra folder (+ macOS junk)."""
    with zipfile.ZipFile(src_zip) as a, zipfile.ZipFile(dst_zip, "w") as b:
        for n in a.namelist():
            b.writestr(prefix + n, a.read(n))
        if junk:
            b.writestr("__MACOSX/" + prefix + "._DATA_MANIFEST.json", "x")
            b.writestr(prefix + ".DS_Store", "x")


def test_install_accepts_zip_recompressed_inside_a_folder(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    make_lib(a, "NEW")
    z = load(a).make(tmp_path / "d.zip")
    w = tmp_path / "wrapped.zip"
    _wrapped(z, w, "SignBridge_data_2026-11-17/")
    make_lib(b, "OLD")
    load(b).install(w)
    assert "NEW" in (b / "server/signs/library.json").read_text(encoding="utf-8")
    assert not (b / "__MACOSX").exists()


def test_install_accepts_an_already_unzipped_folder(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    make_lib(a, "NEW")
    z = load(a).make(tmp_path / "d.zip")
    out = tmp_path / "SignBridge_data_2026-11-17"
    zipfile.ZipFile(z).extractall(out)
    make_lib(b, "OLD")
    load(b).install(out)
    assert "NEW" in (b / "server/signs/library.json").read_text(encoding="utf-8")


def test_wrong_zip_says_what_it_found(tmp_path, capsys):
    m = load(tmp_path)
    z = tmp_path / "other.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("something/readme.txt", "hi")
    with pytest.raises(SystemExit) as e:
        m.install(z)
    assert "something" in str(e.value) and "DATA_MANIFEST.json" in str(e.value)


def test_wrapped_zip_still_refuses_paths_outside_signs(tmp_path):
    m = load(tmp_path)
    z = tmp_path / "evil.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("pack/DATA_MANIFEST.json", "{}")
        f.writestr("pack/server/start.bat", "bad")
    with pytest.raises(SystemExit):
        m.install(z)
    assert not (tmp_path / "server" / "start.bat").exists()
