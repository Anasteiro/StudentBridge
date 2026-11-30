"""Pre-warm the demo: adapt a lesson's own slide decks once in the profiles you will show, so on stage ClearNotes
answers from the local cache instead of running the model for minutes (a whole 87-page deck takes > 10 min the
first time on the demo PC, MEASUREMENTS.md). Also opens the lesson once (notes cache, fresh video address).
127.0.0.1 only; needs the platform running and Ollama for the AI profiles.

    python platform/tools/prewarm_demo.py --lesson 3d5f616fa174 --profiles dyslexia,adhd
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
import uuid

BASE = "http://127.0.0.1:8100"
H = {"Origin": BASE}
_open = urllib.request.build_opener(urllib.request.ProxyHandler({})).open


def get(path: str, timeout: float = 120):
    return json.loads(_open(urllib.request.Request(BASE + path, headers=H), timeout=timeout).read())


def start_job(resource: str, profile: str) -> str:
    b = uuid.uuid4().hex
    body = f"--{b}\r\nContent-Disposition: form-data; name=\"profile\"\r\n\r\n{profile}\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(f"{BASE}/api/library/resources/{resource}/open", data=body,
                                 headers={**H, "Content-Type": f"multipart/form-data; boundary={b}"})
    return json.loads(_open(req, timeout=60).read())["id"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lesson", required=True)
    ap.add_argument("--profiles", default="dyslexia,adhd")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    c = get(f"/api/lessons/{a.lesson}/content")
    decks = [m for m in c["materials"] if m.get("primary")] or c["materials"][:1]
    print(f"lesson opened: {len(c['blocks'])} blocks, video {'ok' if (c['lesson'].get('video') or {}).get('src') else 'none'}")
    for m in decks:
        for p in a.profiles.split(","):
            t0, jid = time.time(), start_job(m["id"], p)
            while True:
                s = get(f"/api/jobs/{jid}")
                if s["state"] in ("done", "error", "cancelled"):
                    break
                time.sleep(3)
            print(f"{m['title']} · {p}: {s['state']} in {time.time() - t0:.0f} s")
    print("Pre-warmed. Opening the same files with the same profiles is now instant (local cache).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
