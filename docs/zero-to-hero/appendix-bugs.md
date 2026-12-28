# Known limitations and bugs

[Contents](README.md)

Found by reading the code. Nothing was fixed.

| # | Problem | Where | Effect | Severity |
|---|---|---|---|---|
| B1 | A number found anywhere in the hits passes the check, and that passage is added as a citation | `spacerag/verification.py:31-36` | a wrong fact with a real number can pass | High |
| B2 | No lock on the shared library | `app.py:39-48`, `spacerag/store.py:81-89` | simultaneous edits can misalign chunks and vectors | Medium |
| B3 | A failed document only prints `FAIL`, the script still succeeds, and the index is not rebuilt on later starts | `scripts/build_index.py:24-25`, `start.ps1:56-62` | documents can stay missing | Medium |
| B4 | A failed download drops the entry from the manifest; the website builder then fails if it is a featured file | `scripts/download_documents.py:66-69`, `scripts/make_site.py:188-192` | site build error | Medium |
| B5 | Stored SHA-256 is never verified; a fresh setup rewrites a tracked file | `scripts/download_documents.py:55-69` | changed files unnoticed | Medium |
| B6 | Launcher ignores `SPACERAG_MODEL` and `SPACERAG_OLLAMA_URL` | `start.ps1:33,43-45` | wrong model pulled or checked | Low |
| B7 | Split comparisons score up to 10 passages under "@5" metrics | `spacerag/pipeline.py:34`, `spacerag/evaluation.py:26-34` | metric labels are inexact | Low |
| B8 | Website counts are typed by hand | `scripts/make_site.py:206` | can go stale | Low |
| B9 | Website saved answers can differ slightly from the live app (2 of 23 differed in wording on 2026-12-28, same facts) | `data/question_sheet.json` | minor mismatch | Low |
| B10 | Demo guide says "Evaluation tab"; the tab is "Scorecard" | `docs/DEMO.md:10`, `app.py:245` | confusion | Low |
| B11 | Missing line break in the generated script (`}saved.forEach`) | `scripts/make_site.py:118` | works, but untidy | Low |
| B12 | `torch>=2.6` not pinned; no lock file | `requirements.txt:5` | builds can differ | Low |
| B13 | Typing animation ignores reduced-motion | `scripts/make_site.py:101-118` | accessibility | Low |

Limits (by design): no OCR, plain-text tables, small model, comparisons need both agency names, no login.
