"""Custom signing characters (avatar_store.py): only real VRM files with a signing skeleton are accepted, nothing in a
file is executed or fetched, the defaults cannot be touched, and a foreign web page cannot upload."""
import json
import os
import struct
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient  # noqa: E402

import app as A  # noqa: E402
from avatar_store import REQUIRED_BONES, AvatarError, AvatarStore, inspect  # noqa: E402

FINGERS = [f"{s}{f}Proximal" for s in ("left", "right") for f in ("Thumb", "Index", "Middle", "Ring", "Little")]


def glb(gltf: dict, version: int = 2, bad_length: bool = False) -> bytes:
    js = json.dumps(gltf).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    body = struct.pack("<II", len(js), 0x4E4F534A) + js
    total = 12 + len(body)
    return struct.pack("<III", 0x46546C67, version, total + (7 if bad_length else 0)) + body


def vrm1(bones=REQUIRED_BONES + tuple(FINGERS), **extra) -> bytes:
    return glb({"asset": {"version": "2.0"}, **extra, "extensions": {"VRMC_vrm": {
        "meta": {"name": "Δοκιμή", "authors": ["Α. Β."], "licenseUrl": "https://vrm.dev/licenses/1.0/"},
        "humanoid": {"humanBones": {b: {"node": i} for i, b in enumerate(bones)}}}}})


def vrm0(bones=REQUIRED_BONES + tuple(FINGERS)) -> bytes:
    return glb({"asset": {"version": "2.0"}, "extensions": {"VRM": {
        "meta": {"title": "Old", "author": "X", "licenseName": "CC_BY"},
        "humanoid": {"humanBones": [{"bone": b, "node": i} for i, b in enumerate(bones)]}}}})


def test_inspect_accepts_vrm_1_and_0():
    a = inspect(vrm1())
    assert a["vrm"] == "1.0" and a["title"] == "Δοκιμή" and a["author"] == "Α. Β." and a["warnings"] == []
    b = inspect(vrm0())
    assert b["vrm"] == "0.x" and b["licence"] == "CC_BY"


@pytest.mark.parametrize("data, reason", [
    (b"", "άδειο"),
    (b"MZ\x90\x00" + b"\x00" * 40, "δεν είναι χαρακτήρας VRM"),
    (b'{"asset":{"version":"2.0"}}', ".gltf"),
    (glb({"asset": {"version": "2.0"}}), "χωρίς σκελετό VRM"),
    (glb({"asset": {"version": "2.0"}}, version=1), "glTF 1"),
    (glb({"asset": {"version": "2.0"}}, bad_length=True), "κομμένο"),
])
def test_inspect_refuses_with_a_clear_reason(data, reason):
    with pytest.raises(AvatarError, match=reason):
        inspect(data)


def test_missing_signing_bones_refused_missing_fingers_warned():
    with pytest.raises(AvatarError, match="leftHand"):
        inspect(vrm1(bones=tuple(b for b in REQUIRED_BONES if b != "leftHand")))
    w = inspect(vrm1(bones=REQUIRED_BONES))["warnings"]
    assert w and "δάχτυλα" in w[0]


def test_outside_uris_are_refused():
    with pytest.raises(AvatarError, match="διαδίκτυο"):
        inspect(vrm1(buffers=[{"uri": "https://example.com/model.bin", "byteLength": 4}]))
    assert inspect(vrm1(images=[{"uri": "data:image/png;base64,AAAA"}]))  # embedded data is fine


def test_store_add_list_replace_remove(tmp_path):
    (tmp_path / "default.vrm").write_bytes(vrm1())
    st = AvatarStore(tmp_path)
    a = st.add("My Char.vrm", vrm1(), name="Η Μαρία")
    assert a["custom"] and a["name"] == "Η Μαρία" and a["url"].startswith("/avatars/user/")
    ids = [x["id"] for x in st.list()]
    assert ids[0] == "default" and a["id"] in ids
    b = st.add("other.vrm", vrm0(), replace=a["id"])
    assert a["id"] not in [x["id"] for x in st.list()] and b["id"] in [x["id"] for x in st.list()]
    assert not (tmp_path / "user" / f"{a['id']}.vrm").exists()
    assert not st.remove("default"), "defaults are never deleted from here"
    assert (tmp_path / "default.vrm").exists()
    assert not st.remove("../default")
    assert st.remove(b["id"]) and len(st.list()) == 1
    with pytest.raises(AvatarError, match=".vrm"):
        st.add("model.glb", vrm1())
    with pytest.raises(AvatarError, match="αντικαταστήσεις"):
        st.add("x.vrm", vrm1(), replace="nope")


def test_api_upload_and_origin_guard(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "avatar_store", AvatarStore(tmp_path))
    c = TestClient(A.app, client=("127.0.0.1", 50000))
    r = c.post("/api/avatars", files={"file": ("x.vrm", vrm1(), "application/octet-stream")}, data={"name": "Νέος"})
    assert r.status_code == 200, r.text
    aid = r.json()["id"]
    assert any(a["id"] == aid for a in c.get("/api/avatars").json())
    bad = c.post("/api/avatars", files={"file": ("x.vrm", b"not a model", "application/octet-stream")})
    assert bad.status_code == 400 and "VRM" in bad.json()["detail"]
    evil = c.post("/api/avatars", files={"file": ("x.vrm", vrm1(), "application/octet-stream")},
                  headers={"Origin": "https://evil.example"})
    assert evil.status_code == 403
    assert c.delete(f"/api/avatars/{aid}", headers={"Origin": "https://evil.example"}).status_code == 403
    platform = {"Origin": "http://127.0.0.1:8100"}
    assert c.delete(f"/api/avatars/{aid}", headers=platform).status_code == 200
    assert c.delete(f"/api/avatars/{aid}").status_code == 404
