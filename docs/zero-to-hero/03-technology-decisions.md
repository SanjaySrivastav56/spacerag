# 3. Technology decisions

[Contents](README.md) · Previous: [Architecture](02-architecture.md) · Next: [Code deep dive](04-code-deep-dive.md)

**How to read this chapter.** "Documented" means the repository states the reason. **Likely reason** means it is my inference. No alternative below was "rejected" unless a file says so.

## 3.1 Retrieval pipeline and framework

| Area | What this project uses | Why it fits | Alternatives | Why they were not selected | Trade-offs |
|---|---|---|---|---|---|
| Pipeline | Hand-written modules | Documented: shows how extraction, chunking, retrieval and citation checking work (`docs/DEMO.md:16`) | LangChain, LlamaIndex | Documented: not used (`README.md:7`) | You maintain more code; fewer ready connectors |

Switch when you need many data sources, agents or tool calling.

## 3.2 PDF reading

| Area | What this project uses | Why it fits | Alternatives | Why they were not selected | Trade-offs |
|---|---|---|---|---|---|
| PDF text | PyMuPDF (`spacerag/pdf.py`) | **Likely reason:** page-by-page text, page rendering for the evidence view, fast | pypdf, pdfplumber | Not documented. pdfplumber is stronger for tables | Table layout is lost |
| Scans | Not implemented | Text PDFs are enough today | Tesseract OCR | Not implemented | Picture pages are unreadable |

Check the PyMuPDF licence before commercial use (it is offered under AGPL or a paid licence: https://pymupdf.readthedocs.io/en/latest/about.html).

## 3.3 Embedding model

| Area | What this project uses | Why it fits | Alternatives | Why they were not selected | Trade-offs |
|---|---|---|---|---|---|
| Embeddings | `BAAI/bge-small-en-v1.5` (`spacerag/config.py:12`) | **Likely reason:** small, runs on CPU | `all-MiniLM-L6-v2`, `bge-base-en-v1.5` | Not documented | Bigger models may retrieve better but are slower |
| Hosting | Local | Documented: no paid API (`README.md:7`) | Hosted embedding APIs | Documented: paid APIs avoided | First run downloads the model |

Model card: https://huggingface.co/BAAI/bge-small-en-v1.5

## 3.4 Vector storage and search

| Area | What this project uses | Why it fits | Alternatives | Why they were not selected | Trade-offs |
|---|---|---|---|---|---|
| Search | NumPy, every chunk compared | Documented: about 1,300 passages compare in milliseconds (`docs/DEMO.md:18`) | FAISS, Chroma, Qdrant | Documented: not needed at this size | Cost grows with every chunk; no filtering engine |
| Storage | One compressed `.npz` file | **Likely reason:** simple, no server | SQLite, a vector database | Not documented | Whole file is rewritten on each change |
| Keyword search | Not implemented | — | BM25 hybrid | Not implemented; listed as an improvement (`docs/DEMO.md:22`) | Exact names and numbers can be missed |

Switch when the corpus reaches hundreds of thousands of chunks, or several users write at once.

## 3.5 Language model and runtime

| Area | What this project uses | Why it fits | Alternatives | Why they were not selected | Trade-offs |
|---|---|---|---|---|---|
| Model | `qwen2.5:1.5b` | Documented: small enough for an 8 GB laptop (`README.md:43`) | `qwen2.5:3b` or larger, Llama, Phi | Larger models need more memory | Weaker reasoning, occasional wrong facts |
| Runtime | Ollama over local HTTP | **Likely reason:** simple install and JSON-schema output | llama.cpp directly, Hugging Face Transformers | Not documented | A second program must be running |
| Paid model APIs | Not used | Documented (`README.md:7`) | Claude, GPT and others | Cost and data leaving the laptop | Lower quality than large hosted models |

Ollama API: https://github.com/ollama/ollama/blob/main/docs/api.md

## 3.6 User interface and hosting

| Area | What this project uses | Why it fits | Alternatives | Why they were not selected | Trade-offs |
|---|---|---|---|---|---|
| App UI | Streamlit | **Likely reason:** UI in pure Python | Gradio; FastAPI with React | Not documented | Limited layout control; page reruns on each action |
| Website | Static HTML from a Python script | Documented: GitHub Pages serves `docs` (`docs/DEPLOYMENT.md:3`) | React, a static site generator | **Likely reason:** no build tools needed | HTML, CSS and JS live inside Python strings |
| Live demo | Configured, **not deployed** (`docs/DEPLOYMENT.md:3`) | — | Streamlit Community Cloud | Not yet tested | Visitors cannot use the model |

## 3.7 Charts, tests, automation

| Area | What this project uses | Why it fits | Alternatives | Why they were not selected | Trade-offs |
|---|---|---|---|---|---|
| Charts | Matplotlib saves PNGs | **Likely reason:** shown in both README and app | Plotly, Streamlit charts | Not documented | Static images |
| Tests | pytest with fake embedder and model | **Likely reason:** fast, no downloads | unittest | Not documented | Real model quality is tested only by the benchmark |
| CI/CD | Not implemented | — | GitHub Actions | Not implemented | Tests run only when someone runs them |

## 3.8 What you do not need

| Item | Verdict |
|---|---|
| Kubernetes, microservices, message queue | Unnecessary for a one-user local app |
| User accounts | Unnecessary while the app listens on `localhost` only |
| Fine-tuning | Unnecessary; the facts come from retrieval |
| Reranker, hybrid search, OCR, CI | Valuable future additions |
