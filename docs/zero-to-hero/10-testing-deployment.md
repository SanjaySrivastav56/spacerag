# 10. Testing, debugging and deployment

[Contents](README.md) · Previous: [Security](09-security-reliability.md) · Next: [Limitations](11-limitations-improvements.md)

## Tests

```powershell
python -m pytest -v tests
```

Result on 2026-12-28: **24 passed**. A fake embedder (`tests/test_spacerag.py:19-29`) and a scripted model (32-39) replace the real models.

| Area | Lines |
|---|---|
| Correct page citation | 64-68 |
| Five kinds of weak answer refused | 71-84 |
| Model not called for unrelated questions | 87-91 |
| Empty library and question | 94-97 |
| Comparison needs both agencies | 100-103, 201-210 |
| Bad PDFs, password PDF | 106-118 |
| Duplicate, reload, re-index, remove | 121-134 |
| Damaged index | 137-141 |
| Unsafe names | 144-146 |
| Missing model, stopped server | 149-156 |
| Chunk size and overlap, cleaning, metrics | 159-175 |
| Invented split rejected | 213-217 |

**Not tested:** `app.py`, the website script, the download/build/benchmark scripts, header removal, `calibrate`, real model quality (the benchmark covers that).

## Debugging

| Symptom | Where to look |
|---|---|
| Unexpected refusal | the "Why:" line; then "See every passage" and the scores |
| Score just under 0.71 | threshold (`config.py:20`) |
| Right passage, wrong answer | model output vs `verify` |
| Fact missing from all hits | PDF extraction; page may be a picture |
| App will not start | the black window from `start.ps1` |

There is no log file. Streamlit prints errors to the terminal. To see one result in detail, run from the repository folder:

```powershell
python -c "from spacerag.pipeline import SpaceRag; r=SpaceRag().ask('What is SpaceRAG?'); print(r['answer'], r['reason'], [(h['file'],h['page'],round(h['score'],3)) for h in r['hits']])"
```

## Environments and build

One environment: your computer. There is no build step for Python. The website "build" is `python scripts\make_site.py`.

## Deployment

```mermaid
flowchart LR
    Dev[Your laptop] -->|git push main| GH[GitHub repository] --> Pages[GitHub Pages: /docs] --> V[Visitors over HTTPS]
    Dev --> App[App on localhost:8501]
```

| Item | Status |
|---|---|
| Website | GitHub Pages from `main`, folder `/docs`: https://sanjaysrivastav56.github.io/spacerag/ |
| HTTPS and domain | provided by GitHub; no custom domain |
| App hosting | not deployed; demo mode exists (`SPACERAG_DEMO=1`) |
| CI/CD | none |
| Monitoring | none |

`docs/.nojekyll` tells Pages to serve files as they are. **Everything inside `docs/` is served publicly after a push, including this book.**

### Publish a website change

```powershell
python scripts\make_site.py
git add scripts/make_site.py docs/index.html
git commit -m "Update website"
git push
```

Browsers may keep the old page for about 10 minutes; press Ctrl+F5.

### Rollback

```powershell
git revert HEAD
git push
```

This adds a new commit that undoes the last one.

## Backup

The repository holds code and website. Copy `data\uploads` and `data\index` yourself; Git ignores them (`.gitignore:4-6`). More in `docs/DEPLOYMENT.md:43-59`.

## Performance and scaling

Most of the time is model generation. A comparison makes three model calls. Search compares every chunk, which is fast at this size. To scale: move vectors to an index library, run the model on a GPU server, add a queue and a lock, and add login.
