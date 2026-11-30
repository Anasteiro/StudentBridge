"""LTI 1.3 tool: the official, future way in. eClass (or Moodle, Canvas...) launches StudentBridge for one student in
one course and signs a token that says who they are and which course they opened. No passwords, no API keys.

NOT needed to use StudentBridge today. It needs the institution to register StudentBridge once (Platform
administration -> External tools in Open eClass). Until then it is tested against tools/mock_lti_platform.py.

Flow (IMS LTI 1.3 / OIDC third-party initiated login):
  1. platform  -> GET/POST /lti/login   (iss, login_hint, target_link_uri, lti_message_hint, client_id)
  2. tool      -> redirect to the platform's auth URL with state + nonce (both one-time, remembered here)
  3. platform  -> POST /lti/launch      (id_token = JWT signed by the platform, state)
  4. tool checks: signature (platform key), iss, aud/azp, exp/iat, nonce (one-time), state, deployment, message type,
     LTI version; then maps the course into the library and opens it.

Platforms are listed in server/data/lti_platforms.json:
  [{"name": "eClass ΕΚΠΑ", "issuer": "https://eclass.uoa.gr", "client_id": "...", "deployment_ids": ["1"],
    "auth_login_url": "https://eclass.uoa.gr/.../auth", "jwks_url": "https://eclass.uoa.gr/.../jwks"}]
  ("public_key_pem" may replace "jwks_url".)
"""
from __future__ import annotations

import json
import secrets
import threading
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlencode, urlparse

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

try:
    import jwt
    from jwt import PyJWKClient
    AVAILABLE = True
except ImportError:          # LTI is optional; everything else works without PyJWT
    jwt = None
    PyJWKClient = None
    AVAILABLE = False

LTI = "https://purl.imsglobal.org/spec/lti/claim/"
STATE_TTL = 600


class LtiError(Exception):
    pass


class LtiTool:
    def __init__(self, platforms_file: Path, library, tool_url: str = ""):
        self.file = Path(platforms_file)
        self.library = library
        self.tool_url = tool_url.rstrip("/")
        self._states: dict[str, dict] = {}
        self._nonces: dict[str, float] = {}
        self._jwks: dict[str, object] = {}
        self._lock = threading.Lock()
        self.sessions: dict[str, dict] = {}

    def platforms(self) -> list[dict]:
        try:
            data = json.loads(self.file.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, ValueError):
            return []

    def platform(self, issuer: str, client_id: str = "") -> dict:
        for p in self.platforms():
            if p.get("issuer") == issuer and (not client_id or p.get("client_id") == client_id):
                return p
        raise LtiError("Άγνωστη πλατφόρμα LTI (δεν έχει καταχωριστεί σε αυτό το StudentBridge).")

    # ---- step 1-2 ----
    def login(self, params: dict, base_url: str) -> tuple[str, str]:
        iss, hint = params.get("iss", ""), params.get("login_hint", "")
        if not iss or not hint:
            raise LtiError("Λείπουν στοιχεία σύνδεσης LTI (iss, login_hint).")
        p = self.platform(iss, params.get("client_id", ""))
        state, nonce = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
        now = time.time()
        with self._lock:
            self._states = {k: v for k, v in self._states.items() if v["exp"] > now}
            self._states[state] = {"exp": now + STATE_TTL, "nonce": nonce, "iss": iss, "client_id": p["client_id"]}
        q = {"scope": "openid", "response_type": "id_token", "response_mode": "form_post", "prompt": "none",
             "client_id": p["client_id"], "redirect_uri": (self.tool_url or base_url.rstrip("/")) + "/lti/launch",
             "login_hint": hint, "state": state, "nonce": nonce}
        if params.get("lti_message_hint"):
            q["lti_message_hint"] = params["lti_message_hint"]
        return p["auth_login_url"] + ("&" if "?" in p["auth_login_url"] else "?") + urlencode(q), state

    def _key(self, p: dict, token: str):
        if p.get("public_key_pem"):
            return p["public_key_pem"]
        url = p.get("jwks_url", "")
        if not url:
            raise LtiError("Δεν έχει οριστεί κλειδί για την πλατφόρμα.")
        with self._lock:
            client = self._jwks.get(url) or PyJWKClient(url, cache_keys=True)
            self._jwks[url] = client
        return client.get_signing_key_from_jwt(token).key

    # ---- step 3-4 ----
    def launch(self, id_token: str, state: str, cookie_state: str) -> dict:
        if not AVAILABLE:
            raise LtiError("Η υποστήριξη LTI χρειάζεται το πακέτο PyJWT.")
        if not state or not secrets.compare_digest(state, cookie_state or ""):
            raise LtiError("Η σύνδεση LTI δεν ξεκίνησε από αυτόν τον browser (state).")
        with self._lock:
            st = self._states.pop(state, None)
        if not st or st["exp"] < time.time():
            raise LtiError("Η σύνδεση LTI έληξε. Άνοιξέ το ξανά από το μάθημα.")
        p = self.platform(st["iss"], st["client_id"])
        try:
            claims = jwt.decode(id_token, self._key(p, id_token), algorithms=["RS256"], audience=p["client_id"],
                                issuer=p["issuer"], leeway=30, options={"require": ["exp", "iat", "iss", "aud", "sub"]})
        except jwt.PyJWTError as e:
            raise LtiError(f"Μη έγκυρο token LTI ({e.__class__.__name__}).") from None
        aud = claims["aud"]
        if isinstance(aud, list) and len(aud) > 1 and claims.get("azp") != p["client_id"]:
            raise LtiError("Μη έγκυρο token LTI (azp).")
        if claims.get("nonce") != st["nonce"]:
            raise LtiError("Μη έγκυρο token LTI (nonce).")
        with self._lock:
            if claims["nonce"] in self._nonces:
                raise LtiError("Το token LTI έχει ήδη χρησιμοποιηθεί.")
            now = time.time()
            self._nonces = {k: v for k, v in self._nonces.items() if v > now}
            self._nonces[claims["nonce"]] = claims["exp"] + 60
        if claims.get(LTI + "version") != "1.3.0":
            raise LtiError("Υποστηρίζεται μόνο LTI 1.3.")
        if claims.get(LTI + "message_type") != "LtiResourceLinkRequest":
            raise LtiError("Μη υποστηριζόμενο μήνυμα LTI.")
        dep = claims.get(LTI + "deployment_id", "")
        if dep not in (p.get("deployment_ids") or [dep]):
            raise LtiError("Άγνωστο deployment LTI.")
        ctx = claims.get(LTI + "context") or {}
        if not ctx.get("id"):
            raise LtiError("Το LTI δεν έστειλε μάθημα (context).")
        roles = claims.get(LTI + "roles") or []
        inst = urlparse(p["issuer"]).netloc or p["issuer"]
        cid = self.library.map_course("lti", inst, str(ctx["id"])[:80],
                                      str(ctx.get("title") or ctx.get("label") or ctx["id"])[:300])
        sid = secrets.token_urlsafe(24)
        user = {"sub": claims["sub"], "name": claims.get("name", ""), "platform": p.get("name", inst),
                "course": cid, "roles": [r.rsplit("#", 1)[-1] for r in roles],
                "resource": (claims.get(LTI + "resource_link") or {}).get("title", ""), "at": time.time()}
        with self._lock:
            self.sessions[sid] = user
        return {"session": sid, **user}


def build_router(tool: LtiTool) -> APIRouter:
    r = APIRouter()

    def fail(msg: str, code: int = 400) -> HTMLResponse:
        return HTMLResponse(f"<!doctype html><meta charset='utf-8'><title>StudentBridge LTI</title>"
                            f"<p style='font:16px system-ui;margin:2rem'>{msg}</p>", status_code=code)

    async def login(request: Request):
        params = dict(request.query_params)
        if request.method == "POST":
            params.update({k: str(v) for k, v in (await request.form()).items()})
        try:
            url, state = tool.login(params, str(request.base_url))
        except LtiError as e:
            return fail(str(e))
        resp = RedirectResponse(url, status_code=302)
        # SameSite=None so the cookie survives the platform's cross-site form_post back to us (needs HTTPS in production)
        resp.set_cookie("sb_lti_state", state, max_age=STATE_TTL, httponly=True,
                        secure=request.url.scheme == "https", samesite="none" if request.url.scheme == "https" else "lax")
        return resp

    r.add_api_route("/lti/login", login, methods=["GET", "POST"])

    @r.post("/lti/launch")
    async def launch(request: Request):
        form = await request.form()
        try:
            out = tool.launch(str(form.get("id_token", "")), str(form.get("state", "")),
                              request.cookies.get("sb_lti_state", ""))
        except LtiError as e:
            return fail(str(e), 401)
        resp = RedirectResponse(f"/library?course={out['course']}&from=lti", status_code=303)
        resp.delete_cookie("sb_lti_state")
        resp.set_cookie("sb_session", out["session"], httponly=True, samesite="lax",
                        secure=request.url.scheme == "https", max_age=8 * 3600)
        return resp

    @r.get("/lti/status")
    def status():
        return JSONResponse({"available": AVAILABLE, "platforms": [p.get("name", p.get("issuer"))
                                                                   for p in tool.platforms()]})

    @r.get("/api/me")
    def me(request: Request):
        u = tool.sessions.get(request.cookies.get("sb_session", ""))
        return {"lti": bool(u), **({k: u[k] for k in ("name", "platform", "course", "roles", "resource")} if u else {})}

    return r
