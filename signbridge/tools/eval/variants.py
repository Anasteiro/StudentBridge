"""Make changed copies of a subset's videos for the stability test (mirrored, or recompressed), and a subset file
that points at them with the SAME item ids, so stability.py can compare the runs frame by frame.

    python tools/eval/variants.py eval_runs/subset_certh_v1.json --kind flip
    python tools/eval/variants.py eval_runs/subset_certh_v1.json --kind crf35

Reads each video exactly as the feeder prepares it (run.prepare), writes the copies under
eval_runs/variants/<subset>_<kind>/ and the new subset as eval_runs/subset_<...>_<kind>.json. Originals untouched.
"""
import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "server"))


def encode(frames, out: Path, fps: float, crf: str):
    import av
    tmp = out.with_suffix(".part.mp4")
    with av.open(str(tmp), "w", format="mp4") as c:
        st = None
        for n, img in enumerate(frames):
            if st is None:
                h, w = img.shape[:2]
                st = c.add_stream("libx264", rate=round(fps))
                st.options = {"crf": crf, "preset": "veryfast"}
                st.width, st.height, st.pix_fmt = w - w % 2, h - h % 2, "yuv420p"
            fr = av.VideoFrame.from_ndarray(img[: st.height, : st.width], format="bgr24").reformat(format="yuv420p")
            fr.pts, fr.time_base = n, Fraction(1, round(fps))
            for pkt in st.encode(fr):
                c.mux(pkt)
        for pkt in st.encode():
            c.mux(pkt)
    tmp.replace(out)


def main():
    import cv2
    import run as R
    ap = argparse.ArgumentParser()
    ap.add_argument("subset")
    ap.add_argument("--kind", choices=["flip", "crf35"], required=True)
    ap.add_argument("--split", default="dev")
    a = ap.parse_args()
    sp = Path(a.subset)
    sub = json.loads(sp.read_text(encoding="utf-8"))
    out_dir = R.RUNS / "variants" / f"{sp.stem}_{a.kind}"
    out_dir.mkdir(parents=True, exist_ok=True)
    vids = []
    for i, v in enumerate(sub["videos"], 1):
        if a.split and v.get("split") != a.split:
            continue
        src = R.prepare(v)
        dst = out_dir / (f"{i:04d}.mp4")
        if not dst.exists():
            cap = cv2.VideoCapture(src)
            fps = cap.get(cv2.CAP_PROP_FPS) or 25
            frames = []
            while True:
                ok, f = cap.read()
                if not ok:
                    break
                frames.append(cv2.flip(f, 1) if a.kind == "flip" else f)
            cap.release()
            encode(frames, dst, fps, "35" if a.kind == "crf35" else "12")
        vids.append(dict(v, path=str(dst.resolve()), kind="video", variant=a.kind))
        if i % 20 == 0:
            print(f"  {i}/{len(sub['videos'])}", flush=True)
    new = dict(sub, videos=vids, version=f"{sub['version']}-{a.kind}")
    target = sp.with_name(f"{sp.stem}_{a.kind}.json")
    target.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(vids)} copies -> {out_dir}\nsubset -> {target}")


if __name__ == "__main__":
    main()
