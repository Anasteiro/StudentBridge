# How SignBridge works, in depth

The [README](../README.md#4-how-it-works-step-by-step) gives the seven stages in plain words. This page is for when you want to change one. Each section names the files and functions, shows the data that passes between stages, and lists what's known to be weak.

- [The big picture](#the-big-picture)
- [1. Speech → text (`speech.py`)](#1-speech--text)
- [2. Text → signs (`matcher.py`)](#2-text--signs)
- [3. The language model helper (`glossify.py`)](#3-the-language-model-helper)
- [4. The GSL plan (`gslplan.py`)](#the-gsl-plan)
- [5. Face and head (`prosody.py`)](#5-face-and-head)
- [6. The player and the character (`avatar-src/`)](#6-the-player-and-the-character)
- [7. Making signs: recorder, feeder, quality gate](#7-making-signs)
- [8. The server's URLs (`app.py`)](#8-the-servers-urls)
- [9. Measuring (`tools/eval/`)](#9-measuring)
- [10. Security and privacy](#10-security-and-privacy)

---

## The big picture

```mermaid
flowchart TB
  subgraph Browser["Browser (Chrome): web/ or extension/"]
    MIC[Microphone / file / YouTube / typed text]
    PLAYER[signplayer.js: queue of tokens]
    AV[avatar.bundle.js: three.js + VRM character]
  end
  subgraph Server["Python server on localhost:8000: server/"]
    WS["/ws/live: speech.LiveSession"]
    API["/api/match, /api/transcribe, /api/youtube"]
    M[matcher.SignLibrary]
    G[gslplan.build]
    P[prosody.annotate]
    L[(server/signs: library.json, lexicon.json, poses/)]
  end
  MIC -- 16 kHz audio --> WS
  MIC -- text / file --> API
  WS --> M
  API --> M
  M <--> L
  M --> G --> P
  P -- "tokens + plan (JSON)" --> PLAYER
  PLAYER -- "GET /poses/ID.json" --> L
  PLAYER --> AV
```

The server does language; the browser does animation. The contract between them is a list of **tokens** (one per sign or spelled word) plus a **plan** that says why.

## 1. Speech → text

`server/speech.py`

- **Engines:** local [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (`large-v3` on an NVIDIA GPU, `small` on CPU) or Groq's hosted Whisper if `GROQ_API_KEY` is set. `ENGINE=local` forbids the internet.
- **Files and YouTube:** transcribed whole, as a background job (`/api/transcribe`, `/api/youtube` → `/api/job/{id}`). The result has timestamps, so the signs play in sync with the video.
- **Live (`/ws/live`):** the browser sends 0.1 s chunks of 16-bit PCM. `LiveSession` runs a voice detector and decides when a phrase has ended (about 0.6 s of silence). Then:
  - while someone is talking it sends `{"type":"partial","text":…,"stable":…}`. `stable` is the part two consecutive guesses agree on (**LocalAgreement-2**, the policy from [whisper_streaming](https://github.com/ufal/whisper_streaming)). The caption shows it in normal text and the rest in grey.
  - when a phrase ends it sends `{"type":"final","segment":{text, tokens, plan, audio_end_s, plan_ms}}`. **Only finals become signs.**
  - if building the plan for one phrase crashes, that phrase arrives as text with `"error":"plan_failed"` and the session continues.
- **Privacy:** nothing is written to disk unless the user ticks *Αποθήκευση απομαγνητοφώνησης* (`?record=1`) or `SAVE_LIVE=1`.

Weak spots: Greek technical vocabulary (use `VOCABULARY=`); the latency on a real lecture hasn't been measured yet (`eval.bat` → T).

## 2. Text → signs

`server/matcher.py`, class `SignLibrary`

`match_words(text)` walks the words left to right. For each word it tries, in order:

1. **Digits** → `_number()`: a number sign if one exists; else composed by place value from existing number signs (`compose_number`: 23 → 20 + 3, 1200 → 1000 + 200); else one sign per digit; else spelled.
2. **Small words with meaning** (`MEANINGFUL_RAW`): *ή* → Η ("or"), *δε* → like *δεν*, *μα* → like *αλλά*.
3. **Skip list**: articles and particles (*το, να, θα…*) are dropped, except *πως/που* at the start of a clause or in a question (then they're *how/where*).
4. **Possessives**: *μου/σου…* after a noun → ΔΙΚΟ_ΜΟΥ etc., **only if that sign has a recording**.
5. **The sign itself**, tried as: multi-word phrase → exact form → dictionary form (`lemma.py`, spaCy's Greek tables) → stem.
6. Nothing found → **fingerspell** (`_spell`): one letter handshape per letter.

Each token looks like:
```json
{"type": "sign", "gloss": "ΒΙΒΛΙΟΘΗΚΗ", "word": "βιβλιοθήκη", "id": "library",
 "pose": "/poses/library.json", "clip": null, "via": "form"}
```
`pose` is `null` when the sign is known but has no approved recording. The player then shows a labelled card instead of guessing.

Media (poses, clips) and the quality gate (`lexicon.json`) are read from the folder **next to** the `library.json` being loaded. That's how evaluation can use a copy of someone's library.

## 3. The language model helper

`server/glossify.py`

Only after matching, and only for words that would be **fingerspelled**: Krikri-8B (via [Ollama](https://ollama.com)) is asked which existing gloss, if any, means the same. The answer is forced through a JSON schema whose only allowed values are our glosses, so it **can't invent a sign**. It has a timeout (`LLM_TIMEOUT`); past it, the sentence goes out without it. It's off by default, so results are reproducible.

## The GSL plan

`server/gslplan.py`. Version string: `gslplan-1`.

`build(lib, text)` splits the text into clauses (at punctuation), decides each clause's type, turns tokens into **items**, applies the enabled **rules**, and returns the plan plus the reordered tokens. This is the real output for *Γιατί δεν ήρθες χθες;*:

```json
{
 "version": "gslplan-1",
 "input": "Γιατί δεν ήρθες χθες;",
 "rules_enabled": ["neg_post", "pronoun", "wh_final"],
 "clauses": [{
   "type": "question-content",
   "items": [
    {"gloss": "ΕΡΧΟΜΑΙ", "words": "ήρθες", "role": "verb",    "status": "signed", "conf": 0.85},
    {"gloss": "ΟΧΙ",     "words": "δεν",   "role": "neg",     "status": "signed", "conf": 0.921},
    {"gloss": "ΧΘΕΣ",    "words": "χθες",  "role": "content", "status": "signed", "conf": 0.95},
    {"gloss": "ΓΙΑΤΙ",   "words": "γιατί", "role": "wh",      "status": "signed", "conf": 0.921}
   ],
   "rules": [
    {"rule": "neg_post", "evidence": "published-GSL", "source": "Antzakas 2006", "moved": ["ΟΧΙ"]},
    {"rule": "wh_final", "evidence": "published-GSL",
     "source": "Koraka 2021; Gavrilescu et al. 2024; GSL Dataset 42/51", "moved": ["ΓΙΑΤΙ"]}
   ],
   "confidence": 0.85
 }],
 "missing": [],
 "confidence": 0.85
}
```

**Fields.** `role`: wh / neg / verb / content / number / possessive / name / pronoun / unknown. `status`: signed / phrase / composed / digits / spelled / inferred. `conf` comes from *how* the sign was found (exact form > dictionary form > stem > spelled) minus penalties for guesses. `missing`: words that ended up fingerspelled.

**The rules** (switch them with `GSL_RULES` in `settings.txt`: empty = default, `off`, or a list):

| Rule | What it does | Evidence | Default |
|---|---|---|---|
| `wh_final` | a single question word moves to the end | published-GSL: Koraka 2021 (9 signers), Gavrilescu et al. 2024 (13 signers), 42 of 51 dataset questions | on |
| `neg_post` | the negation goes after the last verb; the verb is marked as its scope | published-GSL: Antzakas 2006 | on |
| `pronoun` | adds ΕΓΩ / ΕΣΥ from the verb ending if none is there, **only if the sign has a recording**; confidence 0.6, shown as a guess | dataset pattern (59% of sentences), not a published rule | on |
| `sov` | object before the verb | published but preliminary (Koraka 2021) | **off**: it made our measured order worse (dev 0.867 → 0.776) |

**Question without "?"**: when the text has no punctuation (speech often doesn't), a clause containing an accented question word is treated as a question. The plan logs this as an implementation assumption (`question_from_wh_word`), not a GSL rule.

**Adding a rule:** write it in `plan_clause`, log it with `moved(rule, items)`, add its evidence to `EVIDENCE`, add tests in `server/tests/test_gslplan.py`, and measure on **dev** with `tools/eval/phase5/gloss_eval.py`, rules on vs off. If it doesn't help, it stays off. That's what happened to `sov`.

## 5. Face and head

`server/prosody.py`

`annotate(tokens)` adds to each token an `nm` object: `brow`, `head` (e.g. `"shake"`), holds and pauses, and `nm.evidence` saying how well supported each marker is:

| Marker | Evidence label |
|---|---|
| headshake over negation | `published-GSL` |
| content question: neutral brows (no ASL-style frown), slight forward head | `tentative-GSL` |
| yes/no question raised brows, topic marker | `cross-linguistic` (seen in many sign languages, not verified for ΕΝΓ) |

Known issue: the headshake currently lasts until the end of the phrase. It should end with the negated verb.

## 6. The player and the character

- `web/signplayer.js` (and its copy in `extension/`): `LiveStream` (the WebSocket client) and the player queue. For each token it fetches the motion file, or shows a card for a sign with no recording, or plays letter handshapes for a spelled word. It catches up when it falls behind the speaker.
- `avatar-src/avatar.js` + `motion.js`: load the `.vrm` character with three.js + three-vrm, and play frames. Transitions between signs use *inertialization / dead blending* (the previous motion's momentum fades into the next sign) and a duration that depends on how far the hands travel.
- **Motion file format** (`server/signs/poses/ID.json`):

```json
{"id": "1000", "fps": 25, "source": "dataset:…", "takes": 10, "agreeing_takes": 10,
 "frames": [{
   "b": {"RightUpperArm": [-0.05, 1.04, -0.80], "…": "bone → rotation"},
   "e": {"blink": 0, "aa": 0.1, "…": "face expressions"},
   "h": {"Right": ["21 hand points × xyz, relative to the wrist"], "Left": ["…"]},
   "a": {"Right": {"t": ["wrist target xyz"], "e": ["elbow xyz"], "l": 1.26}}
 }]}
```

Because the file stores bone rotations, not pixels, any VRM character can play any sign. Drop a `.vrm` from VRoid Studio into `server/signs/avatars/`.

- The browser bundles (`web/avatar.bundle.js`, `extension/avatar.bundle.js`, `web/recorder.bundle.js`) are **built** from `avatar-src/` with esbuild. Edit the source, then rebuild ([SETUP](SETUP.md#the-3d-character-code)).

## 7. Making signs

- **Recorder** (`/recorder`): webcam or video file → MediaPipe + RTMPose (in the browser, on the GPU via WebGPU) → bone rotations → a new **pending** version.
- **Feeder** (`/feeder`, `feeder.bat`): the same, in bulk, over a dataset folder. It runs several takes per sign and keeps only takes that agree with each other.
- **3D lifting** (`server/lift3d.py`): tracking gives 2D points; this estimates depth for the arms (measured: right sign of depth 98.5–99% of the time).
- **Trial copy** (`trial.bat`): big imports run in a separate copy on port 8001. Option **4** imports finished signs into the real library (backup first, everything pending). Option **5** lists what to review first, by word frequency.
- **Quality gate** (`server/lexicon.py`): each sign can have several versions, each with a status. Only `approved` and legacy `unreviewed` play. Review on `/review`.

## 8. The server's URLs

| URL | What |
|---|---|
| `/` | demo page (`web/index.html`) |
| `/recorder`, `/feeder`, `/review`, `/lab`, `/fingerspell`, `/phone` | tools |
| `POST /api/match` `{"text": …}` | text → `{tokens, coverage, plan}`. The only POST other websites may call |
| `POST /api/transcribe` (file), `POST /api/youtube` `{"url"}` | start a transcription job (own pages only) |
| `GET /api/job/{id}` | job progress and result |
| `WS /ws/live` | live speech (origin-checked) |
| `GET /api/library`, `/api/signs`, `/api/avatars`, `/api/health`, `/api/models` | info |

## 9. Measuring

All scripts are in `tools/eval/`. The numbers in the README come from these:

| Script | Measures |
|---|---|
| `phase5/gloss_eval.py --split dev` | gloss precision / recall / order / wh-final against the GSL Dataset references |
| `phase5/demo_run.py` | the 30 fixed demo sentences → readable output, to diff before/after |
| `phase6/live_latency.py FILE` (or `eval.bat` → T) | speech end → plan on screen, median and p95, on a real recording |
| `run.py`, `relift.py`, … (`eval.bat`) | motion accuracy of the tracking and 3D lifting (Phases 2–3) |

Principles: compare **paired** (the same sentences, before vs after), report confidence intervals, never tune on `test`, and never present a text-overlap score as proof that the signing is understandable.

## 10. Security and privacy

- The server listens on `127.0.0.1` only. The phone-camera feature opens a separate HTTPS port on the LAN that only serves `/phone`.
- Only `/api/match` accepts requests from other websites. `/ws/live`, `/api/transcribe` and `/api/youtube` check the origin, so a random page can't use your PC.
- Uploads are capped (`MAX_UPLOAD_MB`, default 1024).
- Live transcripts are saved only on opt-in.
- `settings.txt` (your Groq key) and certificates are git-ignored and excluded from every package. `pack.py` and `data_pack.py` refuse to include keys.
