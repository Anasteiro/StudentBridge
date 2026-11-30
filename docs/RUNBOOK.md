# RUNBOOK: from a clean Windows PC to the demo

For the owner and whoever runs the demo laptop. Windows first; Mac uses the `.command` files of the
same name. Every step says how you know it worked.

## 0. What you need
- Windows 10/11, ~25 GB free, internet for the install only. An NVIDIA GPU makes captions fast (Whisper large-v3);
  without one, Whisper "small" runs on the CPU (slower, lower quality).
- Python 3.12 (python.org installer, 64-bit), Git, Node.js LTS. `setup.bat` stops with a link if one is missing.
- The code: `Anasteiro/StudentBridge`. The sign library is licensed data shared within the team only.

## 1. Install (once, ~15 min)
```
git clone https://github.com/Anasteiro/StudentBridge.git studentbridge
cd studentbridge
setup.bat
```
Installs the platform (ClearNotes), SignBridge, the avatar code, FacePilot's offline files (MediaPipe +
`face_landmarker.task`, downloaded once from Google's model storage) and the optional Greek voice.
**Worked when** it ends with "Done" and the check lists no ✗.

## 2. Sign library (private data, never in git)
The library (`SignBridge_data_….zip`) is shared within the team only; it is not published. With the zip, run
`signbridge\server\install_data.bat` and drag the zip into the window. Your current signs are backed up first
(`signbridge\server\backups\`). **Worked when** `signbridge\server\signs\library.json` exists.
Licence: team-internal / non-commercial only ([LICENCES.md](LICENCES.md) §3). Never upload it anywhere public.

## 3. Local AI (optional but needed for adapted notes and checked answers)
Install Ollama (ollama.com/download), then `platform\server\llm.bat` (pulls Krikri 8B, ~5 GB, once).
Without it everything still works: ClearNotes shows presentation-only profiles and «Ρώτα τη διάλεξη» returns the
lecture's own passages instead of a written answer, and both say so.

## 4. Start
Double-click **`start.bat`** (repo root). It opens SignBridge (:8000) in its own window, starts the platform (:8100)
and, once everything answers, prints in Greek what works and what is missing, then opens the browser.
- `✓` lines: ready. `○` lines: optional part missing, with the fix in the same line. `✗`: something failed: read
  the «SignBridge» window or the platform window for the error.
- Stop: close the two windows.

## 5. Before the demo (day of the presentation)
1. Tests green on the machine: commands in docs/PRINCIPLES.md (Windows: `.venv\Scripts\python`).
2. Start once with Wi-Fi ON so Uniflix lists and the lecture video address are fresh, open the two demo lectures
   once (notes cache warms in the background at start).
3. Then **turn Wi-Fi off** and walk the golden path. Everything except the Uniflix video itself must
   work; `platform/server/tests/test_offline.py` proves the server side.
4. Projector: 1280×720, theme and font size from Settings. FacePilot: calibrate in the room's light.
5. Have a backup screen recording ready.

## 6. When something goes wrong
| You see | Do |
|---|---|
| «Νοηματική: δεν απαντά» | look at the SignBridge window; usually a port in use: close the other copy, `start.bat` again |
| «λείπει η βιβλιοθήκη νοημάτων» | step 2 |
| «Τοπικό AI: δεν τρέχει» | start Ollama (tray icon) or skip: the demo works without it, honestly labelled |
| Captions slow / no GPU | expected on CPU; pre-generate captions for the demo lectures the day before |
| Uniflix video does not play | the signed video address expired: reopen the lesson (the server refreshes it); no internet → show the captions/notes/signer, say the video streams from the university |
| Port 8100/8000 in use | another StudentBridge is running: close its windows (or `netstat -ano | findstr :8100` → end that PID) |
| Need a clean slate | Settings › «Διαγραφή όλων των δεδομένων μου» (keeps the program, removes personal data) |

## 7. Verified so far
- Clean clone of `lane/core` (no venv, no data in the clone; existing venvs used): platform 171 pass,
  web 17 pass, FacePilot 23 pass, SignBridge 346 pass / 1 fail (a number-sign test that needed the private data;
  fixed → 347 pass, 0 fail without data). Full `setup.bat` on a fresh Windows account: **not yet run**; do it before the freeze (step 1–4,
  note the times here).

## 8. Incidents
- **SignBridge exited silently** (exit code 0xC0000409, a native fail-fast) when a live-mode client
  connected while a test job was replaying 1,162 signs in headless Chrome and Krikri held 6 GB of the 12 GB GPU. Not
  reproducible without that extra GPU load (live mode connected and ran fine minutes later). Since then `start.bat`
  restarts SignBridge automatically (3 s, up to 20 times). On demo day: no evaluation jobs running; check
  `nvidia-smi` shows ≥ 4 GB free before going on stage.
