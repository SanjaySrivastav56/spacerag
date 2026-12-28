# 12. Hands-on modifications

[Contents](README.md) · Previous: [Limitations](11-limitations-improvements.md) · Next: [Interview](13-interview.md)

These are for you to try. None has been applied. Before starting:

```powershell
git switch -c practice
```

**Undo any exercise** with `git restore <file>` (before committing). Run tests with `python -m pytest tests`. These exercises have not been run, so treat "impact" as expected.

## Easy

| # | File and line | Change | Expected impact | Test | Undo |
|---|---|---|---|---|---|
| 1 | `spacerag/config.py:6` | New refusal wording | New sentence everywhere in the app | ask about Apollo 11; tests still pass | `git restore spacerag/config.py` |
| 2 | `spacerag/config.py:19` | `top_k` 5 → 8 | more context, slower | run benchmark | same file |
| 3 | `spacerag/theme.py:3` | New NASA colour | badge and meter colour | reload the app | `git restore spacerag/theme.py` |
| 4 | `data/examples.json` | Add one Mars question | new button in the app | click it | `git restore data/examples.json` |
| 5 | `spacerag/config.py:20` | 0.71 → 0.80 | many more refusals | Scorecard after benchmark | `git restore spacerag/config.py eval/results` |
| 6 | `scripts/make_site.py:8-18` | Remove one featured file name | shorter document list | `python scripts\make_site.py`, open `docs\index.html` | `git restore scripts/make_site.py docs/index.html` |

## Medium

| # | File and line | Change | Expected impact | Test | Undo |
|---|---|---|---|---|---|
| 7 | `scripts/make_site.py:173-206` | Count documents and passages from data instead of typing them | no stale counts | build the site and compare with the app header | restore both site files |
| 8 | `spacerag/preprocess.py:4-13` | Add `"\u2019": "'"` | plain apostrophes | add a test beside line 167 | `git restore` both files |
| 9 | `app.py:141` | Also show the answer time | timing caption | ask a question | `git restore app.py` |
| 10 | `spacerag/retrieval.py:8-9` | Treat "Chandrayaan" as ISRO and "Artemis" as NASA for comparison detection | more comparisons detected | add a test; check single-agency questions are unaffected | `git restore spacerag/retrieval.py` |
| 11 | `tests/test_spacerag.py` (end) | Test `repeated_edges` removes a footer on 4 pages | better coverage | pytest | `git restore tests` |
| 12 | `scripts/download_documents.py:55` | Verify SHA-256 of existing files | detects damaged files | change a byte in a copy of the data folder | restore the script |

## Advanced

| # | File and line | Change | Expected impact | Test | Undo |
|---|---|---|---|---|---|
| 13 | `spacerag/retrieval.py:37-38` | Add a keyword score to the cosine score | better name and number matching | benchmark; then recalibrate the threshold | restore retrieval and results |
| 14 | `spacerag/pipeline.py:42-45` | Retrieve 20, rerank with a cross-encoder, keep 5 | better precision, slower | benchmark | `git restore spacerag/pipeline.py eval/results` |
| 15 | `spacerag/store.py:25-31, 91-143` | Add a `threading.RLock` around changes | safe concurrent edits | two threads adding PDFs | `git restore spacerag/store.py` |
| 16 | new `.github/workflows/test.yml` | Run pytest on each push | automatic checks | open the Actions tab after pushing | delete the file |
| 17 | `spacerag/verification.py:30-36` | Require the number to be near a question word | fewer "right number, wrong fact" | add tests; benchmark | `git restore spacerag/verification.py` |

Set up exercise experiments that touch data with a copy:

```powershell
$env:SPACERAG_DATA = "$env:TEMP\spacerag-practice"
```

Copy `data\sources.json`, `data\corpus` and `data\guide` there first. Clear it with `Remove-Item Env:SPACERAG_DATA`.
