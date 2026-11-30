# The data: what we have, where it came from, how it travels

## The short version

- **Code** → this git repository. Everyone pulls and pushes.
- **Sign library** (`server/signs/`) → **one private zip**, made with `share_data.bat` and installed with `install_data.bat`. Never in git, never public.
- **Big downloaded models** (Whisper, RTMPose, Krikri) → each PC downloads them itself on first use. Never shared.
- **Your settings and keys** (`server/settings.txt`) → stay on your PC. Never shared.

## Why the library isn't in git

1. **Size and churn.** Over a thousand motion files that change every time someone records or approves a sign. Git is bad at that, and GitHub refuses files over 100 MB.
2. **Licences.** Part of the library is derived from research datasets that allow use for a non-commercial project like ours, but **not public redistribution**. A private zip shared inside the team respects that. A public repo or a public link would not.

## What's in the sign library

```
server/signs/
├── library.json        the vocabulary: id, gloss (e.g. ΒΙΒΛΙΟΘΗΚΗ), Greek trigger words
├── library.core.json   the starter vocabulary shipped with the code (used if library.json is missing)
├── lexicon.json        the quality gate: every recorded version, its status and where it came from
├── poses/              one JSON motion file per sign version (bone rotations over time)
│   └── letter-*.json   the 24 fingerspelling letters (these ARE in git)
├── clips/              signs kept as short videos (few)
├── avatars/            3D characters (.vrm); default.vrm is in git
└── meta/               lecture plan, import records, the SignAvatars/Dicta-Sign gloss list
```

Every version in `lexicon.json` has a **status**:

| Status | Plays? | Meaning |
|---|---|---|
| `approved` | ✅ | a person checked it |
| `unreviewed` | ✅ | older signs from before the quality gate |
| `pending` | ❌ | new; waiting for review on `http://localhost:8000/review` |
| `needs_correction` / `rejected` | ❌ | checked and found wrong |

**Rule: a pending version never plays until someone approves it.** Imports and new recordings always enter as pending.

## Where every piece came from

| Source | What we use | Licence / terms | In git? |
|---|---|---|---|
| **GSL Dataset** (Adaloglou, Kosmopoulos et al., NTUA/CERTH; Zenodo 3941811) | `server/data/gsl_pairs.json`: 409 Greek ↔ ΕΝΓ gloss sentence pairs (train 276 / dev 74 / test 59) for evaluation; early isolated signs | **CC BY 4.0**: credit the authors | pairs: yes |
| **SignAvatars** (Imperial College & Tencent, ECCV 2024), HamNoSys subset from **Dicta-Sign** | ~900 Greek signs as SMPL-X motion, converted by `server/smplx_import.py`; their gloss list `meta/dictasign_gsl.json` | **non-commercial research only, access by request** | **no**: data zip only |
| **Spread the Sign** (European Sign Language Centre) | Greek sign videos turned into motion on our PCs | the site publishes **no reuse licence** | **no**: data zip only, and only if the owner decides to include them |
| **Signo** | the 24 Greek fingerspelling handshapes | MIT | yes |
| **spacy-lookups-data** | Greek dictionary forms (`server/data/el_lemma.json.gz`) | MIT | yes |
| **Our own recordings** | lecture vocabulary, recorded with `web/recorder.html` | ours | data zip |

The full list, including every model and library: [THIRD_PARTY.md](../THIRD_PARTY.md).

Every motion file records its origin (`"source": "dictasign:gsl_123"` etc.), so the licence travels with the sign. `tools/data_pack.py info` counts signs per source.

## The rules for the data zip

1. **Private channels only:** a GitHub **Release in this private repo**, or a **Drive folder shared with named team members**. Never "anyone with the link", never a public upload.
2. **Non-commercial.** This is a university hackathon project. If SignBridge ever becomes a product, the SignAvatars-derived and Spread-the-Sign-derived signs must be removed or re-licensed first. The `source` field makes that a one-line filter.
3. **Credit** the GSL Dataset authors in the pitch and any write-up.
4. **One owner per release.** Whoever makes a new data zip says so in the chat, so two people don't overwrite each other's work. Installing always backs up your current library first.

## Making and installing a data zip

**Make** (the person with the newest library):
1. Close `start.bat`.
2. Double-click `server/share_data.bat`. You get `SignBridge_data_YYYY-MM-DD.zip` in the project folder, with a summary: signs, motion files, sources.
3. Upload it (see "Hosting it" below) and post in the chat: date, number of signs, what changed.

**Install** (everyone else):
1. Download the zip.
2. Double-click `server/install_data.bat` and drag the zip in.
3. Restart `start.bat`.

It refuses anything that isn't a SignBridge data zip, and it never writes outside `server/signs/`.

## Hosting it

| Option | How | Limit | When |
|---|---|---|---|
| **GitHub Release** (recommended) | repo → *Releases* → *Draft a new release* → tag `data-<date>` → drag the zip into *Attach binaries* → *Publish* | 2 GB per file; visible only to repo collaborators | the zip is under 2 GB |
| **Google Drive / OneDrive** | upload to a folder, *Share* → add each teammate's email, *Restricted* | your storage | the zip is larger, or someone has no GitHub account |

Don't commit the zip to the repository itself. `.gitignore` blocks `*.zip` for exactly this reason.

## The datasets used for measuring

- `server/data/gsl_pairs.json`: the 409 pairs, split into **train** (look at it freely), **dev** (tune on it) and **test** (measure once, at the end, after the team agrees). The test numbers in the README were measured once.
- `tools/eval/phase5/demo_sentences.txt`: 30 sentences written *before* the grammar rules, so they can't have been cherry-picked. Use them for demos and for the Deaf-signer check.
- `baselines/`: saved results of every measurement, so a change can be compared with what came before.
