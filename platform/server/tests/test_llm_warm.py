"""The local model is loaded at start with the SAME context size and keep-alive as every chat call (a different
num_ctx makes Ollama reload the model on the first real request, which is exactly the cold start we avoid)."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from unibridge.llm import OllamaClient


def fake_ollama():
    seen = []

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, obj):
            body = json.dumps(obj).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self._send({"models": [{"name": "krikri:latest", "model": "krikri:latest"}]})

        def do_POST(self):
            seen.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
            self._send({"message": {"content": "εντάξει"}, "done": True})

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, seen


def test_warm_loads_with_the_chat_settings():
    srv, seen = fake_ollama()
    try:
        c = OllamaClient(f"http://127.0.0.1:{srv.server_port}", "krikri")
        assert c.warm() is not None
        c.chat("σύστημα", "γεια")
        (wpath, warm), (cpath, chat) = seen
        assert wpath == "/api/generate" and cpath == "/api/chat"
        assert warm["options"]["num_ctx"] == chat["options"]["num_ctx"] == OllamaClient.NUM_CTX
        assert warm["keep_alive"] == chat["keep_alive"]
        assert warm["prompt"] == ""                     # loads only, generates nothing
    finally:
        srv.shutdown()


def test_warm_without_ollama_is_quiet():
    assert OllamaClient("http://127.0.0.1:9", "krikri").warm() is None
