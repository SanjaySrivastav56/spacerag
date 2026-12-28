# Interview cheat sheet

[Contents](README.md)

**One line:** Ask NASA and ISRO documents, get an answer with a page number, or an honest refusal.

**Flow:** PDF → pages → clean → chunks → embeddings → NumPy index. Question → top 5 → threshold → model → checks → answer.

**Numbers:** 180-word chunks, 40 overlap · top 5 · threshold 0.71 · support 0.6 · temperature 0 · seed 7.

**Models:** bge-small-en-v1.5 (search) · qwen2.5:1.5b in Ollama (answers).

**Results (50 questions, not human-checked):** recall@5 83% · MRR 0.85 · correct 68% · correct refusal 90% · wrong refusal 18%.

**Comparison fix:** 0/6 → 3/6 on new questions.

**Three strengths:** hand-built pipeline, citations, measured failures.

**Three weaknesses:** small model, shallow checks, no OCR.

**Three next steps:** human-check questions, hybrid search, reranking.

**Never say:** "it cannot hallucinate", "the website runs the AI", "the questions are manually verified".
