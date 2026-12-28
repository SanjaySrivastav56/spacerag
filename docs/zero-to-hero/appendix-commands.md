# Commands and environment variables

[Contents](README.md)

## Commands (run from the repository folder)

| Task | Command | Run on 2026-12-28? |
|---|---|---|
| Start | `.\start.ps1` | yes |
| Start without shortcut or browser | `.\start.ps1 -NoShortcut -NoBrowser` | partly (`-NoBrowser`) |
| Download documents | `python scripts\download_documents.py` | yes |
| Build index | `python scripts\build_index.py` | yes |
| Tests | `python -m pytest tests` | yes, 24 passed |
| Benchmark | `python scripts\run_benchmark.py` | yes |
| Tune threshold | `python scripts\run_benchmark.py --calibrate` | earlier in development |
| Guide and question PDFs | `python scripts\make_pdfs.py` | earlier in development |
| Website | `python scripts\make_site.py` | yes |

## Environment variables

| Name | Default | Effect | Code |
|---|---|---|---|
| `SPACERAG_DATA` | `data` | data folder | `config.py:11` |
| `SPACERAG_MODEL` | `qwen2.5:1.5b` | answer model | `config.py:14` |
| `SPACERAG_OLLAMA_URL` | `http://127.0.0.1:11434` | Ollama address | `config.py:15` |
| `SPACERAG_DEMO` | unset | `1` turns on demo mode | `app.py:16` |
| `USERPROFILE`, `LOCALAPPDATA` | set by Windows | venv and Ollama paths | `start.ps1:5,27` |
