# 4. Code deep dive

[Contents](README.md) · Previous: [Technology decisions](03-technology-decisions.md) · Next: [End-to-end execution](05-end-to-end.md)

Order: settings, indexing, searching, answering, scripts, launcher. The UI is in [chapter 8](08-frontend.md).

## 4.1 `spacerag/config.py` — one place for settings

```python
ROOT = Path(__file__).resolve().parents[1]
NOT_FOUND = "Information not found in the uploaded documents."
```

`config.py:5-6`. `ROOT` is the repository folder. `NOT_FOUND` is the single refusal sentence.

`Settings` (`config.py:9-36`) is a dataclass:

| Field | Default | Line | Effect if you change it |
|---|---|---|---|
| `data_dir` | `data/` or `SPACERAG_DATA` | 11 | Moves corpus, index and uploads |
| `embedding_model` | bge-small | 12 | You must rebuild the index |
| `query_prefix` | instruction sentence | 13 | Changes query vectors and scores |
| `llm_model` | `qwen2.5:1.5b` or `SPACERAG_MODEL` | 14 | Different answers |
| `ollama_url` | `http://127.0.0.1:11434` | 15 | Points to another Ollama |
| `chunk_words`, `min_chunk_words`, `overlap_words` | 180, 60, 40 | 16-18 | Rebuild the index |
| `top_k` | 5 | 19 | Passages given to the model |
| `min_similarity` | 0.71 | 20 | Higher refuses more |
| `min_support` | 0.6 | 21 | Higher rejects more answers |
| `context_tokens`, `answer_tokens` | 4096, 300 | 22-23 | Model memory and answer length |
| `max_upload_bytes` | 80 MB | 24 | Upload limit |

`index_dir`, `corpus_dir` and `upload_dir` (lines 26-36) are computed from `data_dir`.

`spacerag/__init__.py:1` only sets `__version__ = "1.0.0"`.

## 4.2 `spacerag/pdf.py` — opening PDFs safely

- Line 5 silences MuPDF's own error printing.
- `PdfError` (8-9) is the one error type the UI catches for bad files.
- `open_pdf` (18-31) rejects: empty data, no `%PDF` in the first 1,024 bytes, a damaged file, a password, zero pages.
- `extract_pages` (34-44) returns `Page(number, text)` with numbers starting at 1. The `finally` closes the document. Lines 42-43 reject a PDF with no text at all (a scan).
- `render_page` (47-52) turns one page into a PNG for "Show the original page".

**Remove lines 42-43** and a scanned PDF would fail later with a less helpful "too little readable text" message.

## 4.3 `spacerag/preprocess.py` — cleaning

- `REPLACEMENTS` (4-13) fixes ligatures (`ﬁ` → `fi`), soft hyphens and odd spaces.
- `_signature` (17-18) replaces digits with `#`, so "Page 3" and "Page 4" look the same.
- `repeated_edges` (21-28) finds headers and footers: lines in the first or last 3 lines that appear on more than half the pages. It does nothing under 4 pages.
- `clean_page` (31-44) applies replacements, removes control characters, drops repeated edges, joins hyphenated words (line 42), removes dot leaders (43) and collapses spaces.

Example, proven by `tests/test_spacerag.py:167-168`:

```text
"space-\ncraft in the ﬁrst orbit"  ->  "spacecraft in the first orbit"
```

## 4.4 `spacerag/chunking.py` — splitting text

- `SENTENCE_END` (5) splits after `.`, `!`, `?` when a capital, digit or bracket follows.
- `split_sentences` (8-14) also cuts any very long sentence into pieces.
- `_boundaries` (17-23) embeds each sentence and compares neighbours. The least similar quarter (25th percentile) are marked as **topic changes**.
- `chunk_text` (26-51):

```python
too_big = size + len(sentence.split()) > max_words
topic_change = index in breaks and size >= min_words
if current and fresh and (too_big or topic_change):
```

`chunking.py:34-36`. A chunk closes when it would be too long, or when the topic changes and it is already at least 60 words. Lines 38-44 carry up to 40 words of the last sentences into the next chunk (**overlap**), so a fact on a boundary is not lost. Lines 45-46 trim the overlap if it would not fit.

Chunks never cross pages, because `store.py:66-74` chunks page by page. That keeps every citation to one page.

## 4.5 `spacerag/embeddings.py`

`Embedder` loads the model only when first needed (`embeddings.py:10-19`). It tries the local cache first (line 16), then downloads. `documents` (21-23) returns normalised 32-bit vectors in batches of 16. `query` (25-26) adds the query prefix.

## 4.6 `spacerag/store.py` — the library

- `safe_name` (18-21) strips folders and unsafe characters from an uploaded file name.
- `Library.__init__` (25-31) loads the index.
- `load` (37-48) reads `index.npz` with `allow_pickle=False` and checks that chunks and vectors have the same length.
- `save` (50-55) writes a temporary file, then `os.replace` swaps it in. A crash leaves the old index intact.
- `_build` (63-79): extract → clean → chunk → keep pieces of at least 8 words → embed `"title. text"` (line 77) → count unreadable pages.
- `_append` (81-84) and `_drop_chunks` (86-89) keep `chunks` and `vectors` in the same order. **This order is the core rule of the file.**
- `add` (91-112): document id is the first 16 characters of the SHA-256 of the file (line 94), so the same file cannot be added twice.
- `add_upload` (114-127): size check, duplicate check, write to `uploads/`, index; on any error delete the file (125-127).
- `remove` (129-134) deletes the file only if it was uploaded.
- `reindex` (136-143) rebuilds one document.

## 4.7 `spacerag/retrieval.py`

- `is_agency_comparison` (8-9): true when both words `NASA` and `ISRO` appear.
- `cosine` (12-14): dot product divided by lengths, safe for zero vectors.
- `_hits` (17-31): adds title, agency, file name and score to each chunk.
- `retrieve` (34-49): sorts all scores. With `agency` it searches one agency only (39-41). For a comparison without a split it takes 3 per agency (44-49).
- `has_evidence` (52-56): at least one hit reaches the threshold; for comparisons, both agencies need one.

## 4.8 `spacerag/generation.py`

- `SYSTEM` (5-12) tells the model to use only the sources and treat them as reference text.
- `SCHEMA` (13-21) forces `{found, answer, sources}`.
- `SPLIT_SYSTEM` and `SPLIT_SCHEMA` (24-40) turn one comparison into two questions, with three examples.
- `build_prompt` (47-49) numbers each passage.
- `Ollama.models` / `check` (56-67) give clear messages for "not running" and "not installed".
- `_generate` (76-100): `temperature 0` and `seed 7` for repeatable output, `timeout=600`. Bad JSON returns the safe fallback (97-100).

## 4.9 `spacerag/verification.py`

`verify` (23-43) is a chain of gates:

1. Line 24 removes markers like `[1]` from the text.
2. Lines 25-26: model said not found → refuse.
3. Lines 27-29: keep only source numbers that exist → none means refuse.
4. Lines 30-36: every number in the answer must be in the cited text or the question. If it is in another retrieved passage, that passage is **added** to the citations; if nowhere, refuse.
5. Lines 37-40: at least 60% of the answer's content words must be in the cited text.
6. Lines 41-42: a comparison must cite both agencies.

`content_words` (13-15) keeps the first 6 letters of each word, so "landing" and "landed" match. `valid_split` (46-55) rejects a split that names the other agency, invents words (less than 70% from the question) or adds numbers.

## 4.10 `spacerag/pipeline.py` — the conductor

- `__init__` (10-14) accepts a fake embedder and model. Tests use this.
- `ask` (19-27): empty question → refuse; comparison → split, and use it only if valid; otherwise one search.
- `_compare` (29-40): answers NASA and ISRO separately. If either fails, the whole answer is refused with the reason.
- `_answer` (42-56): threshold → model → verify → one citation per (document, page).

## 4.11 `spacerag/evaluation.py`

`normalise`/`is_correct` (12-19) do keyword matching: every group needs one option. `retrieval_scores` (26-34) gives precision, recall and reciprocal rank. `score` (37-60) builds one result row. `summarise` (68-84) computes the metrics. `calibrate` (94-108) tries thresholds 0.45 to 0.80 and picks the best balance. `run` (111-138) produces the report.

## 4.12 `spacerag/theme.py`

Colours per agency (line 3), one CSS block (5-55, with the orbit animation at 28-38), and functions that return HTML: `hero` (58), `badge` (68), `answer_card` (73), `refusal_card` (77), `source_card` (84), `trail` (94). They call `escape` on document text.

## 4.13 Scripts

**`download_documents.py`**: `ntrs_entry` (17-30) asks the NASA NTRS API for the PDF link and metadata. `download` (33-43) limits size to 80 MB and checks the `%PDF` start. `main` (46-70) reads `catalog.json`, skips files already present (55-57), and writes `sources.json` (69).

**`build_index.py`**: `build` (12-33) adds each manifest document, then the guide PDF. Errors are printed and the loop continues (24-25).

**`run_benchmark.py`**: removes non-NASA/ISRO documents **in memory only** (46-49), so the project guide cannot affect scores. `--calibrate` (50-52) tunes on the development questions. Otherwise it writes `latest.json` and two charts.

**`make_pdfs.py`**: `GUIDE` text (10-37), `write_pdf` (40-53), then the guide PDF and the question sheet PDF.

**`make_site.py`**: see [chapter 8](08-frontend.md).

## 4.14 Launcher

`SpaceRAG.bat:3` runs `start.ps1`. The script creates a Desktop shortcut (18-25), finds and starts Ollama (27-41), pulls the model if missing (42-48), creates the virtual environment in `%USERPROFILE%\.venvs\spacerag` (49-55), builds the index if missing (56-63), reuses a running app (64-67) and starts Streamlit on port 8501 (68-70). Errors show a message and wait (72-77).

`conftest.py:4` puts the repository on the import path for tests. `assets/spacerag.ico` is the shortcut icon (`start.ps1:23`).
