# SpaceRAG: space mission research assistant

Ask questions about NASA and ISRO mission documents and get answers with document and page citations. If the documents do not give enough evidence, it replies:

> Information not found in the uploaded documents.

It runs on your own computer with a local Ollama model. No paid API, LangChain or LlamaIndex.

## 🚀 Live demo

**SpaceRAG is live online.** Open it on a phone or computer, with nothing to install.

[![Live demo](https://img.shields.io/badge/%F0%9F%9F%A2_LIVE-Open_SpaceRAG-7c3aed?style=for-the-badge)](https://spacerag-project.vercel.app)

- **Live demo:** https://spacerag-project.vercel.app
- **Backup link:** https://sanjaysrivastav56.github.io/spacerag/

Tap a question to see its saved answer, with the document and page it came from. The online demo does not run the AI model. To ask your own questions, run the app on your computer using the steps below.

![SpaceRAG app](docs/screenshot.png)

## Start it with one click (Windows)

1. Install [Python 3.13](https://www.python.org/downloads/) and [Ollama](https://ollama.com/download). No Ollama account is needed.
2. Double-click **SpaceRAG.bat**.

The app opens at http://localhost:8501. The first start downloads the model and documents and builds the index, so it needs the internet and several minutes. It also puts a SpaceRAG shortcut on your Desktop. Keep the black window open while you use the app.

Not sure what to ask? Open [SpaceRAG_Questions.pdf](SpaceRAG_Questions.pdf) or click an example in the app.

## How it works

```mermaid
flowchart LR
    A[PDF] --> B[PyMuPDF text with page numbers]
    B --> C[Cleaning]
    C --> D[Overlapping chunks]
    D --> E[bge-small embeddings]
    E --> F[(NumPy index)]
    Q[Question] --> G[Cosine similarity search]
    F --> G
    G --> H{Similar enough?}
    H -- no --> N[Information not found]
    H -- yes --> I[Ollama answers from the passages]
    I --> J{Citation, numbers and words check}
    J -- fail --> N
    J -- pass --> K[Answer with page citations]
```

| Part | Choice |
|---|---|
| Answer model | `qwen2.5:1.5b`, small enough for an 8 GB laptop |
| Embedding model | `BAAI/bge-small-en-v1.5` |
| Chunks | up to 180 words, about 40 words overlap, never across pages |
| Retrieval | top 5 by cosine similarity |
| NASA against ISRO | splits the question in two, answers each from its own agency, and needs evidence for both |

Page numbers are PDF page numbers, which can differ from printed ones.

## Documents

18 public documents: 7 from ISRO and 11 from NASA, plus a short project guide in `data/guide`. `data/sources.json` records each source link, publication date where known, size and checksum. The PDFs are downloaded, not stored in the repository.

## Evaluation

50 questions in `eval/questions.json`: 12 factual, 9 technical, 8 comparative, 7 cross-document, 4 multi-page and 10 unanswerable. The similarity threshold was tuned on 12 separate questions in `eval/dev_questions.json`.

```powershell
python scripts\run_benchmark.py
```

### Measured results

| Metric | Result | Meaning |
|---|---|---|
| Precision@5 | 49% | Share of the 5 retrieved passages that come from a correct page |
| Recall@5 | 83% | Share of the correct pages that were retrieved |
| MRR | 0.85 | How high the first correct passage ranks (1 is best) |
| Answer correctness | 68% | Share of answerable questions whose answer contains the expected facts |
| Citation accuracy | 65% | Share of citations that point to a correct page |
| Unsupported answers | 3% | Share of given answers with no correct page cited, or to unanswerable questions |
| Correct abstention | 90% | Share of unanswerable questions that were refused |
| False abstention | 18% | Share of answerable questions that were refused |

Median time was about 13 seconds per question, including instant refusals. Full results are in `eval/results/latest.json`.

![Correct outcome by question type](eval/results/categories.png)

### Where it fails

- **NASA against ISRO comparisons are still the weakest part.** The app now splits a comparison into one question per agency and answers each from that agency's documents. On 6 new answerable comparisons, not used to build the fix, correct answers went from 0 to 3, and all 3 unanswerable ones were still refused. In the 50-question benchmark, 5 of 8 comparisons are correct, but those questions were seen while building the fix, so read that as optimistic. The three new failures were a wrong date that passed the safety check, the wrong fact retrieved, and a rounded duration (26 days for 25.5). Results are in `eval/results/comparison_holdout.json`.
- Some answerable questions fall just below the similarity threshold.
- The small model sometimes copies a long paragraph and misses the asked fact, or gives a wrong date.
- One unanswerable question got a reply saying the cost was "not specified" instead of the standard refusal.

Limits of these scores:

- The questions were drafted from the document text. **They have not yet been verified by a person.** Set `verified_by_human` to `true` in the file after checking each one.
- Correctness is an automatic keyword match, so it can miss a wrong sentence that contains the right words, or reject a right answer worded differently.
- Recall counts every listed page, including pages that repeat the same fact, so it reads lower than usefulness.
- 50 questions on 18 documents is a small test.

## Tests

```powershell
python -m pytest tests
```

## Known limits

- Picture pages and scans are not read (no OCR).
- Tables are read as plain text and can lose their layout.
- The safety checks reduce made-up answers but cannot prove an answer is right. Read the cited page.
- Answers take roughly 20 to 40 seconds on a laptop without a graphics card.

## More

- [Interview demo guide](docs/DEMO.md)
- [Publishing, backup and maintenance](docs/DEPLOYMENT.md)

Document content belongs to NASA, ISRO and the respective authors. This project is not affiliated with or endorsed by them.
