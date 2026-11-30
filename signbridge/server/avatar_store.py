"""Custom signing characters: upload, check, list, replace and remove VRM avatars (owner request, pre-pitch).

What is accepted, honestly: **VRM 0.x and VRM 1.0 files** (binary glTF 2.0 with the VRM humanoid extension), because
the renderer (avatar-src/avatar.js: three.js GLTFLoader + @pixiv/three-vrm) drives the VRM humanoid skeleton. A plain
.glb/.gltf without the VRM humanoid cannot be retargeted for signing, so it is refused with a clear reason, never
"half loaded". Nothing in an uploaded file is executed: it is parsed as data (the 12-byte GLB header and its JSON chunk)
and stored under a generated name. Files that point at outside URIs are refused: the renderer would fetch them, and
nothing may leave or be fetched from outside this computer (principle 2, docs/PRINCIPLES.md).

Uploaded characters live in signs/avatars/user/ (git-ignored with the rest of signs/avatars/*), next to the default
characters that come with the data zip. The defaults can never be replaced or deleted from here.
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import threading
import time
from pathlib import Path

MAX_BYTES = 64 * 1024 * 1024          # a detailed VRM is 10-30 MB; 64 MB leaves room without filling the disk
MAX_USER_AVATARS = 12
GLB_MAGIC = 0x46546C67                # b"glTF" little-endian
CHUNK_JSON = 0x4E4F534A
ID_RE = re.compile(r"^[a-z0-9][a-z0-9\-]{0,60}$")

# The bones the signer drives: without them a sign cannot be shown at all.
REQUIRED_BONES = ("hips", "spine", "neck", "head", "leftUpperArm", "leftLowerArm", "leftHand",
                  "rightUpperArm", "rightLowerArm", "rightHand")
# Handshapes need fingers; without them signs and fingerspelling lose meaning, so the user is warned.
FINGER_BONES = tuple(f"{side}{f}{seg}" for side in ("left", "right")
                     for f in ("Thumb", "Index", "Middle", "Ring", "Little") for seg in ("Proximal",))


class AvatarError(ValueError):
    """A reason the file cannot be used, in Greek, ready to show to the user."""


def _bone_names_v1(ext: dict) -> set[str]:
    human = (ext.get("humanoid") or {}).get("humanBones") or {}
    return {k for k, v in human.items() if isinstance(v, dict) and isinstance(v.get("node"), int)}


def _bone_names_v0(ext: dict) -> set[str]:
    bones = (ext.get("humanoid") or {}).get("humanBones") or []
    names = set()
    for b in bones:
        if isinstance(b, dict) and isinstance(b.get("bone"), str) and isinstance(b.get("node"), int):
            # VRM 0.x calls the thumb segments Proximal/Intermediate/Distal like 1.0 calls Metacarpal/Proximal/Distal;
            # for "is there a thumb" any thumb bone counts.
            names.add(b["bone"])
    for side in ("left", "right"):
        if any(n.startswith(f"{side}Thumb") for n in names):
            names.add(f"{side}ThumbProximal")
    return names


def inspect(data: bytes) -> dict:
    """Check a VRM file without running anything in it. Returns {vrm, title, author, licence, bones, warnings}.
    Raises AvatarError (Greek message) when the file cannot be used."""
    if not data:
        raise AvatarError("Το αρχείο είναι άδειο.")
    if len(data) > MAX_BYTES:
        raise AvatarError(f"Το αρχείο είναι πολύ μεγάλο ({len(data) // (1024 * 1024)} MB). Όριο: {MAX_BYTES // (1024 * 1024)} MB.")
    if data[:1] == b"{":
        raise AvatarError("Αυτό είναι .gltf σε μορφή κειμένου. Χρειάζεται χαρακτήρας VRM (.vrm).")
    if len(data) < 20:
        raise AvatarError("Το αρχείο δεν είναι χαρακτήρας VRM.")
    magic, version, length = struct.unpack_from("<III", data, 0)
    if magic != GLB_MAGIC:
        raise AvatarError("Το αρχείο δεν είναι χαρακτήρας VRM (δεν έχει τη μορφή glTF που περιμένουμε).")
    if version != 2:
        raise AvatarError(f"Παλιά μορφή glTF {version}. Υποστηρίζεται μόνο glTF 2.0 (VRM 0.x / 1.0).")
    if length != len(data):
        raise AvatarError("Το αρχείο είναι κομμένο ή χαλασμένο (το μέγεθος δεν ταιριάζει).")
    chunk_len, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != CHUNK_JSON or 20 + chunk_len > len(data):
        raise AvatarError("Το αρχείο είναι χαλασμένο (λείπει η περιγραφή του μοντέλου).")
    try:
        gltf = json.loads(data[20:20 + chunk_len].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise AvatarError("Το αρχείο είναι χαλασμένο (η περιγραφή του μοντέλου δεν διαβάζεται).") from e
    if not isinstance(gltf, dict) or not str((gltf.get("asset") or {}).get("version", "")).startswith("2."):
        raise AvatarError("Υποστηρίζεται μόνο glTF 2.0 (VRM 0.x / 1.0).")

    for kind in ("buffers", "images"):
        for item in gltf.get(kind) or []:
            uri = item.get("uri") if isinstance(item, dict) else None
            if uri and not str(uri).startswith("data:"):
                raise AvatarError("Το μοντέλο ζητά αρχεία από άλλη τοποθεσία ή το διαδίκτυο. "
                                  "Χρειάζεται ένα αυτόνομο αρχείο .vrm.")

    ext = gltf.get("extensions") or {}
    if "VRMC_vrm" in ext and isinstance(ext["VRMC_vrm"], dict):
        vrm, v = "1.0", ext["VRMC_vrm"]
        bones = _bone_names_v1(v)
        meta = v.get("meta") or {}
        title, authors = meta.get("name"), meta.get("authors") or []
        author = ", ".join(a for a in authors if isinstance(a, str))
        licence = meta.get("licenseUrl") or ""
        commercial = meta.get("commercialUsage") or ""
    elif "VRM" in ext and isinstance(ext["VRM"], dict):
        vrm, v = "0.x", ext["VRM"]
        bones = _bone_names_v0(v)
        meta = v.get("meta") or {}
        title, author = meta.get("title"), meta.get("author") or ""
        licence = meta.get("licenseName") or meta.get("otherLicenseUrl") or ""
        commercial = meta.get("commercialUssageName") or meta.get("commercialUsageName") or ""
    else:
        raise AvatarError("Αυτό είναι μοντέλο glTF/GLB χωρίς σκελετό VRM. Ο χαρακτήρας νοηματικής χρειάζεται "
                          "αρχείο VRM (0.x ή 1.0), π.χ. από VRoid Studio.")

    missing = [b for b in REQUIRED_BONES if b not in bones]
    if missing:
        raise AvatarError("Ο χαρακτήρας δεν έχει τα κόκαλα που χρειάζεται η νοηματική: " + ", ".join(missing) + ".")
    warnings = []
    no_fingers = [b for b in FINGER_BONES if b not in bones]
    if no_fingers:
        warnings.append("Λείπουν δάχτυλα (" + ", ".join(no_fingers[:4]) + ("…" if len(no_fingers) > 4 else "") +
                        "): τα σχήματα του χεριού και ο δακτυλοσυλλαβισμός δεν θα φαίνονται σωστά.")
    return {"vrm": vrm, "title": str(title or "")[:80], "author": str(author or "")[:120],
            "licence": str(licence or "")[:200], "commercial": str(commercial or "")[:60],
            "bones": len(bones), "warnings": warnings}


def _slug(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return (s or "avatar")[:40]


class AvatarStore:
    """Default characters (signs/avatars/*.vrm, read-only here) + the user's own (signs/avatars/user/*.vrm)."""

    def __init__(self, avatars_dir: Path):
        self.dir = Path(avatars_dir)
        self.user_dir = self.dir / "user"
        self.index_path = self.user_dir / "index.json"
        self._lock = threading.Lock()

    def _index(self) -> dict:
        try:
            d = json.loads(self.index_path.read_text(encoding="utf-8"))
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _save_index(self, idx: dict) -> None:
        self.user_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.index_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.index_path)

    def list(self) -> list[dict]:
        files = sorted(self.dir.glob("*.vrm"), key=lambda p: (p.stem != "default", p.stem))
        out = [{"id": p.stem, "name": p.stem, "url": f"/avatars/{p.name}", "custom": False} for p in files]
        idx = self._index()
        for aid, info in sorted(idx.items(), key=lambda kv: kv[1].get("added", 0)):
            f = self.user_dir / f"{aid}.vrm"
            if ID_RE.match(aid) and f.is_file():
                out.append({"id": aid, "name": info.get("name") or aid, "url": f"/avatars/user/{aid}.vrm", "custom": True,
                            **{k: info.get(k) for k in ("vrm", "title", "author", "licence", "commercial", "warnings", "mb")}})
        return out

    def add(self, filename: str, data: bytes, name: str = "", replace: str = "") -> dict:
        if not str(filename or "").lower().endswith(".vrm"):
            ext = Path(str(filename or "")).suffix.lower()
            if ext in (".glb", ".gltf"):
                raise AvatarError("Τα αρχεία .glb/.gltf χωρίς VRM δεν μπορούν να κάνουν νοηματική. Χρειάζεται .vrm "
                                  "(VRM 0.x ή 1.0).")
            raise AvatarError("Υποστηρίζονται μόνο αρχεία .vrm (VRM 0.x ή 1.0).")
        info = inspect(data)
        label = (name or info["title"] or Path(filename).stem).strip()[:60] or "Χαρακτήρας"
        with self._lock:
            idx = self._index()
            if replace:
                if not ID_RE.match(replace) or replace not in idx:
                    raise AvatarError("Δεν βρέθηκε ο χαρακτήρας που θέλεις να αντικαταστήσεις.")
                old = self.user_dir / f"{replace}.vrm"
                old.unlink(missing_ok=True)
                idx.pop(replace, None)
            elif len(idx) >= MAX_USER_AVATARS:
                raise AvatarError(f"Έχεις ήδη {MAX_USER_AVATARS} δικούς σου χαρακτήρες. Διάγραψε κάποιον πρώτα.")
            aid = f"{_slug(Path(filename).stem)}-{hashlib.sha256(data).hexdigest()[:10]}"
            self.user_dir.mkdir(parents=True, exist_ok=True)
            tmp = self.user_dir / f".{aid}.part"
            tmp.write_bytes(data)
            tmp.replace(self.user_dir / f"{aid}.vrm")
            idx[aid] = {"name": label, "added": time.time(), "mb": round(len(data) / (1024 * 1024), 1),
                        **{k: info[k] for k in ("vrm", "title", "author", "licence", "commercial", "warnings")}}
            self._save_index(idx)
        return next(a for a in self.list() if a["id"] == aid)

    def remove(self, aid: str) -> bool:
        if not ID_RE.match(aid or ""):
            return False
        with self._lock:
            idx = self._index()
            if aid not in idx:
                return False
            (self.user_dir / f"{aid}.vrm").unlink(missing_ok=True)
            idx.pop(aid, None)
            self._save_index(idx)
        return True
