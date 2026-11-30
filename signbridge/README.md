# SignFlow (code name SignBridge)

### Anything spoken in Greek, in a browser tab or into a microphone, signed live in Greek Sign Language by a 3D character.

> Part of [StudentBridge](../README.md), 1st place at EKPATHON 2026 (NKUA). The code is open; the sign library is
> licensed data and is not distributed (see [section 6](#6-where-the-signs-come-from-the-data)).

---

**Read this first, in order.** Each part is a little more technical than the one before. Stop wherever you have enough; come back when you need more.

1. [The idea in two minutes](#1-the-idea-in-two-minutes): no computer science needed
2. [What makes it different](#2-what-makes-it-different)
2½. [Where it goes after the hackathon](#where-it-goes-after-the-hackathon): uses and a business model
3. [See it running on your PC](#3-see-it-running-on-your-pc): about 20 minutes, mostly waiting
4. [How it works, step by step](#4-how-it-works-step-by-step)
5. [A map of the repository](#5-a-map-of-the-repository)
6. [Where the signs come from (the data)](#6-where-the-signs-come-from-the-data)
7. [How good is it, honestly?](#7-how-good-is-it-honestly)
8. [House rules](#8-house-rules)
9. [Words you will meet](#9-words-you-will-meet)

Deeper guides live in [`docs/`](docs/): [SETUP](docs/SETUP.md) · [HOW_IT_WORKS](docs/HOW_IT_WORKS.md) · [DATA](docs/DATA.md) · [CONTRIBUTING](docs/CONTRIBUTING.md) · [MANUAL](docs/MANUAL.md) (every feature, every `.bat`).

---

## 1. The idea in two minutes

**Think about how much of life now happens through a screen and a voice:** the news, a YouTube video, an online lecture, a government announcement, a webinar at work, a doctor's video call. Almost all of it is spoken. Automatic captions exist, but captions are written Greek. For a lot of Deaf people, written Greek is a second language. Their first language is **Greek Sign Language** (Ελληνική Νοηματική Γλώσσα, ΕΝΓ).

**Sign language isn't "Greek with the hands".** ΕΝΓ is a full language with its own grammar. It's been legally recognised in Greece as equal to Greek since Law 4488/2017 (article 65). Word order is different, for example: in ΕΝΓ the question word usually comes **last**. *"Γιατί δεν ήρθες χθες;"* ("Why didn't you come yesterday?") is signed roughly as *COME NOT YESTERDAY WHY*. The face and head are part of the grammar too: a headshake carries the "not", the eyebrows mark a question. Estimates of how many people use ΕΝΓ range from 6,000 to 60,000. There are far too few interpreters to put one next to every video, call and announcement, and they can't be there on demand at 11 pm.

**SignBridge is a sign-language interpreter that lives in the browser.** It runs on an ordinary laptop:

```
 🔊 any Greek speech (a tab, a file, a microphone)  →  📝 written down  →  🧠 rearranged into ΕΝΓ order
                                                                              ↓
                       🧍 a 3D character performs the signs, next to the content, in real time
```

Today it works in three ways:

- **A Chrome extension that works on any tab.** Press one button and a signing panel floats over whatever is playing: YouTube, a news site, an online course, a webinar, a streaming platform. Our university's lecture platform (Delos) was the first target, but nothing in the extension is specific to it.
- **A web page:** type a sentence, upload an audio or video file, paste a YouTube link, or speak into the microphone.
- **A server any other app can call.** Send Greek text to `POST /api/match` and get back the signs, their order and how confident the system is. That's the hook for kiosks, apps and other products.

Everything runs on your own computer. Nothing has to go to the internet.

## 2. What makes it different

- **It's real.** This isn't a slide deck. Speech goes in, a character signs, today, end to end, with 300+ automated tests.
- **It works anywhere there's sound.** It isn't tied to one website or one kind of content: if a Chrome tab plays Greek speech, SignBridge can sign it.
- **It knows what it doesn't know.** Most "AI translators" sound confident and are wrong. SignBridge shows on screen which grammar rules it used, which words had no sign (they get fingerspelled letter by letter), and which choices were guesses. Deaf users need that honesty.
- **It's grounded in research, not invented.** The grammar rules come from published studies of ΕΝΓ (Antzakas 2006, Koraka 2021, Gavrilescu et al. 2024), and every rule carries its source. We measured it on a real Greek ↔ ΕΝΓ dataset, keeping a test set we never tuned on.
- **It's private and cheap.** No cloud bill, no audio leaving the room. It runs on an ordinary laptop. That matters for hospitals, public services and companies that can't send recordings to a third party.
- **It grows.** Every sign is stored as a movement, not a video. Add one recording and every character can perform it, in any brand's style. The library already has over a thousand signs, and an import pipeline is ready for thousands more.

And honestly, it's just a cool thing to build: speech recognition, a language model, linguistics, 3D animation and computer vision, all in one project you can demo in 30 seconds.

## Where it goes after the hackathon

**Who needs it.** Anyone who has to reach Deaf people through speech or video:

| Setting | What SignBridge does there |
|---|---|
| 📺 Media and video | sign panel over news, YouTube channels, streaming, podcasts with video |
| 🎓 Education | online lectures and MOOCs (Delos, eClass, Zoom recordings), school material |
| 🏛️ Public services | announcements, KEP and ministry videos, emergency messages (e.g. 112 alerts) |
| 🏥 Health | hospital information screens, telemedicine calls, pharmacy instructions |
| 🚆 Transport and public spaces | station and airport announcements on screens, museum guides |
| 💼 Workplaces | webinars, internal training, all-hands meetings, customer-service video |
| 🛒 Businesses | product videos, shop kiosks, websites that want to be accessible |

**Why the timing is right.** The EU's European Accessibility Act has applied since June 2025 to many digital products and services, and public bodies already have accessibility duties. Organisations need practical ways to serve Deaf customers and citizens, and a human interpreter for every piece of content doesn't scale. *(Whether a specific organisation falls under these rules is a legal question to check case by case.)*

**How it could make money**, without locking Deaf users out:

- **Free for people.** The browser extension stays free for Deaf users and families. That builds trust and the user base.
- **Paid for organisations.** A licence or subscription for companies, broadcasters and public bodies: a plug-in player for their website, an on-premise server (their audio never leaves the building), and branded characters.
- **API per use.** Text or audio in, signs out, for app makers and platforms.
- **Quality as a service.** Pre-recorded content (a product video, a training course) can be reviewed and corrected by Deaf signers before publication: machine speed, human-checked quality. This also creates paid work *for* the Deaf community instead of replacing it.
- **More languages.** The pipeline isn't Greek-specific in structure. Another country means another speech model, another sign library and another set of grammar rules.

**What must happen before anyone pays for it**:

1. **Deaf signers in the loop:** validation of the output, co-design, and ideally Deaf team members or partners such as ΟΜΚΕ. Nothing should be sold as "translation" before Deaf users have judged it.
2. **Clean data rights:** about 900 of today's signs come from a dataset licensed for **non-commercial research only** (see [DATA](docs/DATA.md)). A commercial version needs its own recordings or licences. Every sign records its source, so those signs can be filtered out with one line.
3. **Accuracy and latency** measured on real content from each target setting, not just our test set.

## 3. See it running on your PC

The short version (full guide with screenshots-in-words and fixes: **[docs/SETUP.md](docs/SETUP.md)**):

1. **Install Python 3.12** from <https://www.python.org/downloads/>. On the first screen, tick **"Add python.exe to PATH"**.
2. **Download this repository**: the green **Code** button → **Download ZIP**, then unzip it. If you use Git or GitHub Desktop, clone it instead.
3. **Get the sign library.** The library (`SignBridge_data_….zip`) is licensed research data shared only inside the team, so it is not public. Without it the signer fingerspells and shows labelled cards; everything else runs.
4. Open the `server` folder and double-click **`setup.bat`**. It installs everything (3–10 min).
5. Double-click **`install_data.bat`** and drag the data zip into the window.
6. Double-click **`start.bat`**. The first time, it downloads the speech model. When it says *running*, open **<http://localhost:8000>** in Chrome.
7. Type *Πού είναι η βιβλιοθήκη;* in the **Κείμενο** box and press Enter. 🎉

> Without step 5 the app still runs, but most signs show as labelled cards ("no recording yet") instead of moving. That's how you know the data is missing.

On a Mac it's the same with `.command` files instead of `.bat`; see [SETUP](docs/SETUP.md#mac).

## 4. How it works, step by step

Here's the journey of one sentence. Each stage says what it does in plain words, then which file does it.

```mermaid
flowchart LR
    A[🎙️ Audio] --> B[Whisper<br/>speech → Greek text]
    B --> C[Split into phrases]
    C --> D[Find a sign<br/>for each word]
    D --> E[Language model<br/>fills gaps - optional]
    E --> F[🧠 GSL plan<br/>order rules + confidence]
    F --> G[Face & head<br/>markers]
    G --> H[🧍 3D character<br/>in the browser]
```

**① Hearing.** [Whisper](https://github.com/SYSTRAN/faster-whisper), an open speech-recognition model, turns audio into Greek text. On an NVIDIA graphics card it runs the large, accurate model. On a plain laptop it runs a smaller one, or uses the free Groq cloud service if you give it a key. Live mic audio streams to the server over a WebSocket. Captions appear first in grey ("may still change") and turn normal once the words are stable. **Signs are only made from finished phrases**, so a misheard word never becomes a wrong sign.
→ `server/speech.py`

**② Finding signs.** Every word is looked up in the sign library, in this order: known multi-word phrases, then the exact word, then its **dictionary form** (so *πινάκων*, *πίνακα* and *πίνακες* all find ΠΙΝΑΚΑΣ). Numbers are built from number signs (*23* → 20 + 3). Small words with real meaning stay in: *ή* ("or") and *δεν* ("not"). Pure filler like *το* or *να* is dropped. A word with no sign gets **fingerspelled**, one handshape per letter.
→ `server/matcher.py`, `server/lemma.py`

**③ An optional helper brain.** A Greek language model (Krikri-8B, run locally with Ollama) may replace a fingerspelled word with an existing sign that means the same thing. It's only allowed to **choose from signs we actually have**. It can't invent one.
→ `server/glossify.py`

**④ Thinking in ΕΝΓ: the GSL plan.** This is the heart of the project. The sentence becomes a structured **plan**. Each sign gets a role (verb, negation, question word…), a status (signed / fingerspelled / guessed) and a confidence. Then grammar rules from research reorder it:

| Rule | Example | Evidence |
|---|---|---|
| question word last | ΓΙΑΤΙ moves to the end | published for ΕΝΓ (3 sources) |
| negation after the verb | ΕΡΧΟΜΑΙ ΟΧΙ | published for ΕΝΓ |
| explicit pronoun from the verb's ending | *θέλεις* → ΕΣΥ ΘΕΛΩ | pattern in the dataset, so it's marked as a guess |

Every change is logged with its source, so a wrong output can be traced back to the exact rule that caused it.
→ `server/gslplan.py` (a real plan, as JSON, is in [HOW_IT_WORKS](docs/HOW_IT_WORKS.md#the-gsl-plan))

**⑤ Face and head.** A headshake over the negated part, a brow position for questions, small holds and pauses between phrases. Each marker carries an evidence label. Only the headshake for negation is actually published for ΕΝΓ; the rest is marked *tentative*.
→ `server/prosody.py`

**⑥ The character.** The browser loads a 3D character (a `.vrm` file, the same format VTubers use) with [three.js](https://threejs.org). It plays each sign's recorded bone movements, blending smoothly from one sign into the next. Signs are stored as movements, not video, so **any character can perform any sign**.
→ `avatar-src/` (source) → built into `web/avatar.bundle.js`

**⑦ Where the signs came from.** Recordings are made by tracking a signer in a video (MediaPipe + RTMPose for the body and fingers), lifting that to 3D, and saving the bone movements. A **quality gate** keeps new recordings *pending* until a person approves them, so nothing unchecked ever plays.
→ `web/recorder.html`, `server/feeder*`, `server/lexicon.py`

## 5. A map of the repository

```
signbridge/
├── README.md            ← you are here
├── docs/                ← the guides (setup, internals, data, how to contribute)
├── server/              ← the Python brain (runs on your PC)
│   ├── app.py           ← the web server: every URL the browser talks to
│   ├── speech.py        ← Whisper, live streaming, partial vs final text
│   ├── matcher.py       ← word → sign lookup, numbers, fingerspelling
│   ├── gslplan.py       ← the GSL plan and grammar rules
│   ├── prosody.py       ← face/head markers, phrase timing
│   ├── glossify.py      ← the optional Greek language model
│   ├── lexicon.py       ← the quality gate (pending / approved / rejected)
│   ├── signs/           ← THE SIGN LIBRARY (filled by the data zip, not by git)
│   ├── data/            ← small datasets: Greek↔ΕΝΓ sentence pairs, Greek dictionary forms
│   ├── tests/           ← 300+ automated tests (pytest)
│   └── *.bat            ← double-click tools: setup, start, eval, backup, share_data …
├── web/                 ← the demo page, the sign recorder, the review page
├── extension/           ← the Chrome extension for Delos
├── avatar-src/          ← the 3D character code (JavaScript) + its tests
├── tools/               ← scripts: evaluation, data import, reports, data_pack.py
│   └── eval/            ← the measurement scripts behind every number in section 7
└── baselines/           ← saved measurement results, so later changes can be compared
```

## 6. Where the signs come from (the data)

The code is in git. **The sign library isn't**, for two reasons. It's big and grows every day. And some of it comes from research datasets that may be shared inside the team but **never publicly**. So it travels as one private zip:

- **Get it:** `server/install_data.bat` + the zip from Releases or Drive (section 3).
- **Make a new one** (whoever recorded new signs): `server/share_data.bat`.

| Source | What it gave us | Terms |
|---|---|---|
| GSL Dataset (NTUA / CERTH) | 409 Greek ↔ ΕΝΓ sentence pairs for testing; early signs | CC BY 4.0: free, credit the authors |
| SignAvatars / Dicta-Sign | ~900 Greek signs as 3D motion | **non-commercial research only**, by request |
| Spread the Sign | Greek sign videos, turned into motion on our PCs | no reuse licence: **team-internal only** |
| Signo | the 24 fingerspelling handshapes | MIT |
| Our own recordings | lecture vocabulary | ours |

Full details, licences and rules: **[docs/DATA.md](docs/DATA.md)** and [THIRD_PARTY.md](THIRD_PARTY.md).

## 7. How good is it, honestly?

Measured on the GSL Dataset's **test** sentences (59 sentences we never tuned on, `LLM=off`, source: [`baselines/phase5/test_rules_default.json`](baselines/phase5/test_rules_default.json) and [`docs/MEASUREMENTS.md`](docs/MEASUREMENTS.md#r0-5-gsl-dataset-gloss-evaluation-audit--re-verification)), comparing "with ΕΝΓ grammar rules" against "Greek word order":

| | Greek order | With ΕΝΓ rules |
|---|---|---|
| Reference signs we find (recall) | 0.397 | **0.478** |
| Signs we output that are right (precision) | 0.647 | 0.653 (no real change) |
| Order agreement | 0.826 | **0.883** |
| Question word placed last | 1 of 5 | **4 of 5** |

What these numbers **don't** say: that the signing is understandable. They compare us to *one* person's translation, and ΕΝΓ allows many correct ones. The single most important missing measurement is a **Deaf ΕΝΓ signer** watching the 30 demo sentences (`tools/eval/phase5/demo_sentences.txt`). That review is the next milestone.

Known weak spots: lecture vocabulary (the test sentences are public-service dialogues, not lectures), words with two meanings (*γράφους*, "graphs", becomes ΓΡΑΦΗΜΑ, "chart"), the headshake lasting too long, and no tense marking without a time word. Every number: [`docs/MEASUREMENTS.md`](docs/MEASUREMENTS.md).

## 8. House rules

These rules are why the project is trustworthy. Please keep them:

1. **Never invent ΕΝΓ grammar.** A new rule needs a source. If there isn't one, show the output as a guess.
2. **Never pretend a sign exists.** No sign → fingerspell, or show a labelled card. Never quietly substitute a different sign.
3. **Nothing unchecked plays.** New recordings enter as *pending*. A person approves them.
4. **Measure before you claim.** Tune on `dev`, report on `test`, and never tune on `test`. Compare before and after; don't hide a regression inside an average.
5. **Data and keys never go in git.** The `.gitignore` blocks the library, `settings.txt` and keys. Don't force them in.
6. **Run the tests before you push** (`docs/CONTRIBUTING.md` shows how).

## 9. Words you will meet

| Word | Meaning |
|---|---|
| **ΕΝΓ / GSL** | Ελληνική Νοηματική Γλώσσα, Greek Sign Language |
| **Gloss** | a sign written as a capitalised word, e.g. ΒΙΒΛΙΟΘΗΚΗ. It's a label, not a translation |
| **Fingerspelling** | spelling a word letter by letter with handshapes; used for names and missing signs |
| **Non-manual markers** | grammar carried by the face, head and body: headshake, eyebrows |
| **Lemma** | a word's dictionary form (πινάκων → πίνακας) |
| **Whisper** | the open speech-to-text model we use |
| **VRM** | a file format for 3D characters (from VRoid Studio, VTubing) |
| **Pose / motion file** | a recorded sign: bone rotations over time, in `server/signs/poses/` |
| **dev / test split** | sentences we may tune on (dev) vs sentences we only measure on, once (test) |
| **Precision / recall** | of the signs we output, how many are right / of the right signs, how many we found |

---

*Built at NKUA, November 2026. Something broken? Open an [issue](../../issues) with what you did, what you expected and what happened.*
