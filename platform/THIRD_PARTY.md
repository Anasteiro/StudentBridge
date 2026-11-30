# Third-party software in UniBridge

| Component | Used for | Licence | How it is included |
|---|---|---|---|
| [FastAPI](https://github.com/fastapi/fastapi), [Uvicorn](https://github.com/encode/uvicorn) | local web server | MIT / BSD-3 | pip dependency |
| [python-pptx](https://github.com/scanny/python-pptx), [python-docx](https://github.com/python-openxml/python-docx) | reading PowerPoint / Word | MIT | pip dependency |
| [pypdf](https://github.com/py-pdf/pypdf) | simple PDF text extraction | BSD-3 | pip dependency |
| [Pillow](https://github.com/python-pillow/Pillow) | resizing / converting pictures | MIT-CMU (HPND) | pip dependency |
| [wordfreq](https://github.com/rspeer/wordfreq) | Greek word frequency (rare words, glossary candidates, difficulty) | MIT (code), CC BY-SA 4.0 (data) | pip dependency |
| [lameenc](https://github.com/chrisstaite/lameenc) (optional) | MP3 encoding of audio downloads | LGPL-3.0 | optional pip dependency (setup_voice) |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) (optional) | offline Greek text-to-speech | GPL-3.0 | installed by the user (setup_voice) and run as a **separate program** (its own local HTTP server); not part of UniBridge's code |
| Piper voice `el_GR-rapunzelina-medium` | the Greek voice | trained on the CC0 Greek Single Speaker Speech Dataset; voice files MIT (rhasspy/piper-voices) | downloaded by the user, not bundled |
| Didact Gothic, Noto Sans, Fira Sans, Fira Mono, Commissioner | fonts with Greek letters, embedded in generated pages | SIL Open Font License 1.1 | `web/fonts/*.woff2` (from Fontsource, unmodified) + each LICENSE file |
| [Docling](https://github.com/docling-project/docling) (optional) | advanced PDF understanding | MIT (code); its models have their own licences | optional pip dependency, not bundled |
| [axe-core](https://github.com/dequelabs/axe-core) 4.14.1 | WCAG checks of the generated page | MPL-2.0 | `web/vendor/axe-core/axe.min.js` + `el.json` (Greek), unmodified, with its LICENSE |
| [Ollama](https://ollama.com) | runs the language model locally | MIT | installed separately by the user |
| [Llama-Krikri-8B-Instruct](https://huggingface.co/ilsp/Llama-Krikri-8B-Instruct) (ILSP, Athena RC) | Greek rewriting | Llama 3.1 Community License | downloaded by the user through Ollama, not bundled |

Ideas, not code, were taken from SimplifyMyText / klartext (TU Dresden) and Equalify Reflow (University of Illinois
Chicago, AGPL-3.0). No code from Equalify Reflow is included.
