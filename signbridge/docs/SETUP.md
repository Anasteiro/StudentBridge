# Setup: from zero to a signing character

About 20 minutes, most of it waiting for downloads. You need about 6 GB of free disk space and Google Chrome.

- [Windows](#windows)
- [Mac](#mac)
- [Getting the sign library (the data zip)](#the-data-zip)
- [Optional extras](#optional-extras): better speech, the language model, the Chrome extension
- [For developers: tests and building](#for-developers)
- [When something goes wrong](#when-something-goes-wrong)

---

## Windows

### 1. Python (once)
1. Go to <https://www.python.org/downloads/> and download **Python 3.12**.
2. Run the installer. **On the first screen, tick "Add python.exe to PATH"**, then click *Install Now*.
   *(Forgot to tick it? Run the installer again, choose Modify, and tick it.)*

### 2. The code
- **Easiest:** on the repo page, click the green **Code** button → **Download ZIP**. Unzip it somewhere simple, like `C:\signbridge` or your Desktop.
- **Better, if you'll change code:** install [GitHub Desktop](https://desktop.github.com), sign in, then **File → Clone repository** → `Anasteiro/StudentBridge`. You can then pull everyone's updates with one click. [CONTRIBUTING](CONTRIBUTING.md) explains the rest.

### 3. Install (once)
Open the `server` folder and double-click **`setup.bat`**. A black window installs everything (3–10 minutes). If you have an NVIDIA graphics card, it also installs the GPU libraries. Wait until it says **Done!**

> Windows may say "Windows protected your PC". Click **More info → Run anyway**. These are plain text scripts; you can open any `.bat` in Notepad to see what it does.

### 4. Install the sign library
Download the data zip (see [The data zip](#the-data-zip)), then double-click **`server\install_data.bat`** and drag the zip into the window. Press Enter.

### 5. Start (every time)
Double-click **`server\start.bat`**. The first run downloads the speech model (~0.5 GB, or ~3 GB with an NVIDIA card). When you see `SignBridge is running. Open http://localhost:8000`, open that address in Chrome.

**Leave the black window open** while you use the app. Closing it stops SignBridge.

### 6. Try it
On <http://localhost:8000>:
- **Κείμενο**: type *Γιατί δεν ήρθες χθες;* and press Enter. Watch the order: ΕΡΧΟΜΑΙ ΟΧΙ ΧΘΕΣ ΓΙΑΤΙ, with a headshake.
- **Ζωντανά**: allow the microphone and speak Greek. Grey words are still being decided; signs follow a phrase or two behind.
- **Αρχείο / YouTube**: a lecture file or link. It's transcribed first, then played in sync.

---

## Mac

1. Install Python 3.12 from <https://www.python.org/downloads/macos/>.
2. Get the code as in step 2 above.
3. In Finder open `server`, double-click **`setup.command`**. If macOS refuses, **right-click → Open → Open**. If nothing happens at all, open Terminal, type `chmod +x ` (with a space), drag all the `.command` files from `server` into the window, press Enter and try again.
4. Double-click **`install_data.command`** and drag the data zip in.
5. Double-click **`start.command`** each time.

Speech runs on the Mac's processor (no NVIDIA card), so it's slower. For better live accuracy, add a free Groq key (see [Optional extras](#optional-extras)).

---

## The data zip

The library of recorded signs isn't in git (why: [DATA.md](DATA.md)). It comes as one file, `SignBridge_data_YYYY-MM-DD.zip`:

1. On the repo page, open **Releases** (right-hand column) → the newest **data-…** release → download the zip under *Assets*. If it's not there, use the private Drive link pinned in the team chat.
2. Run `install_data.bat` / `install_data.command` and drag the zip in. Your current `server/signs` folder is copied to `server/backups/` first, so nothing is lost.
3. Restart `start.bat`.

**How to tell it worked:** type *βιβλιοθήκη* on the demo page. The character should move. If you see a card saying *χωρίς εγγραφή ακόμα* ("no recording yet"), the data isn't installed.

**"This is not a SignBridge data zip (no DATA_MANIFEST.json)"?** Use the original `SignBridge_data_<date>.zip` exactly as downloaded. Installing also works if the zip was re-compressed by Finder/Windows, or if Safari/Finder already unzipped it into a `SignBridge_data_<date>` folder (drag that folder in instead). If it still fails, the message lists what is inside the file you dragged in.

To check what's inside a zip without installing it:
`server\.venv\Scripts\python.exe tools\data_pack.py info SignBridge_data_….zip`

---

## Optional extras

### Better speech recognition
Edit `server\settings.txt` (created on the first start; it's yours and is never uploaded):
- `GROQ_API_KEY=` + a free key from <https://console.groq.com/keys>: the most accurate option on any PC. Audio then goes to Groq's servers, so say so when you demo it.
- `ENGINE=local`: never use the internet.
- `VOCABULARY=γράφος, κορυφή, αλγόριθμος`: course words Whisper should spell right.

### The Greek language model (Krikri)
Fills some fingerspelled words with existing signs. It needs about 6 GB and is optional. Run `server\llm.bat` once, then set `LLM=auto` in `settings.txt`. Leave it `off` for reproducible measurements.

### The Chrome extension (for Delos)
1. Chrome → `chrome://extensions` → turn on **Developer mode** (top right).
2. **Load unpacked** → choose the `extension` folder.
3. Pin SignBridge from the puzzle icon.
4. With `start.bat` running, open a Delos lecture, click the icon → **● Έναρξη σε αυτή την καρτέλα**, then press play.

**Quick test without a Delos account:** open any Greek-speaking YouTube video (a news clip or a lecture), click the SignBridge icon → **● Έναρξη σε αυτή την καρτέλα**, press play. A panel appears on the page: captions first (grey = not final yet), then the character signs each finished phrase, a few seconds behind. Stop with **■ Διακοπή**.

- The extension listens to the **tab's sound**, not your microphone, so the video must have sound and must not be muted.
- It talks only to `http://localhost:8000`, so `start.bat` must be running on the same PC.
- Nothing happens? Check the black start.bat window for errors, then reload the extension in `chrome://extensions` (circular arrow).
- If you change files in `extension/`, press that reload arrow; Chrome doesn't pick changes up by itself.

---

## For developers

### Run the tests
From the project folder (Windows):
```
server\.venv\Scripts\python.exe -m pip install -r server\requirements-dev.txt
server\.venv\Scripts\python.exe -m pytest -q server\tests
```
Mac: the same with `server/.venv/bin/python`. Expect `300+ passed`.

The tests modify one small file while they run; put it back afterwards:
```
git checkout server/signs/meta/smplx_import.json
```

### The 3D character code
`avatar-src/` is the source; the browser loads the **built** files in `web/` and `extension/`. After you change anything in `avatar-src/`:
```
cd avatar-src
npm install          (once; needs Node.js 20+ from https://nodejs.org)
npm test             (57 tests)
npx esbuild avatar.js --bundle --format=iife --minify --outfile=../web/avatar.bundle.js
```
The exact build commands for each bundle are listed in [THIRD_PARTY.md](../THIRD_PARTY.md).

### Measure the language part
```
server\.venv\Scripts\python.exe tools\eval\phase5\gloss_eval.py --split dev
server\.venv\Scripts\python.exe tools\eval\phase5\demo_run.py
```
Use `--split dev` while you work. **Don't use `--split test`** unless the team agrees it's time for the one final measurement ([CONTRIBUTING](CONTRIBUTING.md#measuring)).

---

## When something goes wrong

| What you see | What to do |
|---|---|
| `python is not recognized` | Python isn't on PATH: reinstall and tick "Add python.exe to PATH". |
| setup.bat stops with red text | Run it again (a download may have failed). Still red? Screenshot it into the team chat. |
| The page doesn't open | Is the black start.bat window still open and saying *running*? Use `http://`, not `https://`. |
| The character never moves, only cards | The data zip isn't installed (see above). |
| Live mic does nothing | Chrome must be allowed to use the mic (lock icon in the address bar). Try **Κείμενο** first. |
| YouTube fails | setup.bat installs Deno for YouTube. If that failed, install it from <https://deno.com> and restart. |
| Anything else | Run **`server\selftest.bat`**: it checks each part on its own and prints OK / FAILED / STUCK. Send a screenshot. |

Every other feature and tool: [MANUAL.md](MANUAL.md).
