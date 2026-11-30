<p align="center">
  <img src="docs/media/banner.png" alt="StudentBridge. 1st place, EKPATHON 2026. One platform that adapts every lecture to the student who needs it: sign language, clearer notes and hands-free control. Team DITclusion, National and Kapodistrian University of Athens." width="100%">
</p>

<p align="center">
  <a href="#see-it-work"><b>Demos</b></a> &nbsp;·&nbsp;
  <a href="#how-it-fits-together"><b>Architecture</b></a> &nbsp;·&nbsp;
  <a href="#run-it"><b>Run it</b></a> &nbsp;·&nbsp;
  <a href="../../releases"><b>Download FacePilot</b></a> &nbsp;·&nbsp;
  <a href="docs/pitch/StudentBridge-pitch.html"><b>Pitch deck</b></a> &nbsp;·&nbsp;
  <a href="#team"><b>Team</b></a>
</p>

<p align="center">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-0a1629?style=flat-square&labelColor=050d1b">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-local_server-0a1629?style=flat-square&labelColor=050d1b">
  <img alt="Three.js" src="https://img.shields.io/badge/Three.js-VRM_avatar-0a1629?style=flat-square&labelColor=050d1b">
  <img alt="MediaPipe" src="https://img.shields.io/badge/MediaPipe-face_%26_hands-0a1629?style=flat-square&labelColor=050d1b">
  <img alt="Windows, macOS, Linux" src="https://img.shields.io/badge/Windows_·_macOS_·_Linux-0a1629?style=flat-square&labelColor=050d1b">
</p>

---

**StudentBridge won first place at EKPATHON 2026**, the annual hackathon of the National and Kapodistrian University
of Athens (27–29 November 2026).

A university lecture is delivered one way: spoken aloud, written densely, operated with a mouse. For a Deaf student,
a student with dyslexia or ADHD, or a student who cannot use their hands, each of those is a wall. Tools exist for
each wall separately, in different apps, rarely in Greek.

StudentBridge puts all three answers inside the same lesson:

| | For | What it does |
|---|---|---|
| **SignFlow** | Deaf and hard-of-hearing students | Turns the lecturer's speech, or any Greek text, into **Greek Sign Language performed by a 3D avatar**, live, beside the video. |
| **ClearNotes** | Students with dyslexia, ADHD, learning difficulties, low vision | Rewrites course material into a clear, structured version with a **local Greek language model**, checks that no fact was lost, and reads it aloud. |
| **FacePilot** | Students with motor impairments | **Controls the whole computer with head movement and facial gestures** through an ordinary webcam. |

Everything runs on the student's own computer. Lectures, notes and camera images do not leave it.

<br>

## See it work

### SignFlow: the lecture, in sign language

<p align="center"><img src="docs/media/signflow.gif" alt="A recorded NKUA lecture plays on the left. On the right, a 3D avatar signs what the professor is saying in Greek Sign Language, in real time." width="92%"></p>

Speech is transcribed locally (Whisper), reordered into Greek Sign Language grammar, and performed by a VRM
character from a library of **2,243 signs**. Each sign entered the library only after passing an automated accuracy
gate. Words with no sign are fingerspelled; English terms and code are shown as short captions instead of being
guessed. The system shows which choices were rules, which were guesses and what it could not sign.

<sub>Lecture footage: <a href="https://uniflix.uoa.gr">Uniflix</a>, NKUA, CC BY-NC-ND 4.0.</sub>

### ClearNotes: the same lesson, made clearer

<p align="center"><img src="docs/media/clearnotes.gif" alt="A student opens a course in StudentBridge, chooses the Dyslexia reading mode, and the notes are rebuilt with headings, short paragraphs and a panel listing every change." width="92%"></p>

Slides, Word files, PDFs (including scanned ones) and transcripts are parsed into one structure, adapted per
reading profile by **Krikri**, the Greek LLM from ILSP / Athena RC, running locally through Ollama, then checked by
code. If the model drops a number, a term, a formula or a negation, the original text is kept and the reason shown.
The original is always one click away, and a "What changed" panel lists every edit.

### FacePilot: the computer, with just your face

<p align="center"><img src="docs/media/facepilot.gif" alt="On macOS, a user moves the pointer with their head, opens the gesture settings and calibrates them, with no mouse or keyboard." width="92%"></p>

Head movement drives the pointer; winks, eyebrows and mouth gestures click, scroll and open an on-screen keyboard.
Every gesture is calibrated to the person using it, and there is optional eye tracking. It ships as a native desktop
app for **Windows, macOS and Linux** ([download](../../releases)), and as a browser version built into StudentBridge.

<br>

## How it fits together

```mermaid
flowchart LR
    subgraph Sources["Where lectures already live"]
        E["eClass<br/><sub>student's own tab</sub>"]
        U["Uniflix<br/><sub>recorded lectures</sub>"]
        F["Uploaded files<br/><sub>pptx · docx · pdf · vtt</sub>"]
    end

    subgraph PC["The student's computer"]
        P["StudentBridge platform<br/><sub>FastAPI · 127.0.0.1:8100</sub>"]
        CN["ClearNotes<br/><sub>parse → adapt → guard</sub>"]
        SF["SignFlow service<br/><sub>Whisper → GSL grammar → signs</sub>"]
        AV["3D signer<br/><sub>Three.js · VRM</sub>"]
        LLM["Krikri LLM<br/><sub>Ollama, local</sub>"]
        FP["FacePilot<br/><sub>MediaPipe · webcam</sub>"]
    end

    E -- "browser connector" --> P
    U -- "public pages, matched by course + lecturer" --> P
    F --> P
    P --> CN --> LLM
    P -- "lecture audio" --> SF --> AV
    SF --> LLM
    FP -- "pointer, clicks, sb:command" --> P
```

- **One lesson, three outputs.** A lesson (video, captions, slides, notes) enters the platform once. The workspace
  shows the original video, the adapted notes and the signer side by side, synced to the same timeline.
- **Meets students where the lectures are.** A Chrome extension reads the student's eClass courses from their own
  logged-in tab, without passwords, cookies or scraping. Courses are matched to recorded lectures on NKUA's Uniflix
  by title and lecturer names, and ambiguous matches go to the student to confirm. An LTI 1.3 endpoint is ready for
  official LMS integration.
- **Local by default.** The only network calls are listed in [SPEC §10](docs/SPEC.md), each with a visible switch.
  Model downloads happen once.

Contracts between the parts: [docs/SPEC.md](docs/SPEC.md) · Privacy: [docs/PRIVACY.md](docs/PRIVACY.md)

<br>

## Engineering

<table>
<tr>
<td width="50%" valign="top">

**Measured, not claimed.** Every published number is backed by a file in the repo
([SignFlow](signbridge/docs/MEASUREMENTS.md), [platform](platform/docs/MEASUREMENTS.md)). Grammar rules carry their
source, were tuned on a dev split and reported on a test split that was never tuned on. Rules that a Deaf signer
has not reviewed stay labelled as unreviewed.

</td>
<td width="50%" valign="top">

**Over 800 automated tests** across Python and JavaScript, none of which need a network, GPU, camera, microphone or
the private data. They cover accessibility (keyboard paths, contrast, axe-core WCAG checks), privacy (no off-device
calls) and the meaning guards.

</td>
</tr>
<tr>
<td valign="top">

**Greek-first.** Greek sentence splitting and syllables, a Greek LLM, an offline Greek voice and a Greek interface.
We checked the font files of popular dyslexia fonts: they contain no Greek letters, so ClearNotes embeds fonts that do.

</td>
<td valign="top">

**Accessible itself.** Every screen works by keyboard alone, with visible focus, four themes above WCAG AA, a shared
profile for font and theme, and motion that can be turned off. Principles: [docs/PRINCIPLES.md](docs/PRINCIPLES.md).

</td>
</tr>
</table>

<details>
<summary><b>Stack</b></summary>

| Layer | Technology |
|---|---|
| Platform | Python 3.12, FastAPI, SQLite, vanilla JS, Chrome extension (MV3), LTI 1.3 |
| SignFlow | faster-whisper, rule-based Greek → GSL glossing with optional LLM, Three.js + three-vrm, MediaPipe and ONNX Runtime Web for motion capture |
| ClearNotes | python-pptx, python-docx, PDF + OCR, Ollama with Krikri-8B, Piper TTS, axe-core |
| FacePilot | Python, MediaPipe Face Landmarker, OpenCV, PySide6 (Qt), PyInstaller; browser port in JavaScript |

</details>

<br>

## Run it

**Requirements:** Windows 10/11, macOS (Apple Silicon) or Ubuntu, with [Python 3.12](https://www.python.org/downloads/)
and [Git](https://git-scm.com/downloads). [Node.js LTS](https://nodejs.org) adds the browser version of FacePilot.
An NVIDIA GPU makes transcription faster but is optional.

```bash
git clone https://github.com/Anasteiro/StudentBridge.git studentbridge
cd studentbridge
```

| | Windows | macOS / Linux |
|---|---|---|
| 1. Install (once, ~15 min) | double-click `setup.bat` | double-click `setup.command` (Linux: `bash setup.command`) |
| 2. Start | double-click `start.bat` | double-click `start.command` |
| 3. Open | http://127.0.0.1:8100 opens by itself | same |

Optional: the local Greek LLM for ClearNotes (`platform/server/llm.bat` / `llm.command`, ~5 GB through
[Ollama](https://ollama.com)). Without it, ClearNotes falls back to safe rule-based changes.

The sign library is licensed research data and is not distributed with the code. Without it, the signer
fingerspells and shows labelled word cards. Step-by-step guide and troubleshooting: [docs/RUNBOOK.md](docs/RUNBOOK.md).

**FacePilot on its own:** download the app for your system from [Releases](../../releases). The builds are not code
signed, so Windows SmartScreen and macOS Gatekeeper will ask once (Windows: *More info → Run anyway*; macOS:
right-click the app → *Open*, or *System Settings → Privacy & Security → Open Anyway*).

<br>

## The pitch

The 3-minute deck we presented at EKPATHON is in [`docs/pitch/`](docs/pitch/StudentBridge-pitch.html): one HTML file
with the demo videos built in (download it and open it in a browser; arrow keys to navigate, `N` for speaker notes).

<details>
<summary><b>Slides: the problem, the landscape, the business model, the roadmap</b></summary>
<br>
<img src="docs/media/pitch-problem.png" alt="The problem: education is for everyone, but the way it is delivered does not meet every student's needs. Three barriers: the lecture doesn't reach deaf students, text becomes a wall for students with dyslexia or ADHD, the mouse becomes a barrier for students with motor impairments.">
<br><br>
<img src="docs/media/pitch-landscape.png" alt="Comparison table: Hand Talk and Ava partly cover sign language, Enable Viacam and Camera Mouse cover face control, Helperbird and BeeLine Reader cover text adaptation. StudentBridge covers all three in one learning environment.">
<br><br>
<img src="docs/media/pitch-business-model.png" alt="Business model in three phases: B2C with a free tier and a subscription of about 5 euros a month, then partnerships with universities and companies, then nationwide public-sector rollout.">
<br><br>
<img src="docs/media/pitch-roadmap.png" alt="Roadmap: improve (scientific vocabulary and facial expressions for the avatar, eye tracking in FacePilot, text-to-speech for blind students), reach students with disabilities, expand to every Greek university.">
</details>

<br>

<p align="center"><i>“We don’t believe students should have to adapt to education.<br>
We believe education should adapt to the student.”</i><br>
<sub>Closing line of the EKPATHON pitch</sub></p>

<br>

## What's next

- **Review by Deaf signers.** No sign has been judged by a Deaf signer of Greek Sign Language yet. A review tool is
  built ([docs/SIGNER_REVIEW.md](docs/SIGNER_REVIEW.md)), and that review comes before any claim of correct signing.
- **A more expressive signer.** Facial expressions carry grammar in sign language. Next is an avatar with a full
  facial rig, driven by whole-body motion capture (body, fingers and face) from video.
- **Wider vocabulary** for university subjects, and **text-to-speech for blind students**.
- **Pilots with NKUA departments** that already publish lectures on Uniflix.

<br>

## Team

<table>
<tr>
<td align="center" width="25%"><b>Anastasis Anastasiou</b><br><sub>SignFlow &amp; AI</sub><br><a href="https://github.com/Anasteiro">@Anasteiro</a></td>
<td align="center" width="25%"><b>Konstantinos Samarinas</b><br><sub>FacePilot &amp; backend</sub><br><a href="https://github.com/konsamarinas">@konsamarinas</a></td>
<td align="center" width="25%"><b>Christos Milaios</b><br><sub>Presentation &amp; frontend</sub><br><a href="https://github.com/bindos-milaios">@bindos-milaios</a></td>
<td align="center" width="25%"><b>Sofia Dimitriou</b><br><sub>Business &amp; strategy</sub><br><a href="https://github.com/dimitriousofia">@dimitriousofia</a></td>
</tr>
</table>

<p align="center"><img src="docs/media/ditclusion-logo.webp" alt="DITclusion logo" width="180"><br>
<sub>Team DITclusion · National and Kapodistrian University of Athens</sub></p>

<br>

## Credits and licences

Built on open work: [Whisper](https://github.com/openai/whisper) via faster-whisper,
[Krikri](https://huggingface.co/ilsp) (ILSP / Athena RC), [MediaPipe](https://developers.google.com/mediapipe),
[Three.js](https://threejs.org) and [three-vrm](https://github.com/pixiv/three-vrm), [Piper](https://github.com/rhasspy/piper),
and the GSL dataset (CERTH / University of Patras). The sign library draws on Dicta-Sign, the GSL dataset and Spread
the Sign, under their own non-commercial and research terms; it is therefore not part of this repository.
Full list: [docs/LICENCES.md](docs/LICENCES.md).

<p align="center"><sub>Built in Athens, November 2026.</sub></p>
