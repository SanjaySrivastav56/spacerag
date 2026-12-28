# Coverage

Repository state used for this book: commit `710e5ca`, branch `main`, 2026-12-28.

## Tracked files (46)

| File | Lines | Kind | Covered in |
|---|---|---|---|
| `.gitignore` | 8 | config | 10 |
| `.streamlit/config.toml` | 16 | config | 8, 9 |
| `README.md` | 112 | doc | 1, 10 |
| `SpaceRAG.bat` | 3 | launcher | 4, 10 |
| `start.ps1` | 77 | launcher | 4, 5, 10 |
| `app.py` | 254 | source | 4, 8 |
| `conftest.py` | 4 | test setup | 4, 10 |
| `requirements.txt` | 9 | dependencies | 3, index |
| `spacerag/__init__.py` | 1 | source | 4 |
| `spacerag/config.py` | 36 | source | 4, commands |
| `spacerag/pdf.py` | 52 | source | 4 |
| `spacerag/preprocess.py` | 49 | source | 4 |
| `spacerag/chunking.py` | 51 | source | 4, 7 |
| `spacerag/embeddings.py` | 26 | source | 4, 7 |
| `spacerag/store.py` | 143 | source | 4, 6 |
| `spacerag/retrieval.py` | 56 | source | 4, 7 |
| `spacerag/generation.py` | 100 | source | 4, 7 |
| `spacerag/verification.py` | 59 | source | 4, 7, 9 |
| `spacerag/pipeline.py` | 56 | source | 4, 5 |
| `spacerag/evaluation.py` | 142 | source | 4, 7 |
| `spacerag/theme.py` | 100 | source | 4, 8 |
| `scripts/download_documents.py` | 74 | script | 4, 5, 6 |
| `scripts/build_index.py` | 37 | script | 4, 6 |
| `scripts/run_benchmark.py` | 68 | script | 4, 7 |
| `scripts/make_pdfs.py` | 78 | script | 4 |
| `scripts/make_site.py` | 237 | script | 4, 8 |
| `tests/test_spacerag.py` | 217 | tests | 10 |
| `data/catalog.json` | 20 | input data | 6 |
| `data/sources.json` | 247 | generated manifest | 6 |
| `data/examples.json` | 35 | UI data | 8 |
| `data/question_sheet.json` | 127 | saved answers | 8 |
| `data/guide/About_SpaceRAG.pdf` | binary | generated | 4, 6 |
| `SpaceRAG_Questions.pdf` | binary | generated | 4 |
| `assets/spacerag.ico` | binary | icon | 4 |
| `docs/index.html` | 169 | generated website | 8, 10 |
| `docs/.nojekyll` | 0 | Pages marker | 10 |
| `docs/screenshot.png` | binary | image | 10 |
| `docs/DEMO.md` | 22 | doc | 13 |
| `docs/DEPLOYMENT.md` | 59 | doc | 10 |
| `eval/questions.json` | 1203 | benchmark data | 7 |
| `eval/dev_questions.json` | 213 | tuning data | 7 |
| `eval/comparison_holdout.json` | 11 | test data | 7 |
| `eval/results/latest.json` | 2825 | generated result | 7 |
| `eval/results/comparison_holdout.json` | 10 | generated result | 7 |
| `eval/results/metrics.png` | binary | generated chart | 7 |
| `eval/results/categories.png` | binary | generated chart | 7 |

All 46 are listed above. The book itself (`docs/zero-to-hero/`) was added after these files and is not counted.

## Not tracked (created at run time)

`data/corpus/` (18 PDFs), `data/index/index.npz`, `data/uploads/`, `__pycache__/`.

## Not present in this repository

CI/CD workflows, Dockerfile, database server, ORM, REST API of its own, authentication, background job queue, lock file.

## Existing documentation

`README.md`, `docs/DEMO.md`, `docs/DEPLOYMENT.md`. No earlier Zero to Hero book was found. These files were not changed.

## Topic checklist

- [x] 1 Overview
- [x] 2 Architecture
- [x] 3 Technology decisions
- [x] 4 Code deep dive
- [x] 5 End-to-end execution
- [x] 6 Backend and data
- [x] 7 AI/ML
- [x] 8 Frontend
- [x] 9 Security and reliability
- [x] 10 Testing and deployment
- [x] 11 Limitations and improvements
- [x] 12 Exercises
- [x] 13 Interview preparation
- [x] 14 Rebuild guide
- [x] Glossary, technology index, bugs, commands, cheat sheet
