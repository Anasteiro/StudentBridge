# ClearNotes · Accessible course material

**Upload a lecture (slides, notes, a PDF or a transcript). Get back a version that fits how *you* read: dyslexia, ADHD,
easy-to-read Greek, or low vision. Listen to it in Greek, download it as a web page, Word file or MP3. Runs entirely
on your own laptop.**

> Part of [StudentBridge](../README.md). This folder is the platform: ClearNotes, the lesson workspace, the content
> library and the eClass / Uniflix connectors.

---

## 1. The idea in one minute

Lecture material is written for one kind of reader. A student with dyslexia gets the same dense 40-word sentences as
everyone else. A student with ADHD gets slides full of paragraphs. A blind student gets pictures with no description.
Today, fixing this is manual work for the university's accessibility office, one file at a time, if it happens at all.

ClearNotes does it in a minute, on the student's or the department's own computer:

```
 📄 .pptx  .docx  .pdf  .vtt  pasted text
          │
          ▼  ① read          every format → the same structure (sections, blocks); formulas & code detected
          ▼  ② adapt         per profile: shorter sentences / key points / easy Greek / picture descriptions
          ▼  ③ guard         code checks the AI kept every number, term, formula and "not", and didn't use harder words
          ▼  ④ build         accessible page with Greek fonts, hard-word help, read-aloud, «Εξήγησέ μου»
          ▼  ⑤ check         our checks + axe-core (WCAG 2.1 A/AA) + a report and a corrected file for the lecturer
          ▼
 🌐 HTML page (offline, phone, eClass) · 📝 Word · 🔊 MP3 · ✅ corrected .pptx/.docx for the lecturer
```

**What makes it different**:

- **Greek-first, measurably.** Greek sentences (in Greek, `;` is a question mark), Greek syllables, Greek word
  frequency, a Greek language model (Krikri, ILSP / Athena RC), an offline Greek voice, Greek UI.
- **We checked the fonts.** OpenDyslexic, Lexend and Atkinson Hyperlegible Next, the fonts usually recommended for
  readers with dyslexia or low vision, **contain no Greek letters** (we checked their font files). On Greek text the
  browser silently falls back to some other font. ClearNotes embeds open fonts that really have Greek
  (Didact Gothic, Noto Sans, Fira Sans, and Commissioner, which was designed by a Greek type designer).
- **Private by design.** No cloud. Lecture material and student needs never leave the machine (GDPR-friendly).
- **Honest AI.** Every adapted paragraph has the original one click away. If the AI drops a number, a term, a formula
  or a negation, or uses *harder* words, the code catches it, asks again, and if it still fails **keeps the
  original** and says why. A quality page shows how often that happens, per profile.
- **Works without AI too.** No model installed? It still produces the accessible page, hard-word highlighting,
  read-aloud and the lecturer report, with safe rule-based changes.
- **Fixes the source.** The lecturer gets a report *and* a corrected copy of their PowerPoint/Word file.

## 2. Run it (about 10 minutes, mostly waiting)

**Windows** (macOS: same steps with the `.command` files, see the Mac note below)

1. Install **Python 3.11 or newer** from <https://www.python.org/downloads/>. On the first screen tick
   **"Add python.exe to PATH"**.
2. Unzip this folder anywhere. Open the `server` folder.
3. Double-click **`setup.bat`**. It installs everything (including the offline Greek voice), makes sample files and
   runs the tests. You want to see `passed` at the end.
4. *(Recommended)* Install **Ollama** from <https://ollama.com/download>, then double-click **`llm.bat`**.
   It downloads the Greek model (~5 GB, once) and tests it on Greek lecture sentences.
5. Double-click **`start.bat`**. Your browser opens <http://localhost:8100>.
6. Drop `samples/διάλεξη_γράφοι.pptx` on the page, pick **Δυσλεξία**, press the button. 🎉

> **Mac note.** Use the `.command` files instead of `.bat`. If macOS says *"setup.command could not be executed because
> you do not have appropriate access privileges"* (this happens when the folder came from a zip), open **Terminal**,
> type `chmod +x ` (with a space at the end), drag all the `.command` files from the `server` folder into the window,
> press Enter, then try again. If macOS blocks the file as unverified, right-click it → **Open** → **Open**.
> If you get the project with `git clone`, the files are already executable.

> Without step 4 the status pill says *"Τοπικό AI: δεν τρέχει"*. Everything still works with rule-based changes.
> If the voice failed to install in step 3, run **`setup_voice.bat`** on its own.

## 3. What a student gets

| Profile | Wording (local AI, guarded) | Presentation (always) |
|---|---|---|
| **Καθαρή μορφή** | unchanged | accessible structure, reader tools |
| **Δυσλεξία** | short sentences, one per line; hard words explained | Didact Gothic, larger, wider spacing, cream background, reading ruler, hard words underlined |
| **Συγκέντρωση / ΔΕΠΥ** | paragraphs → short points; "Με μια ματιά" key points per section | one section at a time, progress, calm layout |
| **Εύκολο στην ανάγνωση** | Easy-to-Read Greek, glossary, key points | very large text, generous spacing |
| **Χαμηλή όραση / αναγνώστης οθόνης** | picture descriptions (draft, optional vision model) | very large text, dark high-contrast theme |

On every page:
- **Reading settings.** Change font, size, line and letter spacing, width and colours (light, cream, dark, high
  contrast), the reading ruler and focus mode. Choices are remembered on the device.
- **Hard words.** Rare Greek words, found with word-frequency data, are underlined. Glossary terms show their
  explanation on hover or keyboard focus.
- **Read aloud in Greek, sentence by sentence,** with the sentence highlighted. It uses the computer's Greek voice,
  or ClearNotes's own offline voice if the computer has none. Select a sentence to start reading from there.
- **«Εξήγησέ μου».** Select any passage and get a simple explanation from the local AI. The same checks apply: no
  invented numbers or terms.
- **Formulas and code** are never rewritten. They are shown exactly, in a monospace box.
- **Downloads:** HTML page (works offline), Word (.docx), and MP3 audio of the adapted material.

The interface itself has a **dark mode** (Εμφάνιση → Αυτόματη / Ανοιχτή / Σκοτεινή).

## 4. What a lecturer gets

- **A report** of what's wrong in the original: pictures without descriptions, slides without titles, unreadable
  charts, very long sentences.
- **A corrected copy** of their `.pptx` / `.docx`. It contains only safe, mechanical fixes:
  - document title and language set;
  - reading order set to match the visual order, only on slides where nothing overlaps, so the slide looks the same;
  - draft picture descriptions, labelled «δημιουργήθηκε αυτόματα» so Office shows them as drafts to check.
- **Ποιότητα AI** page (`/insights`): how often each profile's rewrites pass the checks, the most common reasons they
  fail, and students' 👍/👎. This is the evidence for tuning the prompts.

## 5. Getting material in: eClass, Delos, uploads, demo, LTI

All ways in feed **one content library** (`/library`, «Τα μαθήματά μου»). ClearNotes (and later SignBridge and
FacePilot) only talk to that library, never to eClass directly. So it doesn't matter where a file came from: it
opens the same way, and it always shows its origin.

| Way in | Needs the university? | Status |
|---|---|---|
| **StudentBridge Connector** browser extension (eClass + Delos) | **No.** It uses the student's own logged-in tab | built, tested against a mock eClass |
| **Upload** a file | No | built, tested |
| **Demo courses** (labelled ΔΟΚΙΜΑΣΤΙΚΟ) | No | built, tested |
| **LTI 1.3**: open StudentBridge from inside an eClass course | Yes, one registration by the eClass admins | built, tested against a mock platform |
| Official eClass API / CAS login | Yes, an admin API token + CAS registration | not built; the library is ready for it |

### The Connector, in one paragraph
The student logs in to eClass **themselves**, on eClass's own page. In the extension they press *Βρες τα μαθήματά
μου*, tick courses, then tick files. The extension reads the course list and each course's Documents pages
**inside the student's tab** (normal same-origin requests, as if clicking through), downloads only the ticked files
there, and hands them to StudentBridge on this computer with course, folder, original filename and original link.
It has no cookie permission, never sees or sends passwords or session cookies, respects files the lecturer hid or
blocked from download (those stay links), and on a second visit marks what is new or changed. Details and
permissions: [extension/README.md](extension/README.md).

**Why this, and not a login form on our site:** asking students for their university password, or logging in on
their behalf, would put every service that password unlocks at risk and would likely break the university's
terms. The extension gets the same convenience without ever touching the credentials.

### What the university would need to do (only for the official routes)
- **LTI 1.3 (recommended):** eClass admin → *External tools* → add StudentBridge with our login URL
  (`/lti/login`), launch URL (`/lti/launch`) and client ID. This is the same routine as adding Turnitin or Panopto.
  StudentBridge must then run on a university server with HTTPS (not a laptop).
- **API/CAS:** an admin-issued eClass API token and registering StudentBridge as a CAS service. Neither is needed today.

### Not verified yet
- The parser was written from the **Open eClass 4.x source code** and tested against a mock built from its
  templates, **not against the real eclass.uoa.gr**. Before the demo, a team member should run it once on their own
  account and check that the course and file counts match what they see in eClass.
- **Delos** page structure is unknown. The reader expects a standard HTML5 video with an optional captions track.
- Whether eClass/Delos terms of use say anything about extensions that automate a student's own downloads: check
  before going public.

## 6. How it is built

```
unibridge/
├── server/
│   ├── app.py                  local web server: upload, jobs, live preview, downloads, voice, explain, insights
│   ├── unibridge/
│   │   ├── library.py          the content library: courses, resources, versions, provenance (CourseMapper, ResourceImporter)
│   │   ├── content_api.py      StudentBridgeContentAPI: /library pages + the connector's /api/connect/* (pairing token)
│   │   ├── lti.py              LTI 1.3 tool: OIDC login, signed launch checks, course mapping
│   │   ├── model.py            Document → Section → Block: the one shape every input becomes
│   │   ├── readers.py          .pptx .docx .pdf .vtt .srt .txt .md → Document; formula/code detection; optional Docling
│   │   ├── greek.py            Greek sentences, syllables, readability, rule-based simplifier
│   │   ├── lexicon.py          Greek word frequency (wordfreq): rare words, glossary candidates, difficulty
│   │   ├── profiles.py         the profiles and the exact (Greek) instructions given to the model
│   │   ├── llm.py              Ollama client + on-disk answer cache (standard library only)
│   │   ├── adapter.py          runs a profile over a document: parallel, guarded, with safe fallbacks
│   │   ├── guards.py           the meaning checks: numbers, terms, formulas, negations, invented facts, harder words
│   │   ├── render.py           Document → one self-contained accessible HTML page (fonts embedded)
│   │   ├── office.py           Word export + corrected copies of the lecturer's PowerPoint/Word files
│   │   ├── tts.py              offline Greek voice (Piper as a separate process) + MP3 of a whole document
│   │   ├── checks.py           output checks + the report for the lecturer
│   │   └── assets/             reader page CSS/JS (settings, ruler, focus, read aloud, «Εξήγησέ μου»)
│   ├── tests/                  85 automated tests (pytest)
│   └── *.bat / *.command       setup, start, model install, voice install, optional Docling
├── web/                        library page, upload page, quality page, bundled fonts, vendored axe-core
├── extension/                  StudentBridge Connector (Chrome/Edge, Manifest V3): eclass_parser.js, delos_reader.js
├── tools/
│   ├── make_samples.py         builds Greek sample lecture files
│   ├── llm_check.py            measures the real model on Greek sentences on THIS laptop
│   ├── mock_eclass.py          fake eClass + Delos built from the real eClass templates, for testing
│   ├── mock_lti_platform.py    fake LTI 1.3 platform, for testing
│   └── connector_e2e.py        the real extension in a real Chrome against the mocks (39 checks)
└── samples/                    made by setup
```

### Open-source parts we built on

| Project | What it gives ClearNotes |
|---|---|
| **Docling** (IBM / LF AI, MIT) | optional high-quality PDF reading; its Markdown output feeds our reader |
| **wordfreq** (MIT code, CC BY-SA data) | Greek word frequency: rare-word highlighting, glossary candidates, the harder-words guard, a real difficulty number |
| **Piper** + Greek voice **rapunzelina** (GPL-3.0 engine run as a separate program; voice trained on CC0 data) | offline Greek read-aloud and MP3 downloads |
| **Didact Gothic, Noto Sans, Fira Sans/Mono, Commissioner** (SIL OFL) | fonts that actually have Greek letters, embedded in every page |
| **axe-core** (MPL-2.0, Greek messages) | independent WCAG check of every page |
| **Krikri** (ILSP / Athena RC) via **Ollama** | the Greek language model, local |
| ideas from **SimplifyMyText** (TU Dresden) and **Equalify Reflow** (UIC) | audience profiles + feedback loop; "rebuild, don't repair the PDF" (no code copied) |

Full licence details: [THIRD_PARTY.md](THIRD_PARTY.md).

## 7. Honest status (v0.2)

**Works and is tested.** 72 automated tests cover all of the following:
- reading PowerPoint, Word, simple PDFs, subtitles and pasted text in Greek;
- formula and code detection;
- every profile in rule-based mode;
- all guards, including the harder-words check;
- word frequency;
- the reader page: fonts, highlighting, sentence-level read-aloud markup;
- Word export and corrected PowerPoint/Word files;
- the quality page and the dark mode.

In headless Chrome, axe-core reported **0 WCAG 2.1 A/AA violations** on the sample result pages and on the app pages
in light and dark mode.

**Built, but tested only with stand-ins:**
- **Krikri's Greek rewrites, glossary, key points and «Εξήγησέ μου».** The code paths are tested with a scripted fake
  model. Measure the real quality with `llm.bat` → `tools/llm_check.py`.
- **The Piper voice.** Tested with a fake voice server, because my build machine couldn't download voices. Try
  `setup_voice` + read-aloud on a real laptop.
- **Picture descriptions with a vision model.**

**Not tested yet:** the Docling path, scanned PDFs (OCR), very large files (100+ slides).

**Known limits:**
- Maths in PDFs comes out as plain text.
- Charts inside PowerPoint are listed, not drawn.
- The readability numbers are descriptive, not a validated Greek readability score.
- Nothing has been evaluated with students with dyslexia or ADHD yet. That is the most valuable next step.

## 8. Next steps (suggested)

1. On the Mac: `llm.command`, then read `server/data/llm_check.md`. Tune `profiles.py`, then watch `/insights`.
2. Five students, one real lecture, each profile: what helped, what confused? (ΕΚΠΑ Μονάδα Προσβασιμότητας.)
3. Ask the Ionian University authors for their Greek simplification dataset (7,500 sentence pairs). It would let us
   measure the rewrites properly.
4. SignBridge's live transcripts → this tool (the `.vtt` input already works).
5. Run the Connector once on a real eClass account and compare counts (see section 5).

## 9. House rules

1. **Never hide the original.** Every change is reversible by the reader.
2. **A guard failure keeps the original.** Never loosen a guard to make a demo look better.
3. **No cloud calls.** Anything that sends content off the machine needs a team decision and a visible switch.
4. **Run the tests before you push:** `server\.venv\Scripts\python -m pytest -q` (Mac: `server/.venv/bin/python -m pytest -q`).
5. **Measure, then claim.** Published numbers come from `llm_check.md`, `/insights` or a real user session.
