# 11. Limitations and improvements

[Contents](README.md) · Previous: [Testing](10-testing-deployment.md) · Next: [Exercises](12-exercises.md)

Exact bugs are listed in the [bug appendix](appendix-bugs.md).

## Weaknesses

- Small model: misses facts, sometimes gives a wrong date.
- Checks look at words and numbers, not meaning.
- Comparisons only work when both "NASA" and "ISRO" are written.
- No OCR, weak table reading.
- Website answers are a fixed copy.
- Benchmark not yet checked by a person.
- Technical debt: website HTML, CSS and JS inside Python strings; hand-typed counts; no lock file.

## Improvements by impact and effort

| Priority | Improvement | Impact | Effort |
|---|---|---|---|
| 1 | Check the 50 questions by hand | high (trust) | low |
| 2 | Compute website counts from data | low | low |
| 3 | Add CI that runs tests | medium | low |
| 4 | Pin all dependencies with a lock file | medium | low |
| 5 | Add a lock around library changes | medium | low |
| 6 | Hybrid BM25 + embedding search | high | medium |
| 7 | Rerank the top 20 passages | high | medium |
| 8 | Stronger check that the number belongs to the asked fact | high | high |
| 9 | OCR and table extraction | medium | medium |
| 10 | Larger model on better hardware | high | medium (cost) |
| 11 | Deploy and test the hosted demo | medium | medium |
| 12 | Login and per-user libraries | needed only if public | high |
