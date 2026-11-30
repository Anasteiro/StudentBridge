# FacePilot · 30-Second Hands-Free Demo Path

Exact pitch script for showing hands-free lecture control in StudentBridge without touching the mouse or keyboard, plus stage lighting and recovery notes.

## 1. Before you step on stage (60 s prep)
1. **Verify local files are present** (no internet needed):
   - Open `http://127.0.0.1:8100/settings` → section **FacePilot**.
   - Confirm there is no warning «Λείπουν τα αρχεία του μοντέλου» (`/facepilot/models/face_landmarker.task` and `/facepilot/vendor/tasks-vision/` are served from `127.0.0.1`).
2. **Keep FacePilot OFF before starting the demo** so the judges see that the camera is **never** requested until the student explicitly enables it.
3. **Positioning & lighting**:
   - **Distance:** 50–70 cm from the webcam, camera roughly at eye level (avoid steep upward laptop tilt, which hides brow movement).
   - **Light:** even front light on the face. Avoid bright window/projector backlight directly behind your head.
   - **Glasses:** slight downward angle (5–10°) eliminates lens glare so left/right winks and 0.5 s eye-close register cleanly.
   - **Speech safety:** FacePilot's jaw+mouth talking filter suppresses accidental triggers while you explain the demo out loud; still pause briefly (~0.5 s) before making each intentional gesture.
4. **Optional pre-calibration (10 s):** if stage lighting is unusual, enable FacePilot once in Settings, click **«Προσαρμογή στο πρόσωπό μου»** (~10 s, 3 plain Greek steps), confirm it saves `thresholds` to the local profile, then turn FacePilot back OFF before the pitch starts.

---

## 2. The 30-second pitch sequence (exact order)

| Time | Screen | Action / Gesture | What the judges see |
|---|---|---|---|
| **0:00–0:06** | `/settings` | Turn ON **«Ενεργοποίηση FacePilot»** (click once or press `Space`). | Browser asks for camera permission **only now**. The bottom-left HUD appears immediately with the red dot and **«Κάμερα ενεργή · FacePilot»** + **«Διακοπή»** button. Say: *"Όλα τρέχουν μέσα στη σελίδα· κανένα καρέ δεν φεύγει από τον υπολογιστή."* |
| **0:06–0:11** | `/workspace/<lesson>` | Switch to the already-open study space tab (hands off the laptop from here on). | HUD stays visible at bottom-left (`Κάμερα ενεργή · FacePilot`). |
| **0:11–0:15** | Workspace | **Close both eyes cleanly for 0.5 s** (`play-pause`). | HUD flashes **«Αναπαραγωγή / παύση»**; lecture video/captions start playing (or pause). |
| **0:15–0:20** | Workspace | **Pull mouth right**, then **pull mouth left** (`next` → `prev`). | HUD shows **«Επόμενο»** / **«Προηγούμενο»**; lecture jumps forward/back one caption cue and highlights the matching notes block. |
| **0:20–0:25** | Workspace | **Open jaw** for ~0.8 s (`scroll-down`), then **raise eyebrows** for ~0.8 s (`scroll-up`). | HUD progress ring fills and shows **«Κύλιση κάτω»** / **«Κύλιση πάνω»**; the notes pane scrolls smoothly hands-free. |
| **0:25–0:28** | Workspace | **Left wink** (`select`, on a focused target such as «Νοηματική» or «Προσαρμοσμένες σημειώσεις»). | HUD shows **«Επιλογή»**; focused control toggles without touching the mouse. |
| **0:28–0:30** | Workspace | Press **`Esc`** once (or **`Alt+X`**, or click **«Διακοπή»** on the HUD). | Camera tracks stop immediately, webcam LED turns off, HUD disappears, and FacePilot switches back to **ανενεργό** in the profile. |

---

## 3. Gesture reference (all pages)
- **Mouth pulled right / left** → `next` / `prev` (workspace: next/previous caption cue when captions exist, otherwise walks `[data-sb-target]` controls; all other pages: walks `[data-sb-target]` in reading order with visible focus ring).
- **Eyebrows raised (hold)** → `scroll-up` (workspace: scrolls notes up; other pages: scrolls page up).
- **Jaw open (hold)** → `scroll-down` (workspace: scrolls notes down; other pages: scrolls page down).
- **Both eyes closed (0.5 s)** → `play-pause` (workspace: play/pause lecture; live page: start/stop live mic).
- **Left wink** (or dwell mode) → `select` (clicks focused target).
- **Right wink** → `back` (closes overlay / returns focus to main heading without stopping FacePilot).
- **Pause without closing camera:** **`Alt+P`** or HUD **«Παύση»**.
- **Immediate stop (closes camera tracks):** **`Esc`**, **`Alt+X`**, or HUD **«Διακοπή»**.

## 4. Stage recovery tips
- **Too sensitive / jittery under projector light:** press `Alt+P` to pause, or open `/settings` → **«Προσαρμογή στο πρόσωπό μου»** (10 s) or slide **Ευαισθησία** slightly left.
- **No webcam or blocked permission:** FacePilot shows «Η κάμερα δεν ξεκίνησε» cleanly; the exact same `sb:command` contract works via keyboard (`J`, `K`, `Space`, `A`, `S`, `Q`, `Esc`) with zero page changes.
- **Privacy proof for judges:** open DevTools → Network tab while FacePilot is active — zero requests leave `127.0.0.1` (`onlyLocal()` refuses any non-`/facepilot/` URL).

---

## 5. FacePilot Desktop (whole-PC app, < 3 minutes on a fresh account)
1. **Download:** open `/settings#fp-desktop` (also linked from onboarding under «Κινητικά / χωρίς χέρια») and download `FacePilot-win64-<ver>.zip` from `127.0.0.1` (SHA-256 shown on the page).
2. **Unzip & first run:** right-click → *Extract All*, open `FacePilot.exe`. Because the local build is unsigned, Windows SmartScreen warns once → **More info** → **Run anyway**.
3. **5-second calibration:** click **«Ξεκίνα τη βαθμονόμηση»**, look relaxed at the screen for 5 s without speaking, then choose **Ποντίκι** (mouse cursor) or **Πλήκτρα** (arrow/Enter/Space keys).
4. **Stop anytime from any program:** press **`F9`**, click the big Stop button in the always-on-top window, or push the mouse pointer into any screen corner (emergency failsafe).
