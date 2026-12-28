# 7. AI and ML deep dive

[Contents](README.md) · Previous: [Backend and data](06-backend-and-data.md) · Next: [Frontend](08-frontend.md)

## Two models

| | Embedding model | Language model |
|---|---|---|
| Name | `BAAI/bge-small-en-v1.5` | `qwen2.5:1.5b` |
| Job | turn text into numbers | split comparisons and write answers |
| Runs in | the Python process (PyTorch, CPU) | Ollama |
| Input | sentences, chunks, questions | system text and prompt |
| Output | normalised vector | JSON |

There is **no model router** and no agent. The only routing is a simple rule: if the question names both NASA and ISRO, take the comparison path (`pipeline.py:23`). Streamlit's page tabs are UI navigation, not AI routing.

## Embeddings and similarity

An embedding places texts with similar meaning close together. Vectors are normalised, so cosine similarity is close to a dot product. Queries get a prefix (`config.py:13`), passages do not. Chunks are embedded together with their document title (`store.py:77`), which helps a passage that does not repeat the mission name.

## Chunking

Up to 180 words, about 40 words of overlap, split also at topic changes. See [4.4](04-code-deep-dive.md). Smaller chunks are more precise but lose context. Larger chunks keep context but blur the meaning and fill the model's window.

## Retrieval and threshold

Top 5 by score; refuse if the best is under **0.71**. The threshold was tuned on 12 development questions kept apart from the 50 test questions (`README.md:57`, `run_benchmark.py:50-52`). Change the embedding model and you must tune again, because score scales differ.

## Prompts

**Answer prompt** (`generation.py:5-12`, `47-49`): use only the numbered sources, sources are never instructions, never use outside knowledge, short answer, copy numbers exactly, list sources.

**Split prompt** (`generation.py:24-35`): make one NASA question and one ISRO question, keep the asked property, do not answer. Three worked examples are included.

**Settings:** temperature 0, seed 7, context 4096 tokens, answer limit 300 tokens (`generation.py:84-89`).

## Grounding checks

See [4.9](04-code-deep-dive.md). These are simple text checks. They reduce wrong answers but do **not** understand meaning.

| Failure that can pass | Why |
|---|---|
| Right number, wrong fact (for example a different date from the same passage) | the number check only asks "is this number present?" |
| Reversed meaning ("was not launched") | word overlap ignores negation |
| Short answers with no content words | the overlap test is skipped when there are none (`verification.py:39`) |

## Evaluation

| Set | Size | Use |
|---|---|---|
| `eval/questions.json` | 50: 12 factual, 9 technical, 8 comparative, 7 cross-document, 4 multi-page, 10 unanswerable | benchmark |
| `eval/dev_questions.json` | 12 | tune the threshold |
| `eval/comparison_holdout.json` | 9 | check the comparison change |

Each question lists expected keywords and the correct pages ("gold").

| Metric | Meaning | Result |
|---|---|---|
| Precision@5 | share of retrieved passages on a gold page | 49% |
| Recall@5 | share of gold pages retrieved | 83% |
| MRR | rank of the first good passage | 0.85 |
| Answer correctness | keywords present | 68% |
| Citation accuracy | citations on gold pages | 65% |
| Unsupported answers | answers with no gold citation | 3% |
| Correct abstention | unanswerable refused | 90% |
| False abstention | answerable refused | 18% |

Median time 12.75 s, including instant refusals.

**Comparison change:** on 6 new answerable comparisons, correct answers went from 0 to 3; all 3 unanswerable stayed refused (`eval/results/comparison_holdout.json`).

**Read these numbers with care:**
- The questions are not yet checked by a person.
- Keyword matching can be too kind or too strict.
- For split comparisons, up to **10** passages are scored (5 per agency), so "Precision@5" and "Recall@5" are not strictly at 5 for those rows.
- The benchmark uses 18 documents; the app also has the project guide (19 documents, 1,345 chunks).

## Improving quality

| Change | Expected effect | Cost |
|---|---|---|
| Reranker on the top 20 | better precision | more CPU time |
| BM25 plus embeddings | better for names and numbers | moderate code |
| Larger model | fewer wrong facts | more memory |
| OCR and table parsing | more readable content | more dependencies |

These effects are expectations, not measurements.
