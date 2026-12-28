# 1. Project overview

[Contents](README.md) · Next: [Architecture](02-architecture.md)

## The problem

A language model can state wrong facts with confidence. A person reading a space mission report needs to know **where** an answer came from.

SpaceRAG answers questions from NASA and ISRO PDF documents. Each answer names the document and PDF page. When the evidence is weak it replies with one fixed sentence (`spacerag/config.py:6`):

> Information not found in the uploaded documents.

## Who it is for

- Students and researchers who read mission reports.
- An interviewer who wants to see a retrieval pipeline built without a framework.

These are **likely** target users. The repository does not define them formally.

## Features that are implemented

| Feature | Where |
|---|---|
| Read PDFs and keep page numbers | `spacerag/pdf.py:34-44` |
| Clean and split text into overlapping chunks | `spacerag/preprocess.py:47-49`, `spacerag/chunking.py:26-51` |
| Search by meaning (embeddings and cosine similarity) | `spacerag/retrieval.py:34-49` |
| Write answers with a local model | `spacerag/generation.py:76-100` |
| Check citations, numbers and words | `spacerag/verification.py:23-43` |
| NASA against ISRO comparisons | `spacerag/pipeline.py:29-40` |
| Upload, list, remove, re-index PDFs | `spacerag/store.py:91-143`, `app.py:153-199` |
| Scorecard of benchmark results | `app.py:202-234` |
| Static website with saved answers | `scripts/make_site.py` |
| One-click start on Windows | `SpaceRAG.bat`, `start.ps1` |

## Limits in one view

- No OCR, so scanned pages and text inside pictures are not read.
- Tables are read as plain text.
- The model is small (`qwen2.5:1.5b`), so it can miss or misread facts.
- The public website does not run the model. It shows saved answers.
- The 50 benchmark questions are not yet checked by a person (`verified_by_human` is `false`).

## Measured quality

From `eval/results/latest.json` (18 documents, 1,341 chunks, run 2026-12-28):

| Metric | Value |
|---|---|
| Recall@5 | 83% |
| MRR | 0.85 |
| Answer correctness | 68% |
| Citation accuracy | 65% |
| Correct refusals | 90% |
| Wrong refusals | 18% |

Some comparison questions in this set were seen while the comparison feature was improved, so read the correctness figure as optimistic (`README.md:82`).

## What makes it worth showing

1. Every stage is written by hand, so you can explain each line.
2. The app prefers to refuse instead of guessing.
3. Quality is measured, and failures are written down.
4. It runs on a laptop without a graphics card and uses no paid API.
