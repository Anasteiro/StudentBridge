"""A fake LTI 1.3 platform (stands in for Open eClass's "External tools"), to test StudentBridge's LTI tool.

    python tools/mock_lti_platform.py   -> http://127.0.0.1:8400/start  (launches StudentBridge on :8100)

It writes server/data/lti_platforms.json for itself if missing. Used by the automated tests too (MockPlatform).
"""
from __future__ import annotations

import json
import time
import uuid
from html import escape
from pathlib import Path

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

LTI = "https://purl.imsglobal.org/spec/lti/claim/"


class MockPlatform:
    def __init__(self, issuer="https://eclass.mock", client_id="studentbridge-tool", deployment="1"):
        self.issuer, self.client_id, self.deployment = issuer, client_id, deployment
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.kid = uuid.uuid4().hex[:8]

    @property
    def public_pem(self) -> str:
        return self.key.public_key().public_bytes(serialization.Encoding.PEM,
                                                  serialization.PublicFormat.SubjectPublicKeyInfo).decode()

    def jwks(self) -> dict:
        jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key()))
        return {"keys": [jwk | {"kid": self.kid, "alg": "RS256", "use": "sig"}]}

    def registration(self, auth_url="https://eclass.mock/auth", jwks_url="") -> dict:
        r = {"name": "Mock eClass", "issuer": self.issuer, "client_id": self.client_id,
             "deployment_ids": [self.deployment], "auth_login_url": auth_url}
        return r | ({"jwks_url": jwks_url} if jwks_url else {"public_key_pem": self.public_pem})

    def id_token(self, nonce, course=("DI123", "Θεωρία Γράφων"), sub="student-42", name="Φοιτητής Δοκιμής",
                 **override) -> str:
        now = int(time.time())
        claims = {
            "iss": self.issuer, "aud": self.client_id, "sub": sub, "name": name, "iat": now, "exp": now + 300,
            "nonce": nonce,
            LTI + "version": "1.3.0", LTI + "message_type": "LtiResourceLinkRequest",
            LTI + "deployment_id": self.deployment,
            LTI + "target_link_uri": "http://127.0.0.1:8100/library",
            LTI + "resource_link": {"id": "rl-1", "title": "StudentBridge"},
            LTI + "context": {"id": course[0], "label": course[0], "title": course[1]},
            LTI + "roles": ["http://purl.imsglobal.org/vocab/lis/v2/membership#Learner"],
        }
        claims.update(override)
        return jwt.encode(claims, self.key, algorithm="RS256", headers={"kid": self.kid})


def app(tool="http://127.0.0.1:8100", port=8400):
    from fastapi import FastAPI, Request
    from fastapi.responses import HTMLResponse, RedirectResponse
    plat = MockPlatform(issuer=f"http://127.0.0.1:{port}")
    reg = Path(__file__).resolve().parents[1] / "server" / "data" / "lti_platforms.json"
    reg.parent.mkdir(parents=True, exist_ok=True)
    reg.write_text(json.dumps([plat.registration(f"http://127.0.0.1:{port}/auth", f"http://127.0.0.1:{port}/jwks")],
                              ensure_ascii=False, indent=1), encoding="utf-8")
    a = FastAPI()

    @a.get("/start")
    def start():
        return RedirectResponse(f"{tool}/lti/login?iss={plat.issuer}&login_hint=student-42&client_id={plat.client_id}"
                                f"&target_link_uri={tool}/library")

    @a.get("/jwks")
    def jwks():
        return plat.jwks()

    @a.get("/auth")
    def auth(request: Request):
        q = request.query_params
        tok = plat.id_token(q["nonce"])
        return HTMLResponse(f"""<!doctype html><meta charset=utf-8><body onload="document.forms[0].submit()">
<form method=post action="{escape(q['redirect_uri'])}"><input type=hidden name=id_token value="{tok}">
<input type=hidden name=state value="{escape(q['state'])}"><noscript><button>Συνέχεια</button></noscript></form>""")

    return a


if __name__ == "__main__":
    import uvicorn
    print("Mock LTI platform: open http://127.0.0.1:8400/start (StudentBridge must run on :8100, restart it once)")
    uvicorn.run(app(), host="127.0.0.1", port=8400, log_level="warning")
