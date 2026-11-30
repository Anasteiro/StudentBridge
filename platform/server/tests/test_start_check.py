"""start.bat / start.command helper: waits for the platform, explains in Greek what is missing, never hangs."""
import socket
import time

import start_check   # platform/tools is on sys.path (conftest)


def closed_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def test_platform_down_is_explained_and_bounded(monkeypatch):
    monkeypatch.setattr(start_check, "PLATFORM", f"http://127.0.0.1:{closed_port()}")
    t = time.time()
    ok, lines = start_check.report(timeout=1.5)
    assert ok is False and "δεν ξεκίνησε" in lines[0] and time.time() - t < 6
