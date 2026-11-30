> **This is the full feature manual** (every page, every `.bat`, every setting). New here? Start with the [README](../README.md) and [SETUP](SETUP.md). Where this manual says "unzip `signbridge.zip`", read "clone or download this repository".

# SignBridge: Greek speech → Greek Sign Language (proof of concept)

New in v0.3: **sign → text** (fingerspell Greek letters to the webcam), the character can
**fingerspell all 24 Greek letters**, and a Bonzi-style **buddy mode** for the extension.

Earlier, in v0.2: a **3D signing character** (like a friendly desktop buddy) that performs recorded signs,
with swappable characters and a **sign recorder** that turns a webcam or sign videos into character signs.

Parts:
- **server/**: a Python program on your PC. Whisper turns Greek speech into text, and the matcher turns the text into signs.
- **web/**: a demo page (file upload, YouTube link, live microphone, typed text).
- **web/recorder**: record signs for the character, from a webcam or from sign-language video files.
- **extension/**: a Chrome extension that adds a floating sign panel to any lecture page, such as Delos.

Everything runs on your own PC. No audio is sent to the internet.

---

## Speech recognition accuracy (server\settings.txt)

SignBridge picks the best engine it can, and the page shows which one is in use:

1. **Groq cloud, Whisper large-v3**: the most accurate on any PC. Get a free key at
   https://console.groq.com/keys (no card), paste it after `GROQ_API_KEY=` in `server\settings.txt`,
   restart start.bat. Audio is sent to Groq, so mention this when you present it.
2. **NVIDIA GPU, Whisper large-v3**: offline and about as accurate. setup.bat installs the GPU
   libraries; the first start tests the card and downloads the model (~3 GB).
3. **CPU, Whisper small**: offline but noticeably less accurate for Greek.

Add course words to `VOCABULARY=` in settings.txt so they are spelled correctly.

## If something doesn't work

- Run **server\selftest.bat**. It checks each part of the speech pipeline separately and times it,
  and prints OK, FAILED or STUCK for each step. Send the screen to whoever is helping you.
- **measure.bat** (in `signbridge\server`): double-click it to find out how much of a real
  Greek lecture the character can actually sign, and which missing signs cost the most time.
  It checks the built-in test file first, then asks for a YouTube link. Writes `worklist.json`
  and `measured.json` into the signbridge folder.
- The black start.bat window prints what the server is doing (each transcribed sentence, errors).
- **YouTube** downloads need a JavaScript runtime since late 2025: setup.bat installs **Deno**
  with winget. If it fails, install Deno from https://deno.com (Node.js also works), then restart start.bat.
- Optional settings (set before start.bat): `WHISPER_MODEL=base` (faster, less accurate),
  `WHISPER_BEAM=5` (slower, a bit more accurate), `SIGNBRIDGE_VAD=0` (turn off the voice detector).

## On a Mac (instead of steps 1-3 below)

1. Install Python 3.12 from https://www.python.org/downloads/macos/ (needed once).
2. In Finder open the `server` folder. Double-click **setup.command**. If macOS says it can't be opened, right-click it, choose **Open**, then **Open** again. If nothing happens, open Terminal, type `chmod +x ` (with a space), drag the `server` folder's `.command` files into the window, press Enter, then try again.
3. Double-click **start.command** each time (it opens the page for you). **selftest.command** and **feeder.command** work the same way.
4. Use Google Chrome. Speech recognition runs on the Mac's processor (slower than an NVIDIA card), so for the best accuracy put a free Groq key in `server/settings.txt`.

What runs where: the hand tracking runs in the browser and uses the Mac's graphics chip. Speech on Windows laptops without an NVIDIA card also uses the processor, or Groq.

## Better hand tracking (works on any Windows 11 laptop and any Mac)

The first time the server starts it downloads a hand model (RTMPose-hand, about 50 MB, Apache-2.0) once. It runs inside the browser:
it uses the laptop's graphics chip (Intel, AMD, NVIDIA or Apple) through WebGPU and falls back to the processor if there is none, so no NVIDIA card and no extra install is needed.
Every page that tracks hands (sign to text, recorder, feeder) now combines MediaPipe (depth) with RTMPose (sharper finger positions), looks again with a zoomed crop on small hands, and smooths the result.
If the download fails the app keeps working with MediaPipe only; the fingerspell page says which one is running under the camera.

**Compare them on your own video: http://localhost:8000/lab.** Pick a video of someone signing (or open a camera). Red = MediaPipe, blue = RTMPose, green = the combined result the app uses. The table shows how often each finds the hand and how much the fingers jitter. A drop-down chooses the tracker for the whole app and is remembered in the browser.
This is a measurement tool: no tracker is perfect, and results depend on light, distance and the camera.

## 1. Install Python (one time)
1. Go to https://www.python.org/downloads/ and download **Python 3.12**.
2. Run the installer. **On the first screen, tick "Add python.exe to PATH"**, then click *Install Now*.

## 2. Set up the server (one time)
1. Unzip `signbridge.zip`, for example onto your Desktop.
2. Open the `signbridge\server` folder and **double-click `setup.bat`**.
   A black window installs everything (3–10 minutes). Wait until it says **Done!**, then press a key.

## 3. Start the server (every time)
1. Double-click **`start.bat`** in `signbridge\server`.
2. The first time, it downloads the speech model (~480 MB). Wait until you see
   `SignBridge is running. Open http://localhost:8000`.
3. **Leave this window open** while you use the app. Close it to stop.

## 4. Try the demo page
Open **http://localhost:8000** in Chrome:
- **Κείμενο**: type a Greek sentence and see it signed instantly. Use this as a safe fallback in the pitch.
- **Αρχείο**: pick a lecture video. It is transcribed first (about 1/4 of its length), then the signs play perfectly in sync.
- **YouTube**: paste a link to a Greek video.
- **Ζωντανά**: speak Greek into the mic. Signs appear with a ~3–5 second delay.

## Phone as a camera (no webcam needed)

On the sign→text page (and the recorder) press **📱 Κινητό ως κάμερα**. A QR code appears.

1. Put the phone on the **same Wi-Fi** as the PC (or turn on the phone's hotspot and connect the PC to it, which is the most reliable at a venue).
2. Scan the QR with the phone camera and open the link.
3. The phone shows a certificate warning, because the PC makes its own certificate. Tap **Advanced -> Proceed / Continue**. It is your own PC.
4. Tap **Έναρξη κάμερας**, allow the camera, and hold the phone sideways.
5. The PC now uses the phone's picture. Video goes straight from phone to PC, nothing is uploaded.

If Windows asks about the firewall the first time, allow **python.exe on Private networks**.
If the phone cannot open the link: the Wi-Fi may isolate devices (university and hotel Wi-Fi often do). Use a phone hotspot.

Security: from the network, only the phone page and its pairing messages are reachable. Everything else (the app, speech, your files) answers only on the PC itself.
Settings in `server\settings.txt`: `PHONE_CAMERA=0` turns it off, `HTTPS_PORT=` changes the port (default 8443).

## Feeding the character from sign datasets (feeder)

This turns folders of sign videos (SL-ReDu, the Zenodo GSL dataset, GSLL, once you have them) into signs for the character. It runs on your PC and uploads nothing.

1. Put the videos in a folder outside the project, e.g. `D:\signdata\` (one sub-folder per sign works best, or file names like `exercise_01.mp4`).
2. Double-click **server\feeder.bat**. The feeder page opens.
3. Type the folder, press **1. Σάρωση**. Check that the sign names shown look right. "Άλλα αρχεία" tells you about files that are not videos (for example skeleton data); if it lists many, check the folder.
4. Leave "Πόσα νοήματα" at 20 for a first test, press **2. Έναρξη**, and keep the tab open and visible. You can press Στοπ and continue later; finished videos are remembered.
5. Press **3. Δημιουργία νοημάτων**. For each sign the best take is kept, smoothed and added to the character. Use ▶ to watch it and **✗ Απόρριψη** to remove a bad one.
6. If it looks good, set "Πόσα νοήματα" to 0 and run again for everything.

Signs you recorded yourself in the recorder (and the letters) are never overwritten. Credit the dataset authors in the app and the pitch. Permission so far: educational use at NKUA; ask the authors again before publishing derived clips.
All processed takes are stored in `server\feeder_data\`, which is also the training material for a sign-to-text recogniser later.

### Dictionary videos you found yourself (one video per sign)
Drag the folder or zip onto **server\feed_found.bat**. Each file name is matched to a sign by a fixed table
(`tools/feed_found.py`) and copied, unchanged, to `to_record\feed\<sign id>\` - give that folder to the
feeder (steps 2-5 above, WiLoR ticked if installed). A folder named after a sign id fills exactly that sign.
With a single video per sign there is no second take to compare with, so every such sign is listed as ⚠:
watch each one with ▶ and reject what does not match its video. The standing-still start and end of a
single clip are cut automatically (`datasets.trim_idle`). Enhancing the videos first (upscale, sharpen,
denoise, brighten) was measured on 34 clips and made hand detection slightly worse, so it is not done.

### A big dataset (thousands of signs)
Drag its folder onto **server\dataset.bat** first: it reads the folder the way the feeder does and writes
`dataset_report.txt` (a few kB) - how many videos and words it holds, which of them are signs we already
know, which are signs we know but have **no recording for**, and which are new. Send that file, never the
dataset. Then feed it as usual (steps 2-5 above): the scan now puts the signs we are missing at the front
of the queue, so "Πόσα νοήματα" cuts off the least useful end instead of a random alphabetical slice.
Thousands of videos take hours, so run a few hundred first and look at them.
"Όνομα νοήματος από: αυτόματα" now decides per folder: a folder holding many different file names
(a Spread the Sign category, «Ζώα/γάτα.mp4, Ζώα/σκύλος.mp4 …») is read as one sign per FILE, while a
folder holding several takes of one sign («exercise/exercise_01.mp4 …») keeps the folder name.

## 5. Install the Chrome extension (one time)
1. In Chrome, go to `chrome://extensions`.
2. Turn on **Developer mode** (top right).
3. Click **Load unpacked** and choose the `signbridge\extension` folder.
4. Click the puzzle icon in the toolbar and **pin** SignBridge.

## 6. Use it on Delos
1. Make sure `start.bat` is running.
2. Open a lesson on Delos (or any video page).
3. Click the SignBridge icon, then **● Έναρξη σε αυτή την καρτέλα**.
4. Press play on the lesson. The panel shows captions and signs. Drag it by its top bar, and resize it from the bottom-right corner.
5. Click the icon, then **■ Διακοπή** to stop.

Tip: don't use the video's fullscreen button, because the panel is hidden in fullscreen. Use a maximized window instead.

---

## The signing character
- The character appears on the demo page and in the extension panel. Choose it from the **Χαρακτήρας** list
  (in the extension: click the icon, pick it, then press Start again).
- **Change the character:** put any `.vrm` file into `server\signs\avatars\`. It appears in the list
  automatically. On the demo page you can also pick **Δικό μου αρχείο .vrm…** to load one straight from your PC.
  Make characters in the free **VRoid Studio** (kid-friendly, adult, anything) and export as VRM.
- Every recorded sign works on **every** character, because signs are stored as bone movements, not video.

## How a spoken word finds its sign
Three steps, in order, in `server/matcher.py`:
1. the word exactly as the library lists it;
2. its **dictionary form** - so "πινάκων", "πίνακα" and "πίνακες" all reach ΠΙΝΑΚΑΣ, and irregular
   forms no suffix rule could reach ("πω" → ΛΕΩ, "είχα" → ΕΧΩ, "ήρθε" → ΕΡΧΟΜΑΙ) work too;
3. only if the word cannot be placed at all, the old suffix guess - and that guess now has to leave
   at least four characters standing.

Step 3 is deliberately last and deliberately timid: a noun or adjective ending must leave four
characters standing (so "πάρα" never reaches ΠΑΙΡΝΩ and "άλλος" never reaches ΑΛΛΑ), a verb ending
may leave three (so "πάρω", "έρθει", "δώσει" still find their verb), and a word that is itself a bare
stem ("καν") is never guessed. **When a word is understood and no sign exists, it is spelled.**

How we know it is better, and not just better on the lecture we looked at: `tools/ud_eval.py` scores
the matcher against 18,000 Greek words whose lemmas were annotated by linguists (Universal
Dependencies GDT + GUD test sets), which were not used for any tuning:

| | correct signs | wrong signs | missed (a sign existed, word spelled) |
| --- | --- | --- | --- |
| before | 2,556 | 153 (5.6%) | 449 |
| Phase 2 | 2,684 | 39 (1.4%) | 321 |
| + irregular aorists (15/11: "φτιάξουμε", "έγραψα", "μπει") | 2,711 | 40 (1.5%) | 294 |

Known remaining faults: "κανείς" ("nobody") still reaches ΚΑΝΩ; a few nouns reach the sign of their
verb (ερώτημα → ΡΩΤΑΩ). `tools/compare_matchers.py` / `server/compare.bat` lists every word where the
old and new rule disagree on any text you give it.

The Greek lemma tables ship in `server/data/el_lemma.json.gz` (330 KB). Nothing extra to install.

### Step 4 (optional): the local language model
When steps 1-3 find nothing, `server/glossify.py` can ask a local model - **Krikri** (ILSP / Athena,
Greek), run by **Ollama** - which of OUR signs a signer would use for that word in that sentence.
It is built so that it can only help:

* past 350 signs it is offered a shortlist per sentence (related words + the signs real signers use most),
  because a prompt cannot carry thousands of glosses;
* it only acts on words that would otherwise be **spelled**; a word the matcher already signs keeps its sign;
* its answer is forced (JSON schema) to be one of our glosses, "leave out" or "spell" - it cannot invent a sign;
* it is used only when it says it is **sure**; leaving a word out is allowed only for fillers ("βασικά", "λοιπόν");
* negation, question words, numbers and names are never sent to it;
* off, slow (more than `LLM_TIMEOUT` seconds), not running or nonsense -> the matcher's result, unchanged.

**Install (Mac or Windows):** install Ollama from https://ollama.com/download, then double-click
`server/llm.command` (Mac) or `server/llm.bat` (Windows). It downloads the model, measures it, and
writes three files to send back: `llm_measured.txt`, `glossify_review.txt`, `proposals.txt`.
To use it live, set `LLM=auto` in `server/settings.txt` and restart.

**Two ways to use it.** Live (`LLM=auto`), or offline only: `tools/propose_signs.py` asks the model
once for the words we spell most often, writes them as boxes to tick, and `--apply` adds the ticked
ones to the library as ordinary trigger words - then the demo needs no model at all.

**How it is measured:** `tools/eval_glossify.py` against 409 Greek sentence <-> GSL gloss pairs from
the GSL Dataset (`server/data/gsl_pairs.json`), split so that no sentence or gloss sequence appears
in two parts: examples shown to the model come from *train*, tuning uses *dev*, *test* is read once.
Final result, test split (59 sentences never looked at, run once):

| | signs found | fingerspelled time | signing time vs speech |
| --- | --- | --- | --- |
| matcher (incl. 36 model-proposed, human-approved words) | 45.8% | 58.9% | 2.99x |
| matcher + live model | 47.3% | 51.1% | 2.67x |

The live model added 7 signs, none of them wrong on review. On a Windows CPU it needs ~4 s a
sentence, so it stays off there; the approved words work everywhere without a model.

## Keeping up with the speaker (catch-up)
Speech is faster than signing, so the character falls behind. How far behind is measured in
**time** (a spelled "γαστρεντερολόγος" weighs as much as a dozen signs), and the answer is a ladder,
mildest first (`web/signplayer.js`, `sbCatchUpStep` / `sbTrim`):

| waiting | what changes |
| --- | --- |
| up to 4 s | nothing |
| up to 8 s | signs 1.3x, holds and pauses halved; words of 7+ letters we can only spell are shown as a caption |
| more | signs 1.6x, no holds; every word we can only spell is shown as a caption |
| past 16 s | whole old pieces of speech are skipped until 8 s is left - never part of one, never the one being signed, never the newest |

Letters are never sped up past 1.2x: a rushed letter cannot be read. `tools/catchup.py`
(`server/catchup.bat`) replays a transcript or subtitle file against the clock and compares the old
rule (count the signs, drop the oldest past 14) with this one; a test checks that its copy of the
policy and the player's agree. The server writes every live translation to `transcripts/live_*.srt`
with real arrival times; `catchup.bat` measures each one and `tools/best_window.py` lists the best
30-60 seconds of it for a demo.

Measured on two real lectures (15/11, first ladder): words skipped fell from 73-75% (old rule) to
38-51%, signs performed doubled - but skipping was still far too high, because only 6+ letter
words were captioned. The current ladder captions earlier; in simulation it skips about 5%.

## Sign → text (fingerspelling)
Open **http://localhost:8000/fingerspell** (also linked as 🤟 on the main page), click *Άνοιγμα κάμερας*.
- Show one Greek letter with your hand and hold it still. The green bar fills and the letter is typed.
- To type the same letter twice, change the handshape briefly. Lower your hand for a space.
- **🔊 Εκφώνηση** reads the text aloud in Greek. **✋** makes the character sign it back.
- Choose *Αριστερό* if you sign with your left hand.
- It recognises still handshapes; letters that need movement (like Ζ) are less reliable.

## Buddy mode (extension)
In the extension popup, tick **Λειτουργία «φίλου»**, then press Start. The character appears
over the page without a box, slides in from the side, and shows the captions under it.
Drag it by the small ⠿ handle.

## Recording signs for the character
Open **http://localhost:8000/recorder** in Chrome (needs internet the first time, to download the tracking models).
- **From the webcam:** click *Άνοιγμα κάμερας*. The character copies the signer live.
  Type the sign's id (e.g. `exercise`, from `library.json`), press *Εγγραφή*, perform the sign once,
  press *Τέλος*, check it with *Επανάληψη*, then *Αποθήκευση*.
- **From sign videos (e.g. a dataset):** choose many video files at once. Each file must be named
  after the sign id (`exercise.mp4`). Each one is converted and saved automatically.
- **Fingerspelling letters:** all 24 come ready-made (`letter-alpha` … `letter-omega`).
  Measured from photographs of a signer (`tools/letter_poses.json`); every letter, Ξ included, has a photograph of its own. Some handshapes (Μ/Ν hanging fingers, Ο ring, Ω cupped hand) lose depth in a single 2D photo and are approximate. Re-record any letter a signer marks as wrong, using the same id.
- If the character uses the **opposite hand** from the signer, tick *Καθρέφτης*.
- Saved signs go to `server\signs\poses\`. Have a native signer check each one.

## 3D arms and on-time playback (Phase 3)

- **3D arms from video.** The feeder now keeps each take's keypoints (`server\feeder_data\takes\<sign>\*.src.json`,
  about 110 KB per 3 s video). On *finalize*, the arms are rebuilt in 3D from them (`server/lift3d.py`: fixed bone
  lengths per signer, depth from the picture, front/back chosen over the whole clip). Each new clip records how its arms
  were made (`arm_model`); older takes are not lifted and say so. Results still enter as *pending*.
- **Playback on time.** Recorded signs are sampled 35 ms ahead and eased half as much; signs shorter than 0.8 s are
  slowed to 0.8 s and hold their last pose briefly.
- **Trial on a copy:** `server\trial.bat` makes a complete copy of the project next to this one
  (`..\signbridge_trial`) and runs it on http://localhost:8001/feeder. Feed and finalize there; option 2 prints speed,
  disk use and how many clips got 3D arms. Your real library is never touched.
- **Final test:** `server\eval.bat`, option **F**: never-used CERTH videos (subset v2 holdout), both trackers, old vs
  new arms, mirror test and avatar test. Send the files in `eval_runs\final_send`.
- Numbers and method: docs/MEASUREMENTS.md.

## Measuring the tracking and the avatar (Phase 2)
`server\eval.bat` runs the evaluation tools in `tools/eval/`. They read videos and your library and **change nothing**:
results go to `eval_runs\` (never packed, never uploaded). The first start makes a separate Python environment
(`server\.venv-eval`), so the app's own environment is not touched.

1. **Inventory** of a video folder: format, quality, framing, duplicates, labels. Licence stays *unknown* unless you know it.
2. **Subset**: a stratified, versioned set of ~160 videos with a dev/holdout split by label.
3-4. **Tracking baseline** in your Chrome with the feeder's own code (MediaPipe only, or with RTMW-x and WiLoR).
5. **Avatar baseline**: library clips played on the avatar with a simulated clock, every joint compared with its target.
6. **Compare** two runs (paired, with 95 % intervals and a verdict per metric).

What each number means: `tools/eval/METRICS.md`. None of them measures whether a sign is correct GSL.
Spread the Sign videos: the site does not allow use without permission - inventory only until permission exists.

## Quality gate: nothing new plays until you approve it (Phase 1)
Set it up once: close SignBridge, double-click **`server\migrate.bat`**, type `y`. It takes a backup, then writes
`server\signs\lexicon.json`, and checks that exactly the same signs play as before (if not, it undoes itself).

- **Everything that played still plays**, marked *unreviewed*. Nothing is removed.
- **Every new recording waits**: feeder results, recorder saves, Dicta-Sign imports and recovered orphans become a
  *pending* version in a new file (`poses\<id>.v2.json`). It does not play until you approve it. No recording is ever
  overwritten or deleted.
- **Review page: http://127.0.0.1:8000/review** - pick a sign, press ▶, then ✓ approve, ✗ reject or ✎ needs correction
  (keys: J/K next/previous, Space play, A, R, C). Approving a newer version makes it the one that plays; rejecting the
  one that plays brings back the previous playable version, or the word is spelled.
- **Technical approval is not linguistic verification.** Every sign stays "linguistically unverified": only a
  qualified GSL signer could change that, and nothing in SignBridge sets it.
- **Provenance**: every fact about a recording says whether it was *recorded* (read from the file), *inferred* (a stated
  rule) or is *unknown*. See it on the review page.
- **Check it any time**: `server\audit.bat` now also reports the gate (statuses, consistency errors).
- **Switch it off**: `server\migrate_rollback.bat` moves `lexicon.json` aside: everything plays exactly as before Phase 1
  (new versions stay on disk but do not play). Your backups are in `server\backups\`.
- Undo the Phase 0 recovery: `python tools\recover_orphans.py --undo` (rejects those versions; nothing is deleted).

## Checking and protecting your library (Phase 0)
- **`server\audit.bat`** reads your library and changes nothing. It counts what can play, what cannot, recordings
  that no sign points to ("orphans"), words claimed by two signs, and the feeder's quality fields. Report:
  `audit_out\audit.md`.
- **`server\recover.bat`** (once the Phase 1 gate is set up, it adds them as *pending* versions for you to approve) gives six orphaned Dicta-Sign recordings to the signs they belong to (ΜΕΓΑΛΟ, ΕΠΟΜΕΝΟ,
  ΚΑΘΗΓΗΤΗΣ, ΙΔΙΟ, ΜΙΚΡΟ, ΧΘΕΣ). It first shows what it would do and asks; it takes a backup, COPIES (never moves or
  deletes), and never overwrites a sign that already has a recording. The list and the evidence for each line is
  `server\signs\meta\recovery_phase0.json`; ΒΑΘΜΟΣ is deliberately rejected (the Dicta-Sign sign means "degree").
- **`server\settings.txt` is now yours.** The zip ships `settings.example.txt`; your `settings.txt` is made from it the
  first time and is never overwritten by an update again (before, unzipping an update reset your Groq key and LLM setting).
- **The zip never contains keys or secrets.** `pack.py` leaves out `server/certs/` (the phone page's certificate and
  private key are made on your PC), `settings.txt`, `.env`, `*.key/*.pem/*.crt`, and refuses to build if any file contains
  a private key or an API key (`server/tests/test_pack.py`).
- **Backups now include `signs\clips\`** (signs recorded as video).
- **Baseline:** `baselines/phase0/README.md`. Reproduce or compare with `python tools/baseline.py --help`.

## When one hand rests on the other (contact)
Signs like ΥΠΟΛΟΓΙΣΤΗΣ, ΒΟΗΘΑΩ or ΜΑΘΑΙΝΩ put a hand ON the other forearm. The character's proportions
are not the signer's, so the tracked hand used to end up a few millimetres INSIDE the arm and the two
read as one blurred mass. `handArmPush` in `avatar-src/avatar.js` now measures each forearm from its own
length (0.15 of it across - shoulder width is no yardstick on a character with long arms) and undoes
exactly the penetration, half by each arm: the hands still touch, because in sign language the contact
carries meaning. Measured on a real dictionary clip: fingertips that were inside the forearm end up on
its surface, and the two hands read as two hands.

To compare with the old behaviour, open the browser console on the page and type
`localStorage.sb_contacts = "off"` (then reload); `"on"`, or removing it, brings the rules back.

## Backup of your signs (`server\backup.bat` / `backup.command`)
Before a big dataset run, choose **1** to keep a copy of `signs/library.json` and every recording.
**3** puts the newest copy back (and keeps a copy of the current state first, so a restore can itself be
undone; recordings newer than the copy are never deleted). Copies live in `server\backups\`.

## What the panel shows
| Colour | Meaning |
|---|---|
| Character signs + bubble | sign recorded for the character |
| Green (video) | sign from the library with a real video clip |
| Yellow word (bubble) | sign is in the library, but nothing has been recorded yet |
| Blue (letters) | word not in the library, so it is fingerspelled |

**Κάλυψη** is the percentage of words shown as signs rather than spelled.

## Adding real sign videos
1. Open `server\signs\library.json`. Each sign has an `id`, such as `"exercise"`.
2. Put the clip in `server\signs\clips\`, named after the id: `exercise.mp4` (or `.webm`/`.gif`).
3. Refresh the page. No restart is needed. The card turns into the video.

For fingerspelling handshapes, put an image per letter in `server\signs\letters\`, named after the letter, e.g. `α.png`, `β.png`.

To add new words, copy an entry in `library.json`, give it a new `id`, `gloss` and `words`, and restart `start.bat`.
Only use clips you have permission to use, and have a native signer check them.

## Settings
- Better accuracy, slower: before running `app.py`, set `WHISPER_MODEL=medium`.
  Faster, less accurate: `base`. The default is `small`.

## Known limits (say these honestly in the pitch)
- Signs follow Greek word order. This is sign-supported Greek, not full GSL grammar.
- Only library words become signs, and the rest are fingerspelled.
- Live mode is ~3–5 s behind the speaker. Words cut between 4-second chunks can be missed.

## Automatic dataset download (`fetchdata.bat` / `fetchdata.command`)

Run `server\fetchdata.bat` (Mac: `fetchdata.command`). It asks for a folder (e.g. `D:\signdata`),
reads the file list of the GSL Dataset on Zenodo (CC BY 4.0), lets you pick the isolated-sign files,
downloads them (resumable, checksum-verified), unpacks them safely and remembers the folder, so
`feeder.bat` opens with the path already filled in. Any other direct link (e.g. from the SL-ReDu
authors): `python fetch_data.py --url <link> --dest D:\signdata`.

## Feeder v2: NTUA GSLL, GSL and plain folders

The feeder now understands three layouts under one data folder (e.g. `C:\signdata`):
- **NTUA GSLL**: `signer/<class>/...` (videos or picture folders). Sign names come from the
  `GSLL_LEMMAS.xls` spreadsheet, found automatically (it matches the spreadsheet's number columns to the
  folder names and prefers the Greek name column; other names become extra words).
- **GSL (Zenodo)**: picture folders + annotation files; only one-sign sentences are used.
- **Plain**: one folder per sign.

Accuracy: takes are balanced across signers; for every sign all takes are compared (dynamic time warping
on hand shape and arm position) and takes that disagree with the rest (mislabelled, mirrored, failed
tracking) are dropped; the most typical good take is kept. Signs whose takes disagree more than usual are
marked ⚠ at the top of the review list. Smoothing keeps the precise finger/arm data. Old `.avi`/`.wmv`
videos are converted automatically. Your own recordings are never overwritten.

Tests: `selftest.bat` step 11, or `.venv\Scripts\python -m unittest discover -s tests -v` in `server`.
