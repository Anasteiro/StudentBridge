"""WiLoR 3D-hand service. Runs in its OWN Python environment (.venv-wilor, made by wilor_setup.bat) because it
needs PyTorch and friends, which the main app does not. The main app starts it when the feeder asks for it and
talks to it over localhost only:

    GET  /health                      -> {"state": "loading" | "ready" | "failed", "device": ..., "error": ...}
    POST /predict?hints=<json>        body = one JPEG picture
                                      -> {"hands": [{"right": 0/1, "conf": .., "hinted": bool, "lm": [[x,y,z] x21]}], "ms": ..}

Nothing leaves this computer. Models: WiLoR (CC-BY-NC-ND, non-commercial) and MANO (its own research licence).
Run by hand to check an installation:   .venv-wilor\\Scripts\\python wilor_service.py --selftest
"""
import argparse
import json
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np

import wilor_core as wc

ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models" / "wilor"
PORT = 8011


def hands_from_outputs(dets, outs, w, h):
    """Pipeline results -> the JSON the browser gets. dets carry our side/conf/hinted; outs carry WiLoR's numbers."""
    hands = []
    for d, o in zip(dets, outs):
        p = o.get("wilor_preds") or {}
        try:
            lm = wc.landmarks(np.asarray(p["pred_keypoints_3d"])[0], np.asarray(p["pred_cam_t_full"])[0],
                              float(p["scaled_focal_length"]), w, h)
        except Exception:
            lm = None
        if not wc.hand_ok(lm):
            continue
        hands.append({"right": int(bool(d["right"])), "conf": round(float(d.get("conf", 0.0)), 3),
                      "hinted": bool(d.get("hinted")), "lm": lm})
    return hands


class Engine:
    def __init__(self):
        self.state, self.error, self.device, self.dtype = "loading", None, "?", "?"
        self.pipe = None
        self.lock = threading.Lock()
        self.ms = 0.0

    def load(self):
        try:
            import torch
            # Checkpoints saved on a graphics card must also open on machines without one (and newer PyTorch
            # refuses full checkpoints unless told otherwise). The files are the ones wilor_setup downloaded.
            _load = torch.load

            def load_anywhere(*a, **k):
                k.setdefault("map_location", "cpu")
                k.setdefault("weights_only", False)
                return _load(*a, **k)
            torch.load = load_anywhere
            from wilor_mini.pipelines.wilor_hand_pose3d_estimation_pipeline import WiLorHandPose3dEstimationPipeline
            if torch.cuda.is_available():
                dev, dtype = torch.device("cuda"), torch.float16
                self.device = f"GPU ({torch.cuda.get_device_name(0)})"
            elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
                dev, dtype = torch.device("mps"), torch.float32
                self.device = "GPU (Apple)"
            else:
                dev, dtype = torch.device("cpu"), torch.float32
                self.device = "CPU (slow)"
            self.dtype = str(dtype).replace("torch.", "")
            MODEL_DIR.mkdir(parents=True, exist_ok=True)
            print(f"  [WiLoR] loading on {self.device}… (the first time it downloads about 2.6 GB)", flush=True)
            self.pipe = WiLorHandPose3dEstimationPipeline(device=dev, dtype=dtype, verbose=False,
                                                          wilor_pretrained_dir=str(MODEL_DIR))
            self.predict(np.full((256, 256, 3), 127, np.uint8), [{"box": [64, 64, 192, 192], "right": 1, "score": 1.0}])  # warm-up
            self.state = "ready"
            print(f"  [WiLoR] ready on {self.device}.", flush=True)
        except Exception as e:
            self.state, self.error = "failed", f"{type(e).__name__}: {e}"
            traceback.print_exc()
            print(f"  [WiLoR] could not start: {self.error}", flush=True)

    def detect(self, img):
        res = self.pipe.hand_detector(img, conf=0.3, verbose=False)[0]
        b = res.boxes
        if b is None or len(b) == 0:
            return []
        xyxy, cls, conf = b.xyxy.cpu().numpy(), b.cls.cpu().numpy(), b.conf.cpu().numpy()
        return [{"box": [float(v) for v in xyxy[i]], "right": int(round(float(cls[i]))), "conf": float(conf[i])}
                for i in range(len(xyxy))]

    def predict(self, img, hints):
        """img: HxWx3 uint8, BGR (as OpenCV decodes it; the network flips the channels itself)."""
        h, w = img.shape[:2]
        with self.lock:
            t0 = time.time()
            dets = wc.apply_hints(self.detect(img), hints or [], w, h)
            hands = []
            if dets:
                boxes = np.array([d["box"] for d in dets], dtype=np.float32)
                outs = self.pipe.predict_with_bboxes(img, boxes, [float(d["right"]) for d in dets])
                hands = hands_from_outputs(dets, outs, w, h)
            ms = (time.time() - t0) * 1000
            self.ms = ms if not self.ms else self.ms * 0.9 + ms * 0.1
        return {"hands": hands, "ms": round(ms, 1), "w": w, "h": h}


def parse_hints(raw):
    """Hints arrive as JSON in the query string; anything malformed is simply ignored."""
    try:
        out = []
        for hn in json.loads(raw) if raw else []:
            box = [float(v) for v in hn["box"]][:4]
            if len(box) == 4 and all(np.isfinite(box)) and box[2] > box[0] and box[3] > box[1]:
                out.append({"box": box, "right": 1 if hn.get("right") else 0, "score": float(hn.get("score", 0))})
        return out[:4]
    except Exception:
        return []


def make_handler(engine):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_):
            pass

        def send_json(self, code, obj):
            body = json.dumps(obj, separators=(",", ":")).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if urlparse(self.path).path == "/health":
                return self.send_json(200, {"state": engine.state, "error": engine.error, "device": engine.device,
                                            "dtype": engine.dtype, "ms": round(engine.ms, 1)})
            self.send_json(404, {"detail": "not found"})

        def do_POST(self):
            u = urlparse(self.path)
            n = int(self.headers.get("Content-Length") or 0)
            data = self.rfile.read(n) if 0 < n <= 20_000_000 else b""
            if u.path != "/predict":
                return self.send_json(404, {"detail": "not found"})
            if engine.state != "ready":
                return self.send_json(503, {"detail": f"WiLoR is {engine.state}", "error": engine.error})
            try:
                import cv2
                img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
                if img is None:
                    return self.send_json(400, {"detail": "not a picture"})
                hints = parse_hints((parse_qs(u.query).get("hints") or [""])[0])
                self.send_json(200, engine.predict(img, hints))
            except Exception as e:
                traceback.print_exc()
                self.send_json(500, {"detail": f"{type(e).__name__}: {e}"})
    return Handler


def selftest():
    eng = Engine()
    eng.load()
    if eng.state != "ready":
        print(f"\nSELFTEST FAILED: {eng.error}")
        return 1
    img = np.full((480, 640, 3), 127, np.uint8)
    hint = [{"box": [250, 170, 390, 310], "right": 1, "score": 1.0}]
    times = []
    for _ in range(5):
        t0 = time.time()
        r = eng.predict(img, hint)
        times.append((time.time() - t0) * 1000)
    print(f"\nSELFTEST OK - device: {eng.device}, precision: {eng.dtype}, one picture: {min(times):.0f} ms, "
          f"hands returned on a blank test picture: {len(r['hands'])} (any number is fine here)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    eng = Engine()
    threading.Thread(target=eng.load, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(eng))  # this computer only
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
