"""Source video (top) vs avatar render (bottom) for one STS sign, for a person to judge.
    python side_by_side.py <sign id> <avatar render dir> <out.png> [--signs DIR] [--videos DIR]
Video frames cover exactly the part of the recording the player plays: the face track's alignment offset (pose
frame 0 -> video frame) plus clipprep's stroke window."""
import argparse, json, sys
from pathlib import Path
import cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("sid"); ap.add_argument("renders"); ap.add_argument("out")
ap.add_argument("--signs", default="C:/Users/aanas/StudentBridge-research/signbridge/server/signs")
ap.add_argument("--videos", default="C:/Users/aanas/PycharmProjects/WelcomeScreen/spreadthesign_greek_all")
ap.add_argument("--n", type=int, default=8)
a = ap.parse_args()
sys.path.insert(0, str(Path(a.signs).parents[0]))
import clipprep
pose = json.loads((Path(a.signs) / "poses" / f"{a.sid}.json").read_text(encoding="utf-8"))
face = json.loads((Path(a.signs) / "faces" / f"{a.sid}.json").read_text(encoding="utf-8"))
prep = clipprep.load(Path(a.signs) / "poses" / f"{a.sid}.json")["prep"]
cap = cv2.VideoCapture(str(Path(a.videos) / pose["original_file"]))
frames = []
while True:
    ok, img = cap.read()
    if not ok: break
    frames.append(img)
lo, hi = face["offset"] + prep["from"], face["offset"] + prep["to"]
W, H = 200, 180
top = []
for k in range(a.n):
    i = min(len(frames) - 1, lo + round(k * (hi - lo) / max(1, a.n - 1)))
    top.append(Image.fromarray(cv2.cvtColor(frames[i], cv2.COLOR_BGR2RGB)).resize((W, H)))
rend = sorted(Path(a.renders).glob("f*.png"))
bot = []
for k in range(a.n):
    im = Image.open(rend[min(len(rend) - 1, round(k * (len(rend) - 1) / max(1, a.n - 1)))]).convert("RGB")
    w, h = im.size
    bot.append(im.crop((int(w * .1), int(h * .08), int(w * .9), int(h * .8))).resize((W, H)))
sheet = Image.new("RGB", (W * a.n, H * 2), "white")
for k in range(a.n):
    sheet.paste(top[k], (k * W, 0)); sheet.paste(bot[k], (k * W, H))
sheet.save(a.out)
print(f"video frames {lo}..{hi} of {len(frames)}; avatar frames {len(rend)}")
