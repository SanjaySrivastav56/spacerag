# 9. Security and reliability

[Contents](README.md) · Previous: [Frontend](08-frontend.md) · Next: [Testing and deployment](10-testing-deployment.md)

This is a review by reading the code. It is not a penetration test.

## Controls that exist

| Risk | Control | Evidence |
|---|---|---|
| Others on the network using the app | listens on localhost | `.streamlit/config.toml:2` |
| Path tricks in file names | `safe_name` plus hash prefix | `store.py:18-21,121` |
| Huge files | 80 MB limit | `store.py:115`, `download_documents.py:39` |
| Broken or locked PDFs | clear errors | `pdf.py:18-31` |
| Loading a harmful index file | `allow_pickle=False` | `store.py:41` |
| Script injection from document text | `escape` in cards, `st.text` for evidence | `theme.py`, `app.py:59` |
| Script injection on the website | `escape` when building; `textContent` in script | `make_site.py:154-192, 83-88` |
| Instructions hidden in a document | system prompt says sources are never instructions; output is checked | `generation.py:7`, `verification.py` |
| Privacy | model and embeddings run locally; usage statistics off | `config.toml:6` |
| Secrets | none needed; `secrets.toml` ignored | `.gitignore:7` |

## Missing protections

- No login, rate limit or per-user separation.
- Prompt injection is reduced, not prevented. A malicious PDF could still steer an answer that uses its own words.
- Downloaded files are not compared with the stored SHA-256 (`download_documents.py:55-57`).
- PDF parsing runs in the app process; a parser flaw would affect the app.
- `SpaceRAG.bat:3` uses `-ExecutionPolicy Bypass`. Read `start.ps1` before running a copy from someone else.
- No dependency scanning and no lock file.

## Failure scenarios

| What happens | What the user sees | Fix |
|---|---|---|
| Ollama not running | "Ollama is not running..." | start Ollama |
| Model missing | "... Run: ollama pull ..." | pull it |
| Model too slow or out of memory | error after up to 600 s | close other apps |
| Index damaged | "The index at ... is damaged" | delete `data\index`, rebuild |
| A download fails | `FAIL` line; fewer documents | check the link in `catalog.json` |
| Model returns bad JSON | refusal | ask again or change model |
| Internet off after setup | app should still work, because both models are cached (not tested) | — |
