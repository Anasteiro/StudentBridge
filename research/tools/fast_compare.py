"""Apples-to-apples: old timing policy vs new, both counting the avatar's travel between signs.
usage: python fast_compare.py <signbridge dir> <vtt>   (old = SB_CLIPPREP=off, tempo 1.0, min 800 ms)"""
import os, sys, runpy, io, contextlib
root, vtt, mode = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, os.path.join(root, "tools")); sys.path.insert(0, os.path.join(root, "server"))
if mode == "old":
    os.environ["SB_CLIPPREP"] = "off"
import catchup as cu
if mode == "nocondense":
    cu.CONDENSE = False
if mode == "old":
    cu.SIGN_SPEED_MAX, cu.MIN_SIGN_MS = 99.0, 800
    _st = cu.sign_timing
    cu.sign_timing = lambda ms, speed, step, tempo=1.0: _st(ms, speed, step, 1.0)   # old policy: no in-sentence tempo
sys.argv = ["fast_speech_eval.py", "--srt", vtt]
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    runpy.run_path(os.path.join(root, "tools", "fast_speech_eval.py"), run_name="__main__")
for line in buf.getvalue().splitlines():
    if line.startswith("| WPM") or (line.startswith("| ") and line[2:5].isdigit()):
        print(line)
