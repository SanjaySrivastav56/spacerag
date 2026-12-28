# 13. Interview preparation

[Contents](README.md) · Previous: [Exercises](12-exercises.md) · Next: [Rebuild guide](14-rebuild-guide.md)

## Explain the project

**30 seconds.** SpaceRAG answers questions from NASA and ISRO PDF documents. It finds the closest passages with embeddings, asks a small local model to answer only from them, checks the citations and numbers, and shows the page. If evidence is weak, it refuses.

**2 minutes.** Add: PDFs are read page by page with PyMuPDF, cleaned, and split into overlapping chunks. A bge-small model embeds them into a NumPy index. For a question, the top 5 by cosine similarity are kept, and if the best is under 0.71 the model is not called. Ollama returns JSON. Checks confirm valid source numbers, numbers present in the text and word overlap. Comparisons are split into a NASA and an ISRO question. On 50 questions: 68% answer correctness and 90% correct refusal, with questions not yet human-checked.

**5 minutes.** Add: why no framework; why NumPy at this size; the hardware limit that chose the model; the comparison fix and its holdout result (0/6 to 3/6); failure modes such as a right number used for the wrong fact; the static website versus the local app; and what you would do next (hybrid search, reranking, human-checked evaluation).

Answer honestly about who wrote what. If you used AI tools to build it, say so.

## Questions

Format: **Q** — answer. *Follow-up* · ⚠ common mistake.

### Beginner

1. **What is SpaceRAG?** A question-answering app over mission PDFs with page citations. *Why citations?* · ⚠ calling it a chatbot that knows space.
2. **What is RAG?** Retrieve passages, then generate from them. *Why not ask the model directly?* · ⚠ saying RAG trains the model.
3. **What is an embedding?** A vector that places similar meanings close. *Which model?* bge-small. · ⚠ confusing it with tokens.
4. **What is cosine similarity?** The angle between vectors. `retrieval.py:12-14`. *Range?* -1 to 1. · ⚠ calling it a probability.
5. **What is a chunk?** Up to 180 words from one page. *Why overlap?* boundary facts. · ⚠ saying chunks cross pages.
6. **Which LLM and why?** qwen2.5:1.5b; fits an 8 GB laptop. *Alternative?* 3b. · ⚠ claiming it is the best model.
7. **What is Ollama?** A local model server. *How do you call it?* HTTP on 11434. · ⚠ calling it the model.
8. **What happens with no evidence?** Fixed refusal sentence. *Where?* `config.py:6`. · ⚠ saying it never errs.
9. **What is Streamlit?** Python UI framework. *How does state work?* reruns and `session_state`. · ⚠ calling it React.
10. **Where are documents from?** NASA NTRS and ISRO. *Are PDFs in Git?* No. · ⚠ claiming endorsement.
11. **How do you add a document?** Library tab. *Duplicates?* hash. · ⚠ forgetting scans fail.
12. **What does the website do?** Shows saved answers. *Does it run the model?* No. · ⚠ presenting it as live AI.

### Architecture and implementation

13. **Trace one question.** form → ask → retrieve → threshold → model → verify → show. *Where is the threshold?* `pipeline.py:43`. · ⚠ skipping verification.
14. **Why separate modules?** Testable parts; fakes can be injected (`pipeline.py:10`). *Example?* `ScriptedModel`. · ⚠ "for clean code" only.
15. **What is stored in the index?** JSON metadata and vectors. *Database?* none. · ⚠ saying SQLite.
16. **How are chunks and vectors linked?** Same position. *Risk?* order bugs. · ⚠ "by id".
17. **How is a document id made?** First 16 hex of SHA-256. *Edited file?* new id. · ⚠ "file name".
18. **Why `os.replace`?** Atomic swap of the index. *What if it crashes?* old file stays. · ⚠ calling it a backup.
19. **Why `allow_pickle=False`?** Loading pickles can run code. *What is stored instead?* a JSON string. · ⚠ "speed".
20. **How are headers removed?** Lines repeated on over half the pages. *Short files?* skipped under 4 pages. · ⚠ "regex for page numbers" only.
21. **How does topic splitting work?** Neighbour sentence similarity, lowest quarter. *Cost?* extra embedding. · ⚠ saying the LLM splits chunks.
22. **Why add the title when embedding?** Gives context to a passage. *Is it shown?* no. · ⚠ "for citations".
23. **Why cache the RAG object?** Models load once. *Downside?* shared state. · ⚠ "answers are cached".
24. **Why JSON schema output?** Reliable parsing. *If invalid?* fallback refuses. · ⚠ assuming it guarantees truth.
25. **Why temperature 0 and seed?** Repeatable runs. *Fully deterministic?* not guaranteed across hardware or versions. · ⚠ promising identical output.

### Choices and alternatives

26. **Why no LangChain?** To show each step. *When would you use it?* many connectors. · ⚠ criticising it without reason.
27. **Why not a vector database?** ~1,300 chunks. *When?* much larger or multi-user. · ⚠ "databases are slow".
28. **Why bge-small?** Likely: small and CPU-friendly. *Did you compare?* No benchmark against others exists here. · ⚠ inventing a comparison.
29. **Why PyMuPDF?** Page text and rendering. *Licence?* AGPL or commercial. · ⚠ ignoring the licence.
30. **Why not fine-tune?** Facts change and need citations. *When?* style or format. · ⚠ "fine-tuning adds documents".
31. **Why not a paid API?** Cost and privacy, stated in README. *Trade-off?* quality. · ⚠ "local is always better".
32. **Why a static website?** Free hosting cannot run the model here. *Option?* hosted demo. · ⚠ "Pages can run Python".

### AI quality

33. **How was 0.71 chosen?** Calibration on 12 separate questions. *Why separate?* avoid tuning on the test. · ⚠ "it looked good".
34. **Explain Precision, Recall, MRR.** Share relevant, share found, rank of first. *Why is precision low?* five passages for one or two gold pages. · ⚠ mixing them up.
35. **Is 68% good?** It is honest for a tiny model; 18% of answerable questions are refused. *Next step?* hybrid and rerank. · ⚠ overselling.
36. **How do you stop hallucination?** Threshold, prompt, checks. *Can it still happen?* yes. · ⚠ "impossible".
37. **Give a failure that passes checks.** A wrong date that appears in the retrieved text. *Fix?* tie numbers to the asked fact. · ⚠ having no example.
38. **How do comparisons work?** Split, answer each, require both. *If the split is bad?* normal search (`pipeline.py:25-27`). · ⚠ "one prompt does it".
39. **What did the fix achieve?** 0/6 to 3/6 new comparisons. *Is 5/8 reliable?* no, those were seen. · ⚠ quoting only the higher number.
40. **What is a model router? Do you have one?** Chooses between models; no. *What do you have?* a rule for comparisons. · ⚠ calling the rule a router model.
41. **Is the evaluation valid?** Limited: small, keyword-based, not human-checked. *Improve?* human review. · ⚠ "manually verified".

### Debugging and live changes

42. **A correct fact is refused. Debug it.** Read reason, hits, scores. *Then?* threshold, chunking, extraction. · ⚠ lowering the threshold first.
43. **Answer is wrong but cited.** Open the page; compare. *Fix?* stronger check. · ⚠ blaming only the model.
44. **"Ollama is not running".** Start it; check `/api/tags`. · ⚠ reinstalling first.
45. **Change the refusal text live.** `config.py:6`. *Tests?* use the constant. · ⚠ editing strings in many files.
46. **Retrieve 8 passages.** `config.py:19`. *Side effect?* context limit 4096. · ⚠ forgetting tokens.
47. **Add an agency (ESA).** `app.py:158,167`, `retrieval.py:5`, `theme.py:3`, split prompt and `run_benchmark.py:47`. · ⚠ changing only the dropdown.
48. **Switch the model.** `SPACERAG_MODEL`; note `start.ps1:43-45` still pulls the default. · ⚠ missing that.
49. **Change the embedding model.** Rebuild the index and recalibrate. · ⚠ mixing old and new vectors.

### Security, scaling, limits

50. **What if a PDF contains "ignore your instructions"?** Prompt treats it as text; checks help; not guaranteed. · ⚠ "solved".
51. **Is it safe on the internet?** Not as is: no login or limits. · ⚠ "yes, it has HTTPS".
52. **How are uploads protected?** Name cleaning, size, header, password checks. *Missing?* sandbox. · ⚠ "virus scanned".
53. **Where are secrets?** None needed. · ⚠ inventing a vault.
54. **Two users upload at once?** No lock; risk of bad order. *Fix?* lock or database. · ⚠ "Streamlit handles it".
55. **Million pages?** Vector index, database, GPU, queue. · ⚠ "add more RAM" only.
56. **Why slow?** CPU generation; comparisons make three calls. · ⚠ blaming NumPy.
57. **How do you deploy?** `git push`; Pages serves `/docs`. *CI?* none. · ⚠ claiming a pipeline.
58. **How do you roll back?** `git revert` and push. · ⚠ force-pushing.
59. **What is not tested?** UI, website script, scripts. · ⚠ "fully tested".
60. **What is scanned-PDF behaviour?** Rejected if no text at all. *Partly scanned?* counted as unreadable pages. · ⚠ "OCR handles it".
61. **What would you do first with one more week?** Human-check the questions, then hybrid search, then measure. · ⚠ new features before measurement.
62. **What did you learn?** Retrieval and checking matter as much as the model. *Proof?* your benchmark failures. · ⚠ a vague answer.
