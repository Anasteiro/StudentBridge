"""Contact sheet of rendered frames: python sheet.py <dir> <out.png> [cols]"""
import sys, glob
from PIL import Image
files = sorted(glob.glob(sys.argv[1] + "/f*.png")); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 10
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size; s = 0.45
tw, th = int(w * s), int(h * s)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (tw * cols, th * rows), "white")
for i, im in enumerate(ims):
    sheet.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
sheet.save(sys.argv[2])
print(sheet.size)
