# Technology and dependency index

[Contents](README.md)

"Declared" is `requirements.txt`. "Installed" was read from the development machine on 2026-12-28.

| Name | Declared | Installed | Used in |
|---|---|---|---|
| Python | 3.13 (`README.md:15`) | 3.13.7 | all code |
| NumPy | 2.2.5 | 2.2.5 | chunking, embeddings, store, retrieval |
| PyMuPDF | 2.3 | 2.3 (engine reports MuPDF 1.28.7) | pdf, make_pdfs, tests |
| sentence-transformers | 4.1.0 | 4.1.0 | embeddings |
| transformers | 4.51.3 | 4.51.3 | used by sentence-transformers |
| torch | >=2.6 | 2.15.0 | model runtime |
| streamlit | 1.45.0 | 1.45.0 | app |
| matplotlib | 3.10.7 | 3.10.7 | benchmark charts |
| requests | 2.32.3 | 2.32.3 | Ollama and downloads |
| pytest | 8.3.5 | 8.3.5 | tests |
| Ollama | not declared | 0.40.26 | model server |
| Git | not declared | 2.56.1 | version control |

| Model | Where set | Size |
|---|---|---|
| `qwen2.5:1.5b` (id `65ec06548149`) | `config.py:14`, `start.ps1:43` | 986 MB |
| `BAAI/bge-small-en-v1.5` | `config.py:12` | not measured |

| Service | Use |
|---|---|
| GitHub and GitHub Pages | code and website |
| NASA NTRS | NASA records and PDFs |
| isro.gov.in | ISRO PDFs |
| Hugging Face Hub | first download of the embedding model |

Pillow was used once to draw the icon file; no project code imports it.
