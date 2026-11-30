"""The real Ollama client, against a tiny fake Ollama server on localhost."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from unibridge.llm import Cache, LLMUnavailable, OllamaClient


class Fake(BaseHTTPRequestHandler):
    calls = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        body = json.dumps({"models": [{"name": "krikri:latest", "model": "krikri:latest"}]}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Fake.calls.append(req)
        out = {"message": {"role": "assistant", "content": "Απάντηση: " + req["messages"][1]["content"][:10]}}
        body = json.dumps(out).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(body)


@pytest.fixture
def server():
    srv = HTTPServer(("127.0.0.1", 0), Fake)
    t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


def test_chat_and_cache(server, tmp_path):
    Fake.calls.clear()
    c = OllamaClient(server, "krikri", cache=Cache(tmp_path / "c.sqlite"))
    assert c.available()
    a = c.chat("σύστημα", "Γεια σου κόσμε", as_json=True)
    b = c.chat("σύστημα", "Γεια σου κόσμε", as_json=True)
    assert a == b == "Απάντηση: Γεια σου κ"
    assert len(Fake.calls) == 1                         # second answer came from the cache
    assert Fake.calls[0]["format"] == "json" and Fake.calls[0]["stream"] is False


def test_missing_model_means_unavailable(server):
    assert not OllamaClient(server, "some-other-model").available()


def test_no_server():
    c = OllamaClient("http://127.0.0.1:9", "krikri", timeout=1)
    assert not c.available()
    with pytest.raises(LLMUnavailable):
        c.chat("s", "u")
