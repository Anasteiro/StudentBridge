"""The WiLoR service and the main app's proxy, end to end, with a stand-in for the network itself
(the real model needs a graphics card and a 2.6 GB download; wilor_setup.bat runs the real self-test)."""
import json
import os
import sys
import threading
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest

cv2 = pytest.importorskip("cv2", reason="OpenCV is only installed with the optional WiLoR hand model (wilor_setup)")
import numpy as np
import requests
from fastapi import FastAPI
from fastapi.testclient import TestClient

import wilor
import wilor_service as ws


class _T:                                  # the few tensor methods the service uses
    def __init__(self, a): self.a = np.asarray(a, dtype=np.float32)
    def cpu(self): return self
    def numpy(self): return self.a


class _Boxes:
    def __init__(self, rows):
        self.xyxy, self.cls, self.conf = _T([r[:4] for r in rows]), _T([r[4] for r in rows]), _T([r[5] for r in rows])
    def __len__(self): return len(self.xyxy.a)


class FakePipe:
    """Detector finds one hand and calls it RIGHT; the 'network' returns a flat hand 2 m away, and records
    which side it was asked to reconstruct."""
    def __init__(self): self.asked = None
    def hand_detector(self, img, conf=0.3, verbose=False):
        return [type("R", (), {"boxes": _Boxes([[100, 100, 200, 200, 1.0, 0.9]])})()]
    def predict_with_bboxes(self, img, boxes, is_rights):
        self.asked = list(is_rights)
        kp = np.zeros((1, 21, 3), np.float32)
        kp[0, :, 1] = -np.linspace(0, 0.18, 21)
        return [{"wilor_preds": {"pred_keypoints_3d": kp, "pred_cam_t_full": np.array([[0.0, 0.0, 2.0]]),
                                 "scaled_focal_length": 1000.0}} for _ in is_rights]


def _serve():
    eng = ws.Engine()
    eng.pipe, eng.state, eng.device = FakePipe(), "ready", "test"
    srv = ThreadingHTTPServer(("127.0.0.1", 0), ws.make_handler(eng))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return eng, srv


def _jpeg():
    ok, buf = cv2.imencode(".jpg", np.full((480, 640, 3), 120, np.uint8))
    return buf.tobytes()


def test_service_predicts_and_the_hint_decides_the_side():
    eng, srv = _serve()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        assert requests.get(url + "/health", timeout=5).json()["state"] == "ready"
        r = requests.post(url + "/predict", data=_jpeg(), timeout=10).json()
        assert len(r["hands"]) == 1 and r["hands"][0]["right"] == 1 and len(r["hands"][0]["lm"]) == 21
        assert abs(r["hands"][0]["lm"][0][0] - 0.5) < 1e-3                 # wrist projected to the picture centre
        hints = json.dumps([{"box": [110, 110, 190, 190], "right": 0, "score": 0.9}])
        r = requests.post(url + "/predict", params={"hints": hints}, data=_jpeg(), timeout=10).json()
        assert r["hands"][0]["right"] == 0 and r["hands"][0]["hinted"] and eng.pipe.asked == [0.0]
        assert requests.post(url + "/predict", data=b"not a jpeg", timeout=10).status_code == 400
    finally:
        srv.shutdown()


def test_main_app_proxy_and_states(monkeypatch, tmp_path):
    eng, srv = _serve()
    app = FastAPI()
    app.include_router(wilor.router)
    c = TestClient(app)
    try:
        monkeypatch.setattr(wilor, "VENV", tmp_path / "nope")
        assert c.get("/api/wilor/status").json()["state"] == "not_installed"
        monkeypatch.setattr(wilor, "installed", lambda: True)
        monkeypatch.setattr(wilor, "URL", f"http://127.0.0.1:{srv.server_address[1]}")
        assert c.get("/api/wilor/status").json()["state"] == "ready"
        r = c.post("/api/wilor/predict", content=_jpeg())
        assert r.status_code == 200 and len(r.json()["hands"]) == 1
        assert c.post("/api/wilor/predict", content=b"").status_code == 400
        monkeypatch.setattr(wilor, "URL", "http://127.0.0.1:9")          # nothing listens there
        assert c.post("/api/wilor/predict", content=_jpeg()).status_code == 503
        assert c.get("/api/wilor/status").json()["state"] == "stopped"
    finally:
        srv.shutdown()


def test_hints_parser_ignores_rubbish():
    assert ws.parse_hints("not json") == []
    assert ws.parse_hints('[{"box":[1,2,3]}]') == []
    assert ws.parse_hints('[{"box":[5,5,1,9],"right":1}]') == []        # empty box
    assert ws.parse_hints('[{"box":[1,2,30,40],"right":1,"score":0.7}]') == [{"box": [1.0, 2.0, 30.0, 40.0], "right": 1, "score": 0.7}]
