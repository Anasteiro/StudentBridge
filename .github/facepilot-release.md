**FacePilot** controls the whole computer with head movement and facial gestures, through an ordinary webcam.
It is the motor-accessibility part of [StudentBridge](https://github.com/Anasteiro/StudentBridge), 1st place at EKPATHON 2026.

| System | File |
|---|---|
| Windows 10/11, 64-bit | `FacePilot-Windows-x64.exe` (portable, no installer) |
| macOS, Apple Silicon (M1 or newer) | `FacePilot-macOS-arm64.zip` (unzip, then move FacePilot to Applications) |
| Ubuntu 22.04 or newer, x86_64, X11 session | `FacePilot-Linux-x86_64.AppImage` (`chmod +x`, then run) |

**First launch.** The apps are not code signed yet, so the system asks once:
- Windows: SmartScreen → *More info* → *Run anyway*.
- macOS: right-click FacePilot → *Open* → *Open*. If macOS still refuses, open *System Settings → Privacy & Security* and choose *Open Anyway*. Then allow **Camera** and **Accessibility** when asked.

**What it does.** Head movement moves the pointer; winks, eyebrows and mouth gestures click, double-click, scroll and open an on-screen keyboard. Every gesture can be calibrated to the person using it. Optional eye tracking.

**Privacy.** Everything runs on the computer. The camera image is never stored or sent anywhere, and the build fails if an analytics client is found in the package.

Every file below was built and self-tested by this repository's CI from the tagged source. Checksums: `SHA256SUMS.txt`.
