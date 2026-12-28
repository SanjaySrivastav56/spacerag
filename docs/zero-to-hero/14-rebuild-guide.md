# 14. Rebuild guide

[Contents](README.md) · Previous: [Interview](13-interview.md)

**Verification status.** Download, index and tests were run from a fresh clone on Windows on 2026-12-28, using an already prepared Python environment and an already installed Ollama model. Package installation on an empty machine, and all macOS and Linux steps, were **not** verified.

## Prerequisites

Git, Python 3.13, Ollama (https://ollama.com/download), internet for the first run, about 8 GB RAM and a few GB of free disk (estimate).

## Windows

```powershell
git clone https://github.com/SanjaySrivastav56/spacerag
```

```powershell
cd spacerag
```

Double-click `SpaceRAG.bat`, or run:

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

Manual way:

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
pip install -r requirements.txt
```

```powershell
ollama pull qwen2.5:1.5b
```

```powershell
python scripts\download_documents.py
```

```powershell
python scripts\build_index.py
```

```powershell
streamlit run app.py
```

## macOS and Linux (not verified)

`start.ps1` is for Windows only. Use:

```bash
git clone https://github.com/SanjaySrivastav56/spacerag
cd spacerag
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5:1.5b
python scripts/download_documents.py
python scripts/build_index.py
streamlit run app.py
```

On Linux, `pip` may download a large GPU build of PyTorch; see https://pytorch.org/get-started/locally/ for the CPU build.

## Expected results

| Step | Expect |
|---|---|
| Download | `18 documents available, 0 failed` |
| Index | `19 documents, 1345 chunks` |
| Tests | `24 passed` |
| App | http://localhost:8501 with 19 documents |
| Question "What is the mass of the Ingenuity Mars helicopter?" | 1.8 kg, page 2 |

Counts can change if publishers change their files.

**Note:** downloading into a fresh clone rewrites `data/sources.json` (new date). `git restore data/sources.json` undoes that.

Environment variables: see [the reference](appendix-commands.md).
