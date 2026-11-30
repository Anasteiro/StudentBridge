"""Phone as a camera.

The PC page shows a QR code; the phone opens https://<PC address>:8443/phone?room=<token>,
films with its camera and streams the video to the PC page over WebRTC. This module provides:

  * a self-signed HTTPS certificate (phones only allow the camera on https pages),
  * an HTTPS server on the local network (port 8443),
  * pairing "rooms": a tiny message box the two pages use to set up the WebRTC connection,
  * LanLockdown: from the network, ONLY the phone page and its own pairing room are reachable.
    Everything else (transcription, YouTube, saving poses...) answers 403 to other devices.
"""
import io
import ipaddress
import json
import re
import secrets
import socket
import threading
import time
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

ROOT = Path(__file__).resolve().parent
CERT_DIR = ROOT / "certs"
STATE = {"enabled": False, "port": 8443, "ips": [], "error": "Phone camera server not started."}

ROOM_TTL = 3 * 3600
MAX_ROOMS = 8
MAX_MESSAGES = 600
MAX_MESSAGE_BYTES = 64 * 1024
_rooms = {}
_lock = threading.Lock()


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ---------------------------------------------------------------- network + certificate
def lan_ips():
    """Private IPv4 addresses of this PC, the one used for Wi-Fi/LAN traffic first."""
    found = []

    def add(ip):
        try:
            a = ipaddress.ip_address(ip)
        except ValueError:
            return
        if a.is_private and not a.is_loopback and not a.is_link_local and ip not in found:
            found.append(ip)

    for target in ("8.8.8.8", "192.168.1.1", "192.168.43.1", "10.0.0.1"):  # no data is sent
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect((target, 80))
            add(s.getsockname()[0])
        except OSError:
            pass
        finally:
            s.close()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            add(info[4][0])
    except OSError:
        pass
    return found


def ensure_cert(ips):
    """Creates (or reuses) a self-signed certificate valid for localhost and these addresses.

    Made on this PC on first use and whenever its network addresses change; never shipped."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
    import datetime

    CERT_DIR.mkdir(exist_ok=True)
    crt, key, meta = CERT_DIR / "server.crt", CERT_DIR / "server.key", CERT_DIR / "addresses.txt"
    want = " ".join(sorted(ips))
    if crt.exists() and key.exists() and meta.exists() and meta.read_text() == want:
        return crt, key
    k = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "SignBridge local")])
    san = [x509.DNSName("localhost"), x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]
    san += [x509.IPAddress(ipaddress.ip_address(ip)) for ip in ips]
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name).issuer_name(name).public_key(k.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=397))
        .add_extension(x509.SubjectAlternativeName(san), critical=False)
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
        .sign(k, hashes.SHA256())
    )
    # The private key never leaves this PC (pack.py refuses to ship it) and only this user may read it.
    key.unlink(missing_ok=True)
    key.touch(mode=0o600)
    key.write_bytes(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                    serialization.NoEncryption()))
    crt.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    meta.write_text(want)
    log("Created a certificate for the phone page (" + (", ".join(ips) or "no network found") + ").")
    return crt, key


def port_free(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("0.0.0.0", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def start_https(app, port=8443):
    """Starts the HTTPS server for phones in a background thread. Never raises: on a problem
    the reason is kept in STATE['error'] and shown on the PC page."""
    STATE.update(enabled=False, port=port)
    try:
        import segno  # noqa: F401  (QR codes)
        import uvicorn
        ips = lan_ips()
        STATE["ips"] = ips
        if not ips:
            raise RuntimeError("No local network found: connect the PC to Wi-Fi or a phone hotspot, then restart.")
        if not port_free(port):
            raise RuntimeError(f"Port {port} is already in use (is SignBridge running twice?).")
        crt, key = ensure_cert(ips)
        config = uvicorn.Config(app, host="0.0.0.0", port=port, ssl_certfile=str(crt), ssl_keyfile=str(key),
                                log_level="warning")
        threading.Thread(target=uvicorn.Server(config).run, daemon=True, name="https").start()
        STATE.update(enabled=True, error=None)
        log(f"Phone camera ready: https://{ips[0]}:{port}/phone  (open it from the pages' 'phone camera' button)")
    except ImportError as e:
        STATE["error"] = f"Missing package ({e.name}). Run setup.bat again, then restart start.bat."
        log("Phone camera disabled: " + STATE["error"])
    except Exception as e:
        STATE["error"] = f"{type(e).__name__}: {e}"
        log("Phone camera disabled: " + STATE["error"])
    return STATE["enabled"]


# ---------------------------------------------------------------- who may reach what
def is_local(host):
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


LAN_ALLOWED = re.compile(r"^/(phone|favicon\.ico)$|^/api/signal/[\w\-]{8,40}/(phone|pc)$")


class LanLockdown:
    """Pure ASGI middleware. Requests from this PC pass untouched. Requests from other devices
    on the network may only use the phone page and its pairing room; the rest gets 403."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] in ("http", "websocket"):
            host = (scope.get("client") or ("", 0))[0]
            if not is_local(host):
                allowed = scope["type"] == "http" and scope["method"] in ("GET", "POST") \
                    and LAN_ALLOWED.match(scope["path"])
                if not allowed:
                    if scope["type"] == "http":
                        body = b"Forbidden: from the network only the phone camera page is available."
                        await send({"type": "http.response.start", "status": 403,
                                    "headers": [(b"content-type", b"text/plain"), (b"content-length", str(len(body)).encode())]})
                        await send({"type": "http.response.body", "body": body})
                    else:
                        await send({"type": "websocket.close", "code": 1008})
                    return
        await self.app(scope, receive, send)


# ---------------------------------------------------------------- pairing rooms
def _purge():
    now = time.time()
    for r in [r for r, v in _rooms.items() if now - v["created"] > ROOM_TTL]:
        _rooms.pop(r, None)


def _room(room):
    r = _rooms.get(room)
    if not r:
        raise HTTPException(404, "Unknown pairing code: scan the QR code on the PC again.")
    return r


router = APIRouter()


@router.get("/api/lan")
def lan_info():
    return {"enabled": STATE["enabled"], "error": STATE["error"], "ips": STATE["ips"], "port": STATE["port"]}


@router.post("/api/signal/new")
def new_room():
    if not STATE["enabled"]:
        raise HTTPException(503, STATE["error"])
    with _lock:
        _purge()
        if len(_rooms) >= MAX_ROOMS:
            _rooms.pop(min(_rooms, key=lambda k: _rooms[k]["created"]))
        room = secrets.token_urlsafe(9)
        _rooms[room] = {"created": time.time(), "phone": [], "pc": []}
    urls = [f"https://{ip}:{STATE['port']}/phone?room={room}" for ip in STATE["ips"]]
    return {"room": room, "url": urls[0], "urls": urls}


@router.post("/api/signal/{room}/{to}")
async def post_signal(room: str, to: str, request: Request):
    if to not in ("phone", "pc"):
        raise HTTPException(404)
    raw = await request.body()
    if len(raw) > MAX_MESSAGE_BYTES:
        raise HTTPException(413, "Message too large.")
    try:
        msg = json.loads(raw)
    except ValueError:
        raise HTTPException(400, "Invalid JSON.")
    with _lock:
        r = _room(room)
        box = r[to]
        if len(box) >= MAX_MESSAGES:
            n = len(box) // 2  # drop the oldest half; readers' indexes stay valid via the counter
            del box[:n]
            r[to + "_dropped"] = r.get(to + "_dropped", 0) + n
        box.append(msg)
    return {"ok": True}


@router.get("/api/signal/{room}/{me}")
def get_signal(room: str, me: str, since: int = 0):
    if me not in ("phone", "pc"):
        raise HTTPException(404)
    with _lock:
        r = _room(room)
        dropped = r.get(me + "_dropped", 0)
        start = max(0, since - dropped)
        return {"messages": r[me][start:], "next": dropped + len(r[me])}


@router.get("/api/qr.svg")
def qr_svg(text: str):
    import segno
    buf = io.BytesIO()
    segno.make(text, error="m").save(buf, kind="svg", scale=6, border=2, dark="#000", light="#fff", xmldecl=False)
    return Response(buf.getvalue(), media_type="image/svg+xml")
