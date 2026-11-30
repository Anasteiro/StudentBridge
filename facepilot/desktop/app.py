"""FacePilot Desktop: control the whole computer with your face. A small always-on-top window shows that the camera
is on, what FacePilot sees and what it just did; F9 (from any program) or the big button pauses it at once.

    python app.py                 the real thing
    python app.py --dry-run       camera on, but nothing is clicked or moved (shows what WOULD happen)
    python app.py --demo NAME     no camera: replays a recorded face (tests/fixtures/frames.json), dry run
    python app.py --check         loads the model and exits 0 (build smoke test, no camera, no window)
"""
from __future__ import annotations

import argparse
import queue
import sys
import threading
import time
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import settings as S  # noqa: E402
from controller import STOP_KEY, Controller, windows_key_poll  # noqa: E402

VERSION = "0.1.0"
BG, FG, MUTED, ACCENT, FOCUS, REC = "#111418", "#ffffff", "#c9d1d9", "#2f855a", "#ffd34d", "#ff4d4d"

GESTURES = [
    ("Στόμα δεξιά / αριστερά", "δείκτης δεξιά / αριστερά", "→ / ←"),
    ("Φρύδια πάνω", "δείκτης πάνω", "κύλιση πάνω"),
    ("Στόμα ανοιχτό", "δείκτης κάτω", "κύλιση κάτω"),
    ("Κλείσιμο αριστερού ματιού", "κλικ", "Enter"),
    ("Κλείσιμο δεξιού ματιού", "δεξί κλικ", "πίσω"),
    ("Και τα δύο μάτια 0,5 δευτ.", "διπλό κλικ", "Space"),
]
DIRS = {"CENTER": "στο κέντρο", "RIGHT": "δεξιά", "LEFT": "αριστερά", "UP": "πάνω", "DOWN": "κάτω"}


class Worker(threading.Thread):
    """Runs the camera loop off the window thread; the window sends commands, reads snapshots."""

    def __init__(self, controller: Controller):
        super().__init__(daemon=True, name="facepilot")
        self.c, self.cmds, self.snap, self.error = controller, queue.Queue(), {}, ""
        self.running = True

    def run(self):
        try:
            while self.running:
                while not self.cmds.empty():
                    self.cmds.get_nowait()(self.c)
                self.snap = dict(self.c.step())
        except Exception as e:                          # camera unplugged, end of a demo recording…
            self.error = str(e)
        finally:
            self.c.close()


class App:
    def __init__(self, root: tk.Tk, worker: Worker, prefs: dict, dry: bool):
        self.root, self.w, self.prefs, self.dry = root, worker, prefs, dry
        s = prefs["font_scale"]
        self.f = lambda size, bold=False: ("Segoe UI", int(size * s), "bold" if bold else "normal")
        root.title("FacePilot")
        root.configure(bg=BG)
        root.attributes("-topmost", True)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        root.bind("<Escape>", lambda e: self.pause(True))
        root.option_add("*Font", self.f(11))
        self.frame = tk.Frame(root, bg=BG, padx=14, pady=12)
        self.frame.pack(fill="both", expand=True)
        (self.first_run if prefs["first_run"] else self.main_view)()
        root.after(60, self.tick)

    # ---------------------------------------------------------------- widgets
    def clear(self):
        for c in self.frame.winfo_children():
            c.destroy()

    def label(self, text, size=11, bold=False, fg=FG, **kw):
        l = tk.Label(self.frame, text=text, bg=BG, fg=fg, font=self.f(size, bold), justify="left", anchor="w", **kw)
        l.pack(fill="x", anchor="w")
        return l

    def button(self, parent, text, cmd, primary=False):
        b = tk.Button(parent, text=text, command=cmd, font=self.f(12, True), bg=ACCENT if primary else "#2d333b",
                      fg=FG, activebackground=FOCUS, activeforeground="#000", relief="flat", padx=12, pady=6,
                      highlightthickness=3, highlightcolor=FOCUS, highlightbackground=BG, takefocus=True, cursor="hand2")
        b.bind("<Return>", lambda e: cmd())
        return b

    # ---------------------------------------------------------------- screens
    def first_run(self):
        self.clear()
        self.root.geometry("")
        self.label("FacePilot", 18, True)
        self.label("Χειρισμός του υπολογιστή με κινήσεις του προσώπου, σε κάθε πρόγραμμα.", 11, fg=MUTED,
                   wraplength=460)
        self.label("")
        grid = tk.Frame(self.frame, bg=BG)
        grid.pack(fill="x")
        for col, head in enumerate(("Κίνηση", "Ποντίκι", "Πλήκτρα")):
            tk.Label(grid, text=head, bg=BG, fg=MUTED, font=self.f(10, True)).grid(row=0, column=col, sticky="w",
                                                                                padx=(0, 14))
        for r, row in enumerate(GESTURES, 1):
            for col, cell in enumerate(row):
                tk.Label(grid, text=cell, bg=BG, fg=FG, font=self.f(10)).grid(row=r, column=col, sticky="w",
                                                                           padx=(0, 14))
        self.label("")
        self.label("Η εικόνα της κάμερας επεξεργάζεται μόνο σε αυτόν τον υπολογιστή. Δεν αποθηκεύεται και δεν "
                   "στέλνεται πουθενά. Όσο η κάμερα είναι ανοιχτή, το βλέπεις σε αυτό το παράθυρο.", 10, fg=MUTED,
                   wraplength=460)
        self.label(f"Παύση από οποιοδήποτε πρόγραμμα: {STOP_KEY}. Σταμάτημα έκτακτης ανάγκης: σπρώξε το ποντίκι "
                   "σε μια γωνία της οθόνης.", 10, fg=MUTED, wraplength=460)
        self.label("Πρώτα, 5 δευτερόλεπτα βαθμονόμησης: κοίτα την οθόνη χαλαρά, χωρίς να μιλάς.", 11, True,
                   wraplength=460)
        row = tk.Frame(self.frame, bg=BG, pady=8)
        row.pack(fill="x")
        b = self.button(row, "Ξεκίνα τη βαθμονόμηση", self.calibrate, primary=True)
        b.pack(side="left")
        self.button(row, "Χωρίς βαθμονόμηση", self.skip_first_run).pack(side="left", padx=8)
        b.focus_set()

    def skip_first_run(self):
        self.prefs["first_run"] = False
        S.save(self.prefs)
        self.main_view()

    def calibrate(self):
        self.w.cmds.put(lambda c: c.start_calibration())
        self.calibrating = True
        self.main_view()

    def main_view(self):
        self.clear()
        top = tk.Frame(self.frame, bg=BG)
        top.pack(fill="x")
        self.dot = tk.Label(top, text="●", fg=REC, bg=BG, font=self.f(16, True))
        self.dot.pack(side="left")
        tk.Label(top, text="Κάμερα ενεργή" + (" · δοκιμή, χωρίς κλικ" if self.dry else ""), fg=FG, bg=BG,
                 font=self.f(12, True)).pack(side="left", padx=6)
        self.status = self.label("", 12, True)
        self.detail = self.label("", 10, fg=MUTED)
        self.did = self.label("", 13, True, fg=FOCUS)
        self.err = self.label("", 10, fg=REC, wraplength=420)
        row = tk.Frame(self.frame, bg=BG, pady=8)
        row.pack(fill="x")
        self.pause_btn = self.button(row, f"Παύση ({STOP_KEY})", lambda: self.pause(None), primary=True)
        self.pause_btn.pack(side="left")
        self.mode_btn = self.button(row, "", self.toggle_mode)
        self.mode_btn.pack(side="left", padx=8)
        self.button(row, "Βαθμονόμηση", self.calibrate).pack(side="left")
        row2 = tk.Frame(self.frame, bg=BG)
        row2.pack(fill="x")
        tk.Label(row2, text="Ευαισθησία", bg=BG, fg=MUTED, font=self.f(10)).pack(side="left")
        self.sens = tk.Scale(row2, from_=0, to=100, orient="horizontal", showvalue=False, length=160, bg=BG,
                             fg=FG, troughcolor="#2d333b", highlightthickness=3, highlightcolor=FOCUS,
                             highlightbackground=BG, takefocus=True, command=self.set_sens)
        self.sens.set(int(self.prefs["sensitivity"] * 100))
        self.sens.pack(side="left", padx=8)
        self.button(row2, "Έξοδος", self.quit).pack(side="right")
        self.pause_btn.focus_set()
        self.update_mode_label()

    # ---------------------------------------------------------------- actions
    def pause(self, on):
        self.w.cmds.put((lambda c: c.toggle_pause()) if on is None else (lambda c: c.set_paused(on)))

    def toggle_mode(self):
        self.prefs["mode"] = "keys" if self.prefs["mode"] == "mouse" else "mouse"
        m = self.prefs["mode"]
        self.w.cmds.put(lambda c: c.set_mode(m))
        S.save(self.prefs)
        self.update_mode_label()

    def update_mode_label(self):
        self.mode_btn.config(text="Λειτουργία: ποντίκι" if self.prefs["mode"] == "mouse" else "Λειτουργία: πλήκτρα")

    def set_sens(self, v):
        self.prefs["sensitivity"] = int(v) / 100
        p = dict(self.prefs)
        self.w.cmds.put(lambda c: c.apply({"sensitivity": p["sensitivity"]}))
        S.save(self.prefs)

    def quit(self):
        self.w.running = False
        S.save(self.prefs)
        self.root.after(150, self.root.destroy)

    # ---------------------------------------------------------------- refresh
    def tick(self):
        st = self.w.snap
        if hasattr(self, "status") and self.status.winfo_exists() and st:
            if st.get("calibrating"):
                self.status.config(text=f"Βαθμονόμηση… {st['calibrating']:.0f} δευτ. Κοίτα χαλαρά την οθόνη.")
                self.detail.config(text="")
            elif st.get("paused"):
                self.status.config(text=f"Σε παύση. {STOP_KEY} ή το κουμπί για συνέχεια.")
                self.detail.config(text="")
            elif not st.get("face"):
                self.status.config(text="Δεν βλέπω πρόσωπο. Κάθισε μπροστά στην κάμερα, με φως στο πρόσωπο.")
                self.detail.config(text="")
            else:
                self.status.config(text="Μιλάς: οι κινήσεις του στόματος αγνοούνται." if st.get("talking")
                                   else f"Κατεύθυνση: {DIRS.get(st.get('direction'), '')}")
                pr = st.get("progress") or {}
                bits = [f"{n} {int(pr[k] * 100)}%" for k, n in (("hold", "κράτημα"), ("eyes", "μάτια"),
                                                                ("dwell", "παραμονή")) if pr.get(k)]
                self.detail.config(text=" · ".join(bits) + f"   ({st.get('fps', 0):.0f} καρέ/δευτ.)")
            cal = st.get("calibration")
            if cal is not None and getattr(self, "calibrating", False):
                self.calibrating = False
                if cal:
                    self.prefs.update(thresholds=cal["thresholds"], first_run=False)
                    S.save(self.prefs)
                    self.did.config(text="Η βαθμονόμηση ολοκληρώθηκε.")
                else:
                    self.err.config(text="Η βαθμονόμηση δεν έγινε: δεν φάνηκε αρκετά το πρόσωπο. Ξαναδοκίμασε.")
            if st.get("did") and time.monotonic() - st.get("did_at", 0) < 1.5:
                self.did.config(text=st["did"])
            self.pause_btn.config(text=f"Συνέχεια ({STOP_KEY})" if st.get("paused") else f"Παύση ({STOP_KEY})")
        if self.w.error and hasattr(self, "err") and self.err.winfo_exists():
            self.err.config(text=self.w.error)
            self.dot.config(fg=MUTED)
        if self.w.is_alive() or self.w.error:
            self.root.after(60, self.tick)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="FacePilot")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--demo")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    from outputs import RecordingOutput, SystemOutput
    from tracker import ReplayTracker, Tracker, resource
    if a.check:
        # Build smoke test: exit code only (a windowed .exe has no console, and must not pop up a dialog).
        try:
            from mediapipe.tasks import python as mpp
            from mediapipe.tasks.python import vision
            opts = vision.FaceLandmarkerOptions(base_options=mpp.BaseOptions(model_asset_path=str(
                resource("face_landmarker.task"))), running_mode=vision.RunningMode.IMAGE, output_face_blendshapes=True)
            vision.FaceLandmarker.create_from_options(opts).close()
        except Exception as e:                      # noqa: BLE001: reported through the exit code + a file
            (S.folder() / "check-error.txt").parent.mkdir(parents=True, exist_ok=True)
            (S.folder() / "check-error.txt").write_text(repr(e), encoding="utf-8")
            return 1
        if sys.stdout:
            print(f"FacePilot {VERSION}: model OK")
        return 0
    prefs = S.load()
    dry = a.dry_run or bool(a.demo)
    root = tk.Tk()
    try:
        tracker = ReplayTracker(a.demo) if a.demo else Tracker(prefs["camera"])
    except Exception as e:
        root.withdraw()
        from tkinter import messagebox
        messagebox.showerror("FacePilot", str(e))
        return 1
    ctl = Controller(tracker, RecordingOutput() if dry else SystemOutput(), prefs, key_poll=windows_key_poll())
    worker = Worker(ctl)
    App(root, worker, prefs, dry)
    worker.start()
    root.mainloop()
    worker.running = False
    return 0


if __name__ == "__main__":
    sys.exit(main())
