"""The Phase 6 latency tool, against a stand-in server that speaks /ws/live's protocol."""
import asyncio
import importlib.util
import json
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location(
    "live_latency", Path(__file__).resolve().parents[2] / "tools/eval/phase6/live_latency.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)


def test_percentile():
    assert L.pct([1, 2, 3, 4, 5], 0.5) == 3
    assert abs(L.pct(list(range(1, 101)), 0.95) - 95.05) < 1e-9


def test_latency_is_arrival_minus_reported_phrase_end():
    import websockets

    async def server(ws):
        await ws.send(json.dumps({"type": "status", "text": "ready", "saving": False}))
        got = 0
        async for msg in ws:
            got += len(msg)
            if got >= 2 * 16000 * 0.5 and got - len(msg) < 2 * 16000 * 0.5:  # after 0.5 s of audio
                seg = {"text": "γεια", "audio_end_s": 0.2, "plan_ms": 1.0}
                await ws.send(json.dumps({"type": "final", "segment": seg}))

    async def main():
        async with websockets.serve(server, "127.0.0.1", 0) as srv:
            port = srv.sockets[0].getsockname()[1]
            L_run = L.run(np.zeros(16000, dtype=np.float32), f"ws://127.0.0.1:{port}", "http://localhost")
            return await asyncio.wait_for(L_run, 30)

    L.IDLE = 1
    rows, _ = asyncio.run(main())
    assert len(rows) == 1
    assert 0.25 <= rows[0]["latency_s"] < 1.0   # final came ~0.5 s into the stream, phrase ended at 0.2 s
