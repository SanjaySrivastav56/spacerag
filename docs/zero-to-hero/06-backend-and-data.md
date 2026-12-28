# 6. Backend and data

[Contents](README.md) · Previous: [End-to-end](05-end-to-end.md) · Next: [AI/ML](07-ai-ml.md)

## Endpoints

SpaceRAG defines **no API of its own**. Streamlit serves the UI. The project *calls* these:

| Method and address | Purpose | Code |
|---|---|---|
| `GET {ollama}/api/tags` | list installed models | `generation.py:58`, `start.ps1:33,42` |
| `POST {ollama}/api/generate` | split and answer | `generation.py:92` |
| `GET https://ntrs.nasa.gov/api/citations/{id}` | NASA record | `download_documents.py:18` |
| `GET <pdf url>` | download a document | `download_documents.py:34` |
| `GET http://localhost:8501/_stcore/health` | is the app running? | `start.ps1:64` |

## Validation

| Input | Check | Code |
|---|---|---|
| Question | trimmed, not empty; UI limit 500 characters | `pipeline.py:20-22`, `app.py:140` |
| Upload | type `.pdf`, size ≤ 80 MB, `%PDF` header, not encrypted, has text | `app.py:157`, `store.py:115`, `pdf.py:18-44` |
| File name | reduced to safe characters | `store.py:18-21` |
| Download | ≤ 80 MB and starts with `%PDF` | `download_documents.py:39-42` |
| Model output | JSON, then the six gates | `generation.py:97-100`, `verification.py:23-43` |

## Authentication and authorization

Not implemented. The app listens on `localhost` (`.streamlit/config.toml:2`), so only your computer can reach it. Add login before exposing it.

## Data model

There is no database. There is one file, `data/index/index.npz`, holding:

```text
meta    : JSON string {"documents": {...}, "chunks": [...]}
vectors : float32 array, one row per chunk, same order as chunks
```

```mermaid
erDiagram
    DOCUMENT ||--o{ CHUNK : has
    CHUNK ||--|| VECTOR : "same position"
```

**Document** (key = 16-character hash) (`store.py:101-109`): `title`, `agency`, `path`, `pages`, `unreadable_pages`, `chunks`, and optionally `mission`, `url`, `page`, `published`, `uploaded`.

**Chunk** (`store.py:83`): `id` (`<doc>-<position>`), `doc`, `page`, `text`.

**Queries** are Python list operations: rank by score (`retrieval.py:37-38`), filter by agency (40), drop one document (`store.py:87`).

## Data files

| File | Made by | Meaning |
|---|---|---|
| `data/catalog.json` | hand | 18 documents to fetch: 7 ISRO with direct links, 11 NASA with NTRS ids |
| `data/sources.json` | download script | adds link, date, rights, SHA-256, size |
| `data/corpus/*.pdf` | download script | not in Git |
| `data/uploads/` | app | not in Git |
| `data/guide/About_SpaceRAG.pdf` | `make_pdfs.py` | project guide, agency "Other" |

## Caching

| What | How | Code |
|---|---|---|
| The whole `SpaceRag` object | `st.cache_resource` | `app.py:39-48` |
| Embedding model | loaded once | `embeddings.py:10-19` |
| Embedding download | local cache first | `embeddings.py:15-18` |
| Downloaded PDFs | skipped if present | `download_documents.py:55-57` |

There is no answer cache. There are no background jobs.

## Concurrency

All browser sessions share one cached `Library` and there is **no lock**. Two uploads or removals at the same time could corrupt the in-memory order. This is fine for one user. See [bugs](appendix-bugs.md).
