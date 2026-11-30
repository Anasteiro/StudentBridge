# FacePilot

Hands-free control with face expressions. Two forms:

| | Where | Status |
|---|---|---|
| **Desktop app** | [`../facepilot_app/`](../facepilot_app/): Windows, macOS and Linux app that controls the whole computer | released (see Releases) |
| **In StudentBridge (browser)** | `src/` | a faithful port of the same gestures, as `sb:command` actions |
| **Original prototype** | `legacy/`: the first Python version the gestures were tuned on | kept for reference |

## Gestures (from the original)
| Face | Desktop app | In StudentBridge (default) |
|---|---|---|
| mouth pulled right / left | cursor right / left | next / previous |
| eyebrows up | cursor up | scroll up |
| jaw open | cursor down | scroll down |
| left wink | left click | select |
| right wink | right click | back |
| both eyes closed 0.5 s | double click | play / pause |

Thresholds and timing: `legacy/src/gesture_detector.py`. Model: Google MediaPipe Face Landmarker
(`models/face_landmarker.task`, Apache-2.0; downloaded by setup, not stored in git).

## Run the desktop app
```
cd facepilot/legacy
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp ../models/face_landmarker.task src/
.venv/bin/python src/main.py        # Q quits; move the real mouse to a screen corner to stop (failsafe)
```
macOS asks for Camera and Accessibility permission the first time.

## Privacy
The camera picture is processed on this computer and never stored or sent anywhere.
