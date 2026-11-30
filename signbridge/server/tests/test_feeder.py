"""Feeder tests: build small fake copies of the real datasets and run the whole server-side flow.

Run from the server folder:   .venv\\Scripts\\python -m unittest discover -s tests -v
(the browser hand tracking itself is not part of these tests; it is checked on /lab and in the review list)
"""
import json
import math
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import av  # noqa: E402
import numpy as np  # noqa: E402
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import datasets  # noqa: E402
import feeder  # noqa: E402


# ---------- fake data helpers ----------
def write_jpgs(d: Path, n: int, prefix="frame_", size=(160, 120)):
    d.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        a = np.full((size[1], size[0], 3), (i * 9) % 255, np.uint8)
        fr = av.VideoFrame.from_ndarray(a, format="rgb24")
        with av.open(str(d / f"{prefix}{i:04d}.jpg"), "w", format="image2") as c:
            st = c.add_stream("mjpeg", rate=25)
            st.width, st.height, st.pix_fmt = size[0], size[1], "yuvj420p"
            for p in st.encode(fr.reformat(format="yuvj420p")):
                c.mux(p)
            for p in st.encode():
                c.mux(p)


def write_avi(p: Path, n=20):
    p.parent.mkdir(parents=True, exist_ok=True)
    with av.open(str(p), "w", format="avi") as c:
        st = c.add_stream("mpeg4", rate=25)
        st.width, st.height, st.pix_fmt = 160, 120, "yuv420p"
        for i in range(n):
            fr = av.VideoFrame.from_ndarray(np.full((120, 160, 3), i * 10, np.uint8), format="rgb24")
            for pk in st.encode(fr.reformat(format="yuv420p")):
                c.mux(pk)
        for pk in st.encode():
            c.mux(pk)


LEMMA_ROWS = [  # A: number, B: concept (English), C: Greek, D-E: notes, F-G: class
    ["Νο", "concept", "λήμμα", "", "", "F", "G"],
    [1, "a little", "ΛΙΓΟ", "", "", 1, 1],
    [2, "cat", "ΓΑΤΑ", "", "", 5, 6],
    [3, "hello", "ΓΕΙΑ", "", "", 2, 1],
    [4, "water", "ΝΕΡΟ", "", "", 2, 2],
    [5, "house", "ΣΠΙΤΙ", "", "", 3, 1],
    [6, "unused", "ΑΧΡΗΣΙΜΟ", "", "", 7, 7],
]


def write_xls(p: Path, rows):
    import xlwt
    wb = xlwt.Workbook()
    ws = wb.add_sheet("lemmas")
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            ws.write(r, c, float(v) if isinstance(v, int) else v)
    p.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(p))


def frames_motion(kind: float, n=30, noise=0.0, rng=None, hands=True):
    """Synthetic avatar frames: 'kind' changes the motion shape (different signs / mislabelled takes)."""
    rng = rng or np.random.default_rng(0)
    out = []
    for i in range(n):
        t = i / (n - 1)
        v = math.sin(t * math.pi * (1 + kind)) + (rng.normal() * noise if noise else 0)
        f = {"b": {"RightHand": [round(v, 3), 0.1, 0.0], "RightIndexProximal": [0.0, 0.0, round(v * 0.5, 3)]}, "e": {}}
        if hands:
            f["h"] = {"Right": [round(v * (k % 3 + 1) * 0.1, 4) for k in range(63)]}
            f["a"] = {"Right": {"t": [round(v, 3), -0.5, 0.1], "e": [0.3, -0.2, 0.0]}}
        out.append(f)
    return out


class StubLibrary:
    def __init__(self, path):
        self.path = path
        self.reloads = 0

    def reload(self):
        self.reloads += 1


# ---------- tests ----------
class TableAndLemmaTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_read_xls_numbers_become_plain_text(self):
        try:
            import xlwt  # noqa: F401
        except ImportError:
            self.skipTest("xlwt not installed (only needed to create the test spreadsheet)")
        p = self.tmp / "GSLL_LEMMAS.xls"
        write_xls(p, LEMMA_ROWS)
        rows = datasets.read_table(p)
        self.assertEqual(rows[2][1:3], ["cat", "ΓΑΤΑ"])
        self.assertEqual(rows[2][5:7], ["5", "6"])  # 5.0 -> "5", so "5-6" matches the folder

    def test_read_xlsx_and_csv(self):
        (self.tmp / "l.csv").write_text("a;b\nΓΑΤΑ;5-6\n", encoding="cp1253")
        self.assertEqual(datasets.read_table(self.tmp / "l.csv")[1], ["ΓΑΤΑ", "5-6"])
        try:
            import openpyxl
        except ImportError:
            self.skipTest("openpyxl not installed")
        wb = openpyxl.Workbook()
        for r in LEMMA_ROWS:
            wb.active.append(r)
        wb.save(self.tmp / "l.xlsx")
        self.assertEqual(datasets.read_table(self.tmp / "l.xlsx")[1][6], "1")

    def test_lemma_map_two_columns_prefers_greek(self):
        rows = [[datasets.cell_text(c) for c in r] for r in LEMMA_ROWS]
        m, info = datasets.find_lemma_map({"GSLL_LEMMAS.xls": rows}, {"1-1", "5-6", "2-1", "2-2", "3-1", "9-9"})
        self.assertEqual(info["key"], "F-G")
        self.assertEqual(info["label_col"], "C")
        self.assertEqual(m["5-6"], {"label": "ΓΑΤΑ", "aliases": ["cat"]})
        self.assertNotIn("9-9", m)
        self.assertNotIn("7-7", m)  # only folders that exist

    def test_lemma_map_english_only(self):
        rows = [["", "concept", "", "", "", "F", "G"]] + [["", r[1], "", "", "", str(r[5]), str(r[6])] for r in LEMMA_ROWS[1:]]
        m, info = datasets.find_lemma_map({"x.csv": rows}, {"1-1", "5-6", "2-1", "2-2", "3-1"})
        self.assertEqual((info["label_col"], info["label_lang"]), ("B", "latin"))
        self.assertEqual(m["1-1"]["label"], "a little")

    def test_unrelated_tables_give_no_map(self):
        m, info = datasets.find_lemma_map({"glosses.csv": [["ΓΕΙΑ"], ["ΝΑΙ"], ["ΟΧΙ"]]}, {"1-1", "2-2"})
        self.assertEqual((m, info), ({}, None))


class SmoothingAndConsensusTests(unittest.TestCase):
    def test_refine_fills_gaps_and_removes_glitches(self):
        def fr(x, hand=True):
            f = {"b": {}, "e": {}, "a": {"Right": {"t": [x, 0.0, 0.3], "e": [0.0, -0.9, 0.1], "l": 1.6}}}
            if hand:
                f["h"] = {"Right": [x * 0.1] * 63}
            return f
        xs = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
        frames = [fr(x) for x in xs]
        frames[4]["a"]["Right"]["t"] = [3.0, 2.0, -1.0]      # one-frame tracking glitch
        frames[6] = fr(0.6, hand=False)                       # hand lost for one frame
        out = datasets.refine_frames(frames)
        self.assertEqual(len(out), len(frames))
        self.assertAlmostEqual(out[4]["a"]["Right"]["t"][0], 0.4, delta=0.06)   # glitch gone
        self.assertIn("Right", out[6].get("h", {}))                              # gap bridged
        self.assertAlmostEqual(out[6]["h"]["Right"][0], 0.06, delta=0.01)
        self.assertAlmostEqual(out[2]["a"]["Right"]["t"][0], 0.2, delta=0.02)   # real motion kept
        self.assertEqual(len(out[3]["h"]["Right"]), 63)

    def test_smoothing_keeps_hand_and_arm_data(self):
        fr = frames_motion(0.0, n=10)
        fr[4] = {"b": {"RightHand": [9, 9, 9]}, "e": {}}  # a frame without hand data
        out = datasets.smooth_frames(fr)
        self.assertEqual(len(out), 10)
        self.assertIn("h", out[2])
        self.assertEqual(len(out[2]["h"]["Right"]), 63)
        self.assertIn("t", out[2]["a"]["Right"])
        self.assertNotIn("h", out[4])  # no invented hand where there was none
        self.assertAlmostEqual(out[3]["h"]["Right"][0], (fr[2]["h"]["Right"][0] + fr[3]["h"]["Right"][0]) / 2, places=3)

    def test_consensus_rejects_the_odd_take_even_with_best_score(self):
        rng = np.random.default_rng(1)
        takes = [{"score": 0.9, "frames": frames_motion(0.0, n=28 + k, noise=0.03, rng=rng)} for k in range(4)]
        takes.append({"score": 0.99, "frames": frames_motion(2.5, n=30)})  # mislabelled / different sign
        idx, rep = datasets.consensus(takes, 0.35)
        self.assertNotEqual(idx, 4)
        self.assertEqual(rep["outliers"], [4])
        self.assertEqual(rep["used"], 4)

    def test_consensus_respects_min_score_and_small_counts(self):
        idx, rep = datasets.consensus([{"score": 0.1, "frames": frames_motion(0)}], 0.35)
        self.assertIsNone(idx)
        idx, _ = datasets.consensus([{"score": 0.5, "frames": frames_motion(0)}, {"score": 0.8, "frames": frames_motion(0)}], 0.35)
        self.assertEqual(idx, 1)

    def test_dtw_handles_different_speeds(self):
        a = datasets.resample(datasets.features(frames_motion(0.0, n=20)))
        b = datasets.resample(datasets.features(frames_motion(0.0, n=45)))
        c = datasets.resample(datasets.features(frames_motion(2.0, n=20)))
        self.assertLess(datasets.dtw(a, b), datasets.dtw(a, c) / 3)


class FeederFlowTests(unittest.TestCase):
    """Fake NTUA GSLL + GSL + depth folders in one data folder, like C:\\signdata after fetch_data.py."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.root = cls.tmp / "signdata"
        g = root / "extra" / "GSLL_public" / "GSLL_DATASET"
        try:
            write_xls(root / "extra" / "GSLL_LEMMAS.xls", LEMMA_ROWS)
        except ImportError:  # no spreadsheet writer on this PC: the same table as CSV
            (root / "extra").mkdir(parents=True, exist_ok=True)
            (root / "extra" / "GSLL_LEMMAS.csv").write_text(
                "\n".join(";".join(str(c) for c in r) for r in LEMMA_ROWS), encoding="utf-8")
        for rep in (1, 2, 3):
            write_jpgs(g / "kostas" / "1-1" / f"rep{rep}", 10)
        write_avi(g / "olga" / "1-1" / "rep1.avi")
        write_avi(g / "olga" / "1-1" / "rep2.avi")
        write_jpgs(g / "kostas" / "5-6", 9, prefix="rep1_")   # several takes in one folder
        write_jpgs(g / "kostas" / "5-6", 9, prefix="rep2_")
        for cls_ in ("2-1", "2-2", "3-1"):
            write_jpgs(g / "olga" / cls_ / "rep1", 8)
        write_jpgs(g / "kostas" / "9-9" / "rep1", 8)           # no name in the spreadsheet
        write_jpgs(g / "kostas_Depth" / "1-1" / "rep1", 8)     # depth: ignored
        z = root / "zenodo-3941811"
        for s in (1, 2, 3):
            write_jpgs(z / f"health1_signer{s}_rep1_sentences" / "sentences0007", 8, size=(320, 180))
            write_jpgs(z / f"health1_signer{s}_rep1_sentences" / "sentences0000", 8, size=(320, 180))
        write_jpgs(z / "health1_signer1_rep1_sentences" / "sentences0003", 8, size=(320, 180))
        lines = []
        for s in (1, 2, 3):
            lines.append(f"health1_signer{s}_rep1_sentences/sentences0007|βεβαίως|ΝΑΙ")
            lines.append(f"health1_signer{s}_rep1_sentences/sentences0000|καλημέρα πώς μπορώ|ΓΕΙΑ ΕΓΩ(1) ΜΠΟΡΩ")
        lines.append("health1_signer1_rep1_sentences/sentences0003|εγώ|ΕΓΩ(1)")  # lone label: suspicious
        (z / "extracted_annotations_YGEIA1.csv").write_text("\n".join(lines), encoding="utf-8")

        cls.data = cls.tmp / "feeder_data"
        feeder.DATA, feeder.TAKES, feeder.STATE, feeder.CACHE = cls.data, cls.data / "takes", cls.data / "state.json", cls.data / "cache"
        cls.poses = cls.tmp / "poses"
        cls.poses.mkdir()
        lib = cls.tmp / "library.json"
        lib.write_text(json.dumps({"signs": [
            {"id": "hello", "gloss": "ΓΕΙΑ", "words": ["γεια"], "pack": "core"},
            {"id": "water", "gloss": "ΝΕΡΟ", "words": ["νερό"], "pack": "core"},
        ]}, ensure_ascii=False), encoding="utf-8")
        (cls.poses / "water.json").write_text(json.dumps({"id": "water", "source": "recorder", "frames": []}), encoding="utf-8")
        # Phase 1: the folder has a lexicon (as after migrate.bat): water's own recording is v1, unreviewed.
        import lexicon as LX
        import lexicon_migrate as LM
        lx = LM.build(cls.tmp, json.loads(lib.read_text(encoding="utf-8"))["signs"])
        with LX._locked(cls.tmp):
            LX._save(cls.tmp, lx)
        cls.library = StubLibrary(lib)
        feeder.setup(cls.poses, cls.library)
        app = FastAPI()
        app.include_router(feeder.router)
        cls.c = TestClient(app)
        cls.scan = cls.c.get("/api/feeder/scan", params={"path": str(root)}).json()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def by_label(self):
        out = {}
        for v in self.scan["videos"]:
            out.setdefault(v["label"], []).append(v)
        return out

    def test_scan_names_every_gsll_class(self):
        lab = self.by_label()
        self.assertEqual(self.scan["lemma"]["key"], "F-G")
        self.assertEqual(len(lab["ΛΙΓΟ"]), 5)          # 3 picture folders + 2 avi files
        self.assertEqual(len(lab["ΓΑΤΑ"]), 2)          # two prefix groups in one folder
        self.assertEqual(lab["ΓΑΤΑ"][0]["aliases"], ["cat"])
        for w in ("ΓΕΙΑ", "ΝΕΡΟ", "ΣΠΙΤΙ"):
            self.assertIn(w, lab)

    def test_scan_balances_signers(self):
        first_two = [v["signer"] for v in self.by_label()["ΛΙΓΟ"][:2]]
        self.assertEqual(sorted(first_two), ["kostas", "olga"])

    def test_scan_skips_unnamed_depth_sentences_and_lone_labels(self):
        self.assertEqual(self.scan["unmapped_examples"], ["9-9"])
        self.assertGreater(self.scan["depth_skipped"], 0)
        self.assertFalse(any("Depth" in v["rel"] for v in self.scan["videos"]))
        self.assertEqual(self.scan["sentences_skipped"], 3)
        self.assertIn("ΕΓΩ", self.scan["rare_labels"])
        self.assertEqual(len(self.by_label()["ΝΑΙ"]), 3)

    def test_video_endpoint_makes_browser_playable_mp4(self):
        for v in self.by_label()["ΛΙΓΟ"]:
            if v["rel"].endswith(".avi"):
                break
        r = self.c.get("/api/feeder/video", params={"root": self.scan["root"], "rel": v["rel"]})
        self.assertEqual(r.status_code, 200)
        p = self.tmp / "o.mp4"
        p.write_bytes(r.content)
        with av.open(str(p)) as ic:
            self.assertEqual(ic.streams.video[0].codec_context.name, "h264")
        g = self.by_label()["ΓΑΤΑ"][0]
        r = self.c.get("/api/feeder/video", params={"root": self.scan["root"], "rel": g["rel"]})
        p.write_bytes(r.content)
        with av.open(str(p)) as ic:
            self.assertEqual(sum(1 for _ in ic.decode(video=0)), 9)  # one prefix group only

    def test_gsl_studio_frames_are_cropped_and_enlarged(self):
        v = self.by_label()["ΝΑΙ"][0]
        r = self.c.get("/api/feeder/video", params={"root": self.scan["root"], "rel": v["rel"]})
        p = self.tmp / "g.mp4"
        p.write_bytes(r.content)
        with av.open(str(p)) as ic:
            s = ic.streams.video[0]
            self.assertEqual((s.width, s.height), (358, 360))

    def test_paths_outside_the_folder_are_refused(self):
        for rel in ("../../etc/passwd", "../x.mp4", "extra/../../x::frames"):
            r = self.c.get("/api/feeder/video", params={"root": self.scan["root"], "rel": rel})
            self.assertIn(r.status_code, (404, 400))

    def test_full_flow_put_finalize_review_delete(self):
        rng = np.random.default_rng(3)
        lab = self.by_label()
        for label, vids in lab.items():
            kind = {"ΛΙΓΟ": 0.0, "ΓΑΤΑ": 1.0, "ΓΕΙΑ": 0.5, "ΝΕΡΟ": 1.5}.get(label, 0.7)
            for k, v in enumerate(vids):
                odd = label == "ΛΙΓΟ" and k == 4
                fr = frames_motion(2.8 if odd else kind, n=26 + k, noise=0.02, rng=rng)
                r = self.c.put("/api/feeder/take", json={"root": self.scan["root"], "rel": v["rel"], "label": label,
                                                          "aliases": v["aliases"], "signer": v["signer"], "frames": fr,
                                                          "hand_frames": len(fr)})
                self.assertEqual(r.status_code, 200)
        self.assertEqual(list(feeder.CACHE.glob("*.mp4")), [])  # converted copies cleaned up
        import lexicon as LX
        lexfile = self.tmp / "lexicon.json"
        lexfile.rename(self.tmp / "aside.json")                      # no lexicon: the feeder refuses to add signs
        self.assertEqual(self.c.post("/api/feeder/finalize").status_code, 409)
        (self.tmp / "aside.json").rename(lexfile)
        res = self.c.post("/api/feeder/finalize").json()
        signs = {s["label"]: s for s in res["signs"]}
        self.assertEqual(signs["ΛΙΓΟ"]["outliers"], 1)               # the odd take was thrown out
        self.assertEqual(signs["ΓΕΙΑ"]["id"], "hello")                # filled the existing word
        self.assertTrue(all(s["status"] == "pending" for s in res["signs"]))   # nothing plays before review
        self.assertEqual(res["pending"], res["made"])
        # the quality checks ran before writing, and their result is stored with the recording
        lx = LX.load(self.tmp)
        for s in res["signs"]:
            v = next(v for v in lx["signs"][s["id"]]["versions"] if v["version"] == s["version"])
            self.assertEqual(v["quality"]["doubtful"]["value"], s["doubtful"])
            on_disk = json.loads((self.tmp / v["file"]).read_text(encoding="utf-8"))
            self.assertEqual(on_disk["doubtful"], s["doubtful"])
        # an own recording is never overwritten: water keeps playing v1; the feeder's result waits as v2
        self.assertEqual(json.loads((self.poses / "water.json").read_text())["source"], "recorder")
        self.assertEqual(signs["ΝΕΡΟ"]["version"], 2)
        self.assertEqual(LX.active_file(lx["signs"]["water"]), "poses/water.json")
        clip = json.loads((self.tmp / signs["ΓΑΤΑ"]["pose"].lstrip("/")).read_text(encoding="utf-8"))
        self.assertIn("h", clip["frames"][5])                         # precise finger data survives
        # takes without a source layer (recorded before Phase 3) are NOT lifted, and the clip says so
        self.assertEqual(clip["arm_model"]["method"], "video-2d")
        self.assertIn("no source layer", clip["arm_model"]["reason"])
        lib = json.loads(self.library.path.read_text(encoding="utf-8"))
        cat = next(s for s in lib["signs"] if s["gloss"] == "ΓΑΤΑ")
        self.assertIn("cat", cat["words"])
        self.assertIn("γατα", cat["words"])
        self.assertEqual(sum(1 for s in lib["signs"] if s["gloss"] == "ΓΕΙΑ"), 1)  # no duplicate
        again = self.c.post("/api/feeder/finalize").json()            # running twice changes nothing
        self.assertEqual(len(json.loads(self.library.path.read_text(encoding="utf-8"))["signs"]), len(lib["signs"]))
        self.assertEqual((again["made"], again["pending"], again["unchanged"]), (res["made"], 0, res["made"]))
        cat_id = signs["ΓΑΤΑ"]["id"]
        r = self.c.delete(f"/api/feeder/sign/{cat_id}")              # reject = never plays; nothing deleted
        self.assertEqual(r.status_code, 200)
        self.assertTrue((self.tmp / signs["ΓΑΤΑ"]["pose"].lstrip("/")).exists())
        self.assertEqual(LX.load(self.tmp)["signs"][cat_id]["versions"][0]["status"], "rejected")
        self.assertEqual(self.c.delete(f"/api/feeder/sign/{cat_id}").status_code, 400)   # nothing pending left
        third = self.c.post("/api/feeder/finalize").json()            # a rejected result does not come back
        self.assertEqual(third["pending"], 0)
        prog = self.c.get("/api/feeder/progress").json()
        self.assertEqual(prog["processed"], len(self.scan["videos"]))

    def test_source_layer_is_stored_with_the_take_and_dropped_when_resent_without(self):
        sys.path.insert(0, str(Path(__file__).parent))
        from test_lift3d import _rec, W, H
        v = self.scan["videos"][0]
        fr = frames_motion(0.7, n=20, noise=0.0, rng=np.random.default_rng(1))
        raws = [_rec(t) for t in np.linspace(0, 3, 20)]
        body = {"root": self.scan["root"], "rel": v["rel"], "label": "ΖΖΖ_SRC", "signer": "s1", "frames": fr,
                "hand_frames": 20, "source": {"version": "src-1", "width": W, "height": H, "mirrored": True, "raws": raws}}
        self.assertEqual(self.c.put("/api/feeder/take", json=body).status_code, 200)
        srcs = list((feeder.TAKES / feeder.slug("ΖΖΖ_SRC")).glob("*.src.json"))
        self.assertEqual(len(srcs), 1)
        take = srcs[0].with_name(srcs[0].name.replace(".src.json", ".json"))
        out, model = feeder.lift_arms(fr, feeder._load_source(take))
        self.assertEqual(model["method"], "lift3d-1")
        self.assertGreater(out[5]["a"]["Right"]["t"][2], 0)            # depth now comes from the lift
        bad = dict(body, source=dict(body["source"], raws=raws[:5]))   # not frame-aligned: refused, old one removed
        self.c.put("/api/feeder/take", json=bad)
        self.assertEqual(list((feeder.TAKES / feeder.slug("ΖΖΖ_SRC")).glob("*.src.json")), [])
        shutil.rmtree(feeder.TAKES / feeder.slug("ΖΖΖ_SRC"))

    def test_resume_state_is_reported_by_scan(self):
        s = self.c.get("/api/feeder/scan", params={"path": str(self.root)}).json()
        self.assertEqual(set(s["done_keys"]) <= {f"{s['root']}|{v['rel']}" for v in s["videos"]}, True)


if __name__ == "__main__":
    unittest.main(verbosity=2)


def test_redo_only_older_trackers():
    import feeder
    old = {"frames": 80, "score": 0.7}                       # made before trackers were recorded
    new = {"frames": 80, "score": 0.7, "tracker": "rtmw-x"}
    broken = {"frames": 1, "score": -1.0, "tracker": "rtmw-x"}
    assert not feeder.needs_redo(old)                         # plain re-scan: keep everything
    assert feeder.needs_redo(old, "rtmw-x")                   # asked for RTMW-x: redo the old one
    assert not feeder.needs_redo(new, "rtmw-x")               # ...but not one already done with it
    assert feeder.needs_redo(broken)                          # timestamp-bug failures always retried


def test_model_mirror():
    import models
    assert models.mirror_of(models.WHOLEBODY_URL) == (
        "https://huggingface.co/Tau-J/RTMPose/resolve/main/rtmw/onnx_sdk/"
        "rtmw-x_simcc-cocktail13_pt-ucoco_270e-384x288-0949e3a9_20230925.zip")
    assert models.mirror_of("https://example.com/x.zip") is None
