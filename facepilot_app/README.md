# FacePilot

FacePilot uses facial landmarks and gestures to control the pointer and keyboard.
The source entry point is `src/main.py`; the required face-landmarker model is
`src/face_landmarker.task` (not in git: run `python facepilot/setup.py` from the repo root,
then copy `facepilot/models/face_landmarker.task` into `facepilot_app/src/`).

## Run from source

Use Python with the project dependencies installed:

```sh
python -m pip install -r requirements.txt
python src/main.py
```

## Build the macOS app (Apple Silicon)

Build on an Apple Silicon Mac with native arm64 Python 3.12. The script creates
an isolated environment at `.build/macos-arm64-venv`, installs the application
requirements and pinned PyInstaller tooling, and packages the app with the
checked-in spec:

```sh
./scripts/build_macos.sh
```

The resulting app is `dist/FacePilot.app`. To launch it:

```sh
open dist/FacePilot.app
```

The PyInstaller tool versions are pinned in `requirements-macos-build.txt`.
Runtime package versions follow the existing `requirements.txt`; they are not
fully locked, so this setup does not guarantee bit-for-bit identical builds.
Without `FACEPILOT_CODESIGN_IDENTITY`, the default build is ad-hoc signed and
not notarized. macOS may show a Gatekeeper warning; the build does not bypass
that warning or modify system security settings.

### Stable local signing for Accessibility

Ad-hoc signatures change with each build, so macOS may not recognize the app as
the same Accessibility client after rebuilding. For local development, create a
persistent self-signed code-signing identity in Keychain Access:

1. Open **Keychain Access → Certificate Assistant → Create a Certificate**.
2. Name it `FacePilot Local Signing`, choose **Self Signed Root** and
   **Code Signing**, then save it to the login keychain.
3. Open the certificate in Keychain Access, expand **Trust**, and set
   **When using this certificate** to **Always Trust**. This trusts only this
   local signing certificate on this Mac.
4. Confirm it appears as a valid identity in
   `security find-identity -v -p codesigning`. Use the identity's hash shown
   before its name; this avoids ambiguity if duplicate names exist.
5. Build using that identity hash:

   ```sh
   FACEPILOT_CODESIGN_IDENTITY="<identity-hash>" ./scripts/build_macos.sh
   ```

After building, remove the old FacePilot entry from **System Settings → Privacy
& Security → Accessibility**, add the new `dist/FacePilot.app`, enable it, then
quit and reopen the app before using **Recheck**. This local identity is not a
Developer ID and does not notarize the app or make it trusted for distribution
to other Macs. The local bundle uses the Hardened Runtime entitlements
`com.apple.security.device.camera` (required for camera access) and
`com.apple.security.cs.disable-library-validation` (so macOS can load bundled
Python and MediaPipe libraries signed with this self-signed identity). The
second entitlement weakens library validation; do not treat this as a
notarized distribution build. macOS may bind privacy approvals to the exact
signed build, so remove and re-add FacePilot in Accessibility after rebuilding
if it still reports access as unavailable.

## Build a Linux AppImage (x86_64)

The Linux package is built separately from the macOS app. Build it on an
x86_64 Linux system with native Python 3.12, `binutils` (`objdump`), and
`appimagetool` from [AppImageKit](https://github.com/AppImage/AppImageKit/releases):

```sh
./scripts/build_linux.sh
```

The script uses a separate virtual environment and PyInstaller spec, includes
the face-landmarker model and MediaPipe Linux native library, and creates
`dist/FacePilot-x86_64.AppImage`. The current intended build baseline is Ubuntu
22.04 x86_64; other distributions and older releases still need testing.
AppImage execution may require the distribution's FUSE 2 compatibility package.
The Qt X11/XCB platform plugin also needs the host's X11/XCB runtime libraries;
minimal installations may need packages such as `libxcb-cursor0`,
`libxkbcommon-x11-0`, and `libegl1`.

Full pointer and keyboard control on Linux currently relies on X11. Wayland
input injection is not supported or verified. The user's account must also have
access to the webcam device (typically `/dev/video*`).

## Build a Windows standalone executable (x64)

Build on Windows 10/11 x64 with Python 3.12 x64 and the Windows Python
launcher. PyInstaller must run on Windows; the Windows executable cannot be
built from macOS or Linux.

Open PowerShell in the project directory and run:

```powershell
.\scripts\build_windows.ps1
```

The script creates an isolated build environment and produces the single-file
application at `dist\windows-x86_64\FacePilot.exe`. It bundles the Face
Landmarker model and MediaPipe's Windows native DLL. First launch takes longer
because PyInstaller extracts the bundled files to a temporary directory.
Runtime package versions follow `requirements.txt`, so builds are not
bit-for-bit reproducible. The executable is unsigned; Windows SmartScreen may
show a warning.

Allow desktop applications to use the webcam under **Settings → Privacy &
security → Camera**. FacePilot uses Windows input APIs for mouse and keyboard
actions and does not require Linux/X11 libraries. For the virtual keyboard's
EN/EL key, enable both **English (US)** and **Greek** under **Settings → Time
& language → Language & region**; the layout request goes to the currently
focused application without activating the keyboard overlay.

## Camera and Accessibility permissions

macOS requests camera access when FacePilot first uses the camera. Allow it in
the system prompt, or enable it under **System Settings → Privacy & Security →
Camera**. The app includes both the required camera usage description and
Hardened Runtime camera entitlement. If a previous denied decision remains,
reset only FacePilot's camera decision, then reopen the app:

```sh
tccutil reset Camera com.facepilot.app
```

FacePilot may need Accessibility access to send pointer or keyboard input.
Use **Request access** in the app, then add FacePilot under **System Settings →
Privacy & Security → Accessibility** if prompted. Recheck the permission in the
app after changing it. This access is granted separately by the user; the app
does not grant it automatically.

FacePilot does not monitor global keyboard or mouse events, so it does not
request **Input Monitoring** access. Its mouse and keyboard actions are output
events, not input monitoring.

On macOS, the virtual keyboard is a floating, non-activating overlay that
joins other Spaces and full-screen apps. Its keys and labels are drawn natively
in Qt with antialiasing, avoiding the blur of a low-resolution bitmap when
scaled on Retina displays. It uses 82% opacity. Showing it should not change the
active app, so injected keystrokes continue to go to the app that had focus.
The camera preview adds a glowing face mesh, eye-iris accents, and a subtle
tracking scanline; these are rendered after gesture and pointer processing.
The desktop preview omits OpenCV debug text; status and metrics remain in the
dashboard. The virtual keyboard's **EN/EL** key switches between enabled
English (US/ABC) and Greek macOS input sources. Both layouts must be enabled
under **System Settings → Keyboard → Text Input**.

The **Gestures** tab saves validated action mappings, activation thresholds,
sensitivity, movement stabilization, wink duration, double-click hold, and
click cooldown separately from accessibility profiles. It reuses the camera
preview for live detection feedback and offers a dry-run that displays mapped
actions without moving the pointer or sending clicks. Available inputs are the
model's mouth-left/right blendshapes, combined brow raise, jaw opening, winks,
both-eyes-held-closed, and smile. The current model does not provide independent
cheek/eyebrow-side gestures or neutral-pose calibration.

## Accessibility settings

The desktop app's **Accessibility** tab has persistent, independently editable
profiles (Default, Dyslexia-friendly, ADHD-friendly, and High contrast). Users
can create, duplicate, rename, delete, switch, and reset profiles. Changes are
saved with Qt's `QSettings` and update a live preview immediately.
The desktop UI shares design tokens for a refined deep-navy palette, typography,
spacing, card surfaces, controls, navigation, and interaction states. Dashboard,
control settings, accessibility, dialogs, and the virtual keyboard use the same
visual language. Light appearance remains available as a user-selected theme.

The Default profile uses the polished dark appearance and 13 px text for
everyday use; high contrast is off unless explicitly selected. The Dyslexia-friendly
profile starts with 18 px text, wider letter and word spacing, and a warm
paper-like background, while keeping the shared layout. ADHD-friendly keeps the
Default palette, uses roomier controls, and hides secondary camera metrics. High
contrast is an explicitly selected alternative
with a bright white canvas, dark text, stronger borders, and blue focus
highlights. These are editable starting points, not locked disability modes.

All profiles can adjust font size (in pixels) and installed font family, letter
and word spacing, system/dark/light theme, custom text and background colors,
content density, and control size. Installed dyslexia-oriented fonts are offered
when available; FacePilot does not bundle third-party fonts. Font size and colors
also affect the virtual keyboard, and larger controls increase its dimensions.

FacePilot has no long-form reader or task/notification system, so text-to-speech,
reading ruler, simplified reading mode, and task breakdown are not exposed as
nonfunctional settings. The selected font family applies to Qt interface text;
the floating keyboard uses its own system typeface.

## Icon

`assets/FacePilot.svg` is the editable placeholder artwork. The app bundle uses
`assets/FacePilot.icns`, the corresponding macOS icon asset.
