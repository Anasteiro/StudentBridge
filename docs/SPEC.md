# StudentBridge SPEC: architecture and contracts (the canon)

If code and this SPEC disagree, the code is wrong or the SPEC must be updated explicitly in the same change.

## 1. Shape
A **modular monolith plus one service**, all on the student's computer:

```
browser ──► platform  (FastAPI, 127.0.0.1:8100)  ClearNotes, content library, lessons, workspace, profile, LTI
   │            └──HTTP──► signbridge (FastAPI, 127.0.0.1:8000)  /api/match, /embed, /ws/live
   ├── facepilot (ES module, runs in the page; camera never leaves the browser)
   └── StudentBridge Connector extension (eClass/Delos → platform /api/connect/*)
FacePilot Desktop (facepilot/desktop, Windows .exe): the same engine in Python (parity-tested frame for frame),
   controls the whole computer; built by facepilot/desktop/build.bat, offered by GET /api/facepilot/desktop
Ollama (127.0.0.1:11434): Krikri, used by both ClearNotes and SignBridge glossing
```
SignBridge stays its own process (heavy speech/pose dependencies, own release cycle). The platform never imports
SignBridge Python; it calls it over HTTP and embeds its player in an iframe.

## 2. Platform APIs (P owns)
Existing: `/api/status`, `/api/jobs*` (ClearNotes), `/api/library*`, `/api/connect/*`, `/lti/*`, `/api/me`.
Built:
- `GET/PUT /api/profile`, `POST /api/profile/reset` → the **shared profile** (section 4). PUT takes a partial patch,
  deep-merged and validated (unknown keys dropped, numbers clamped). Not reachable from the connector extension.
- `GET /api/lessons`, `GET|DELETE /api/lessons/{id}`, `POST /api/lessons` (section 5),
  `POST /api/lessons/from-course/{course_id}` (captions + readable files + video link of a library course; reuses an
  existing lesson for the same captions).
- `GET /api/lessons/{id}/content` → `{lesson, cues:[{start,end,text}], materials, blocks:[{block_id, material,
  section, kind, text, items}], alignment}` with `alignment` as in section 6.
- `GET /api/sign/status` → `{available, url, embed}` (probes 127.0.0.1:8000 only). The workspace talks to SignBridge
  through the `/embed` iframe (section 3), so no `/api/sign/plan` proxy was needed.
- Uniflix (SPEC §10): `GET|PUT|DELETE /api/library/courses/{id}/uniflix` (link + candidates with evidence;
  `?refresh=1` lists without relinking), `GET /api/library/courses/{id}/lectures` (each with `mine`, `captions`),
  `POST /api/uniflix/lectures/{video_id}/open?course_id=` (lesson with `video.kind="uniflix"`, `video.src`),
  `POST|GET /api/lessons/{id}/captions` (local Whisper through SignBridge `POST|GET|DELETE /api/lecture-captions`).
  Connector status payload carries `instructors` and `video_links` per course. Profile: `connections.uniflix`.
- `/facepilot/src|vendor|models/*` served from the repo's `facepilot/` folder (no listing).
- Pages: `/` (home), `/clearnotes`, `/library`, `/workspace/{lesson_id}`, `/settings`, `/insights`. All pages use
  `web/sb.css` + `web/sb-shell.js` (navigation, profile, `sb:command` keys, FacePilot loader).

## 3. SignBridge APIs used by others (S owns)
User-facing name: **SignFlow** (pre-pitch rename, display only; folder, package, routes and ids stay `signbridge`).
- `POST /api/match {text}` → `{tokens, coverage, plan}` (exists).
  Token types the player must handle: `sign` (a recorded sign), `spell` (fingerspelled real word), `caption` (shown as
  short text: English/acronym/number/code; `reason: "unclear"` + `word: "?"` = a recognition error, never signed or
  spelled, `heard` keeps the raw text for logs only), `uncertain` (matcher's non-word guard: a brief visible «?», relaxed
  hands). Nothing the recogniser invented is ever signed (review R0-1; server/wordcheck.py + wordpolicy.py).
- `WS /ws/live?vocab=<comma-separated lecture terms>`: 16 kHz mono PCM in; `final`/`partial`/`status` out. `vocab` is
  cleaned and capped (400 chars) and given to the recogniser as context and to the non-word check as known stems.
- `GET /embed`: a minimal page with only the avatar, for an iframe. `?honesty=host` hides its "automatic, prototype,
  not an interpreter" footer when the host page shows that label itself (the platform: the «Πρωτότυπο» badge).
  **postMessage contract**:
  - parent → iframe: `{type: "sb.sign", id, text, speed?}`, `{type: "sb.stop"}`, `{type: "sb.settings", speed, avatar?, captions?}`
  - parent → iframe (live): `{type: "sb.live", on, vocab?}` → iframe → parent `{type: "sb.live.state", state}`, `{type: "sb.caption", text, final}` (the platform never shows caption text: owner decision)
  - iframe → parent: `{type: "sb.ready"}`, `{type: "sb.started", id}`, `{type: "sb.done", id, coverage, notes:[{word, kind: "sign|spelled|missing|unreviewed"}]}`, `{type: "sb.error", id, message}`,
    `{type: "sb.avatar", ok, avatar, message?}` (answer to `sb.settings.avatar`; a character that fails to load keeps the one on screen)
- Characters: `GET /api/avatars` → `[{id, name, url, custom, vrm?, title?, author?, licence?, commercial?, warnings?, mb?}]`
  (defaults from the data zip first), `POST /api/avatars` multipart `file` (+ `name`, `replace=<id>`) → the stored entry or
  400 with a Greek reason, `DELETE /api/avatars/{id}` (own characters only). Only VRM 0.x/1.0 with the signing skeleton;
  parsed as data, never executed; no outside URIs; ≤ 64 MB, ≤ 12 own characters; stored in `signs/avatars/user/`
  (git-ignored). Writes from foreign origins are refused by the origin guard.
  - The iframe accepts messages only from origins in `SB_EMBED_ORIGINS` (default `http://127.0.0.1:8100,http://localhost:8100`) and sends only to that origin. `Content-Security-Policy: frame-ancestors` the same list.

## 4. Shared profile (P owns the store; everyone reads it)
Stored at `platform/server/data/profile.json` (local only, never uploaded):
```json
{"version": 1,
 "needs": ["dyslexia", "adhd", "lowvision", "deaf", "motor"],
 "reading_profile": "dyslexia",
 "theme": "auto|light|cream|dark|contrast", "font_scale": 1.0,   // 0.8-2.0
 "sign": {"enabled": true, "speed": 1.0, "show_spelled": true, "avatar": ""},   // "" default | "none" | "/avatars/[user/]x.vrm"
 "facepilot": {"enabled": false, "sensitivity": 0.5, "dwell_ms": 1200, "select": "blink|dwell|both", "thresholds"?: {...}},
 "tts": {"rate": 1.0}}
```
Pages get it from `GET /api/profile` and broadcast changes with `window.dispatchEvent(new CustomEvent("sb:profile", {detail: profile}))`.
FacePilot and the SignBridge iframe receive settings through `sb:profile` / `sb.settings`, never by reading files.

## 5. Lesson
```json
{"id": "...", "title": "...", "course_id": "...",
 "video": {"kind": "file|url|delos", "resource_id": "...", "url": "..."},
 "captions_resource_id": "...", "material_resource_ids": ["..."], "created": 0}
```
A lesson only groups library resources; files stay in the library. Delos videos are `kind: "delos"` with a link
(the video is not downloaded); the workspace then shows captions + notes and a "watch on Delos" button.

## 6. Alignment (P5)
```json
{"lesson_id": "...", "method": "lexical-dp|slides-order|none",
 "blocks": [{"block_id": "s3-b2", "start": 125.4, "end": 171.0, "confidence": 0.71}],
 "coverage": 0.8}
```
`confidence < 0.35` → `start/end = null` (no fake sync); the UI then offers "jump" only for aligned blocks.

## 7. FacePilot (F owns)
ES module `facepilot/src/facepilot.js`:
```js
const fp = await FacePilot.start({ video?: HTMLVideoElement, settings, onState? });  // asks for the camera
fp.update(settings); fp.pause(); fp.resume(); fp.stop();
```
It never touches page internals. It emits `window.dispatchEvent(new CustomEvent("sb:command", {detail: {action, source: "facepilot"}}))`
with `action` in: `next`, `prev`, `scroll-down`, `scroll-up`, `play-pause`, `select`, `back`, `toggle-sign`, `toggle-adapted`.
Pages decide what each action means. Elements a user can reach with `next/prev` carry `data-sb-target`.
Model files load from `/facepilot/models/` (downloaded by setup; not in git). No frame, landmark or image leaves the page.
**Desktop** (`facepilot/desktop/`): `engine.py` = engine.js in Python, held to `tests/fixtures/engine_expected.json`
(regenerated from engine.js by `tests/make_engine_expected.mjs`; a Node test fails if it is stale). Mouse mode (any
program) or keys mode; F9 pauses from anywhere; corner failsafe; MediaPipe Python pinned 0.10.21 (newer versions carry
an analytics logger: SPEC §10); the build refuses to ship a binary containing one (`tools_scan.py`).

## 8. Commands every page handles (`sb:command`)
Keyboard equivalents so nothing depends on the camera: `J/K` = next/prev, `Space` = play-pause, `Enter` = select,
`Esc` = back, `S` = toggle-sign, `A` = toggle-adapted (only when focus isn't in a text field).

## 9. Ports
platform 8100 · signbridge 8000 · Ollama 11434 · mocks: eClass 8300, Delos 8301, LTI 8400.

## 10. Standing decisions
Decisions that shape the whole system. Each entry records who approved it and why.

**Approved network calls** (principle 2, docs/PRINCIPLES.md: every call off 127.0.0.1 is listed here and has a visible switch)
- **Uniflix recorded lectures (owner approved).** Two calls, both behind Settings > Συνδέσεις > Uniflix (profile
  `connections.uniflix`, default on):
  1. The platform reads PUBLIC pages of uniflix.uoa.gr only (`/vod/courses`, `/vod/search?c=|d=`, `/vod/player?id=`),
     without cookies or login, cached (catalogue 24 h, lists 1 h), at most one request a second. Nothing about the
     student is sent. Uniflix metadata is for personal non-commercial use (its terms) and is shown to this student only.
  2. For captions, SignBridge reads the lecture's audio from the university's video server (https, *.uoa.gr only) and
     transcribes it with LOCAL Whisper (never the Groq cloud option). Captions stay on this computer as a library file.
  Videos are CC BY-NC-ND: we play the original unchanged and credit it; the captions are for this student's own use and
  are not shared. Matching eClass course -> Uniflix course: a link inside eClass, else title + at least one eClass
  lecturer among the Uniflix lecturers; title alone is only a suggestion the student confirms (same titles exist in
  several departments). The connector also reads lecturer names and Uniflix links from the course home, links and
  video pages (same-origin GETs in the student's tab).
- **Local Whisper model download (owner approved).** The first transcription downloads the Whisper model (large-v3 on
  GPU, small on CPU, as speech.py does for live mode) from Hugging Face once.
- **MediaPipe Python pinned to 0.10.21 (measured).** Releases 0.10.35+ (and 1.x) carry a Google analytics logger in
  the native library (clearcut → play.googleapis.com) that runs without being asked: seen live while FacePilot Desktop
  loaded its model. That is a network call off this computer, so every Python use of MediaPipe pins 0.10.21 (clean,
  same Tasks API) and builds scan their binaries for the logger. The browser WASM is clean.

**Architecture and process**
- **Monorepo.** `platform/` (ClearNotes), `signbridge/` and `facepilot/` live in one repo; tracks talk to each other
  only through the contracts in this file.
- **Modular monolith + one service.** SignBridge runs as its own local service (heavy speech/pose stack); the platform
  calls it over HTTP and embeds its `/embed` player. No cross-imports between tracks (§1).
- **FacePilot in the browser** (MediaPipe Face Landmarker): no install, works on every page, camera stays in the page.
- **FacePilot Desktop .exe (owner request).** Besides the browser version, FacePilot ships as a downloadable Windows
  app that controls the whole computer. It reuses the browser engine's logic (Python port, parity-tested), MediaPipe +
  OpenCV + PyAutoGUI; PyInstaller is a BUILD-time dependency only. Runs fully offline; the model is bundled. Unsigned
  build (SmartScreen warning stated on the download page); code signing is a later owner decision.
- **eClass access = the student's own tab** (StudentBridge Connector). No password collection, no scripted logins.
  LTI 1.3 is built for the official route later.
- **Review.** Nobody reviews their own work; `main` only changes with all tests green.

**Product decisions that shape the UI (owner)**
No live-lecture page and no 4-profile page (profiles live inside ClearNotes). No subtitle text on screen anywhere:
subtitles are made locally only to drive the signer. Nothing built from the lecturer's speech is shown: «Ρώτα τη
διάλεξη» answers from slides/files only. «Άνοιγμα στο ClearNotes» opens ClearNotes in the same tab
(`/clearnotes?resource=<id>&name=…`).

## 11. Route index (platform, 127.0.0.1:8100). `tests/test_spec_routes.py` fails if code and this list disagree.
- **/api/adapt**: `POST /api/adapt/compare`
- **/api/connect**: `GET /api/connect/ping` · `POST /api/connect/code` · `POST /api/connect/delos/lecture` · `POST /api/connect/eclass/import` · `POST /api/connect/eclass/link` · `POST /api/connect/eclass/status` · `POST /api/connect/pair` · `POST /api/connect/revoke`
- **/api/explain**: `POST /api/explain`
- **/api/facepilot**: `GET /api/facepilot/desktop/download` · `GET /api/facepilot/desktop`
- **/api/feedback**: `POST /api/feedback`
- **/api/insights**: `GET /api/insights`
- **/api/jobs**: `GET /api/jobs/{job_id}/audio` · `GET /api/jobs/{job_id}/docx` · `GET /api/jobs/{job_id}/download` · `GET /api/jobs/{job_id}/fixed` · `GET /api/jobs/{job_id}/view` · `GET /api/jobs/{job_id}` · `POST /api/jobs/{job_id}/audio` · `POST /api/jobs/{job_id}/cancel` · `POST /api/jobs`
- **/api/lecturer**: `GET /api/lecturer/check/{rid}` · `POST /api/lecturer/check`
- Ask (`POST /api/lessons/{lid}/ask`) → `{answer, mode, citations, note, ms}`; mode `answer` (checked, from the lecture's
  slides/files, cited) · `passages` · `general` (nothing in the lecture: the local model answers, always labelled «Γενική
  απάντηση», owner decision) · `none`.
- **/api/lessons**: `DELETE /api/lessons/{lid}` · `GET /api/lessons/{lid}/captions` · `GET /api/lessons/{lid}/content` · `GET /api/lessons/{lid}/terms` · `GET /api/lessons/{lid}` · `GET /api/lessons` · `POST /api/lessons/from-course/{cid}` · `POST /api/lessons/{lid}/ask` · `POST /api/lessons/{lid}/captions` · `POST /api/lessons`
- **/api/library**: `DELETE /api/library/courses/{cid}/uniflix` · `DELETE /api/library/courses/{cid}` · `DELETE /api/library/resources/{rid}` · `DELETE /api/library/source/{source}` · `GET /api/library/courses/{cid}/lectures` · `GET /api/library/courses/{cid}/uniflix` · `GET /api/library/courses/{cid}` · `GET /api/library/resources/{rid}/file` · `GET /api/library` · `POST /api/library/demo` · `POST /api/library/resources/{rid}/open` · `POST /api/library/upload` · `PUT /api/library/courses/{cid}/uniflix`
- **/api/me**: `GET /api/me` · `POST /api/me/erase`
- **/api/profile**: `GET /api/profile` · `POST /api/profile/reset` · `PUT /api/profile`
- **/api/sign**: `GET /api/sign/status`
- **/api/status**: `GET /api/status`
- **/api/tts**: `POST /api/tts`
- **/api/uniflix**: `POST /api/uniflix/lectures/{vid}/open`
- **/lti/launch**: `POST /lti/launch` · `GET /lti/login` · `POST /lti/login`
- **/lti/status**: `GET /lti/status`
- **pages**: `GET /` · `GET /clearnotes` · `GET /how` · `GET /insights` · `GET /library` · `GET /privacy` · `GET /settings` · `GET /workspace/{lesson_id}`
