"""SPEC.md §11 lists every platform route, and only real ones (review R1-3: SPEC had drifted from the code)."""
import re
from pathlib import Path

import app as server_app

SPEC = Path(__file__).resolve().parents[3] / "docs" / "SPEC.md"
SKIP = {"/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"}


def _walk(routes, prefix=""):
    for r in routes:
        inner = getattr(r, "original_router", None)
        sub = inner.routes if inner is not None else getattr(r, "routes", None)
        if sub is not None and not getattr(r, "methods", None) and getattr(r, "path", "") in ("", None):
            yield from _walk(sub, prefix)          # routers included at start-up appear as nested route lists
        else:
            yield prefix, r


def code_routes() -> set[str]:
    out = set()
    for prefix, r in _walk(server_app.app.routes):
        path = prefix + getattr(r, "path", "")
        methods = getattr(r, "methods", None) or ({"WEBSOCKET"} if "websocket" in type(r).__name__.lower() else set())
        if not path or path in SKIP or path.startswith(("/static", "/facepilot/")) or "{path" in path:
            continue
        for m in methods - {"HEAD", "OPTIONS"}:
            out.add(f"{m} {path}")
    return out


def spec_routes() -> set[str]:
    text = SPEC.read_text(encoding="utf-8")
    index = text[text.index("## 11. Route index"):]
    return set(re.findall(r"`((?:GET|POST|PUT|DELETE|WEBSOCKET) /[^`]*)`", index))


def test_every_route_is_documented_and_every_documented_route_exists():
    code, spec = code_routes(), spec_routes()
    assert not code - spec, f"routes missing from SPEC §11: {sorted(code - spec)}"
    assert not spec - code, f"SPEC §11 lists routes that don't exist: {sorted(spec - code)}"
