# 2. Architecture

[Contents](README.md) · Previous: [Overview](01-overview.md) · Next: [Technology decisions](03-technology-decisions.md)

## The big picture

```mermaid
flowchart TB
    U[User in a browser] --> A[app.py - Streamlit]
    A --> P[SpaceRag - pipeline.py]
    P --> L[Library - store.py]
    L --> I[(data/index/index.npz)]
    P --> R[retrieval.py]
    R --> E[embeddings.py - bge-small]
    P --> G[generation.py]
    G -->|HTTP 127.0.0.1:11434| O[Ollama - qwen2.5:1.5b]
    P --> V[verification.py]
```

There is **one Python process** for the app and **one Ollama process** for the model. There is no web API of your own and no database server.

## Two separate flows

**Indexing** (done once, or when you add a PDF):

```mermaid
flowchart LR
    PDF --> X[extract_pages] --> C[clean_pages] --> K[chunk_text] --> M[embed] --> S[save index.npz]
```

**Asking** (every question):

```mermaid
flowchart LR
    Q[Question] --> CMP{Mentions NASA and ISRO?}
    CMP -- yes --> SP[model splits it in two] --> EACH[answer each agency]
    CMP -- no --> ONE[search top 5]
    ONE --> T{score >= 0.71?}
    EACH --> T
    T -- no --> NF[Not found]
    T -- yes --> GEN[model writes JSON] --> VER{checks pass?}
    VER -- no --> NF
    VER -- yes --> ANS[Answer and citations]
```

## The website is a second, separate product

```mermaid
flowchart LR
    QS[data/question_sheet.json] --> MS[scripts/make_site.py] --> H[docs/index.html] --> GP[GitHub Pages] --> B[Visitor browser]
    SJ[data/sources.json] --> MS
```

The website never talks to Python or Ollama.

## Folder structure

```text
app.py                 user interface
spacerag/              the RAG logic (11 modules)
scripts/               download, index, benchmark, PDF and website builders
tests/                 24 tests
data/                  catalog, manifest, examples, guide PDF
  corpus/  index/      created at run time, not in Git
eval/                  questions and measured results
docs/                  website (served by GitHub Pages) and documents
start.ps1, SpaceRAG.bat  one-click start
.streamlit/config.toml   server and theme settings
```

## Module dependencies

| Module | Imports from the project | Used by |
|---|---|---|
| `config` | none | app, pipeline, verification, scripts |
| `pdf` | none | app, store |
| `preprocess`, `chunking` | none | store |
| `embeddings` | none | pipeline, build_index |
| `store` | chunking, pdf, preprocess | app, pipeline, build_index |
| `retrieval` | none | pipeline, verification, evaluation |
| `generation` | none | app, pipeline |
| `verification` | config, retrieval | pipeline |
| `pipeline` | config, embeddings, generation, retrieval, store, verification | app, run_benchmark |
| `evaluation` | retrieval | run_benchmark |
| `theme` | none | app |

## Technology stack

| Layer | Technology |
|---|---|
| Interface | Streamlit 1.45.0; plain HTML, CSS, JavaScript for the website |
| PDF | PyMuPDF |
| Embeddings | Sentence Transformers 4.1.0 with `BAAI/bge-small-en-v1.5` on PyTorch (CPU) |
| Vector search | NumPy 2.2.5 |
| Language model | Ollama 0.40.26 with `qwen2.5:1.5b` |
| Charts | Matplotlib 3.10.7 |
| HTTP | Requests 2.32.3 |
| Tests | pytest 8.3.5 |
| Hosting | GitHub Pages (website only) |

Full versions: [technology index](appendix-technology-index.md).
