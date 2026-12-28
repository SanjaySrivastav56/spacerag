# 5. End-to-end execution

[Contents](README.md) · Previous: [Code deep dive](04-code-deep-dive.md) · Next: [Backend and data](06-backend-and-data.md)

The requests and responses below were captured from a real run on 2026-12-28.

## Journey 1: ask a fact

Question: `What is the mass of the Ingenuity Mars helicopter?`

| Step | Call | Data |
|---|---|---|
| 1 | Form submit, `app.py:138-147` | question text |
| 2 | `answer_question`, `app.py:88-97` | calls `rag.ask` |
| 3 | `SpaceRag.ask`, `pipeline.py:19-27` | not a comparison |
| 4 | `retrieve`, `retrieval.py:34-43` | 5 hits |
| 5 | `has_evidence`, `retrieval.py:52-56` | best score 0.824 ≥ 0.71 |
| 6 | `Ollama.answer`, `generation.py:69-70` | prompt with 5 passages |
| 7 | `verify`, `verification.py:23-43` | passes |
| 8 | `show_result`, `app.py:72-85` | answer card and source |

Retrieved (file, page, score): `nasa_ingenuity_performance.pdf` p2 0.824, p2 0.790, p2 0.786, p2 0.784, p1 0.776.

Request to `POST http://127.0.0.1:11434/api/generate` (shortened):

```json
{
  "model": "qwen2.5:1.5b",
  "system": "You answer questions about space mission documents using only the numbered sources. ...",
  "prompt": "SOURCES\n\n[1] NASA | Hover and Forward Flight Performance Modeling of the Ingenuity Mars Helicopter | page 2\n... has a mass of 1.8 kg and a rotor diameter of 1.21 m. ...\n\nQUESTION: ...",
  "format": {"type": "object", "properties": {"found": {"type": "boolean"}, "answer": {"type": "string"}, "sources": {"type": "array", "items": {"type": "integer"}}}, "required": ["found", "answer", "sources"]},
  "stream": false,
  "options": {"temperature": 0, "seed": 7, "num_ctx": 4096, "num_predict": 300}
}
```

Response text (867 prompt tokens, 34 answer tokens):

```json
{"found": true, "answer": "The mass of the Ingenuity Mars helicopter is 1.8 kg.", "sources": [1]}
```

Final result: that answer, cited to page 2.

## Journey 2: compare NASA and ISRO

Question: `Compare the mass of NASA's Ingenuity helicopter with the mass of ISRO's Chandrayaan-3 rover.`

**Call 1, split** (`pipeline.py:23-26`). Response:

```json
{"nasa_question": "What is the mass of NASA's Ingenuity helicopter?",
 "isro_question": "What is the mass of ISRO's Chandrayaan-3 rover?"}
```

`valid_split` accepts it.

**Call 2, NASA only.** Response: `{"found": true, "answer": "The mass of NASA's Ingenuity helicopter is 1.8 kg.", "sources": [1,2,3,4,5]}`

**Call 3, ISRO only.** Response: `{"found": true, "answer": "26 kg", "sources": [1, 4]}`

**Combined** (`pipeline.py:38`):

```text
NASA: The mass of NASA's Ingenuity helicopter is 1.8 kg.
ISRO: 26 kg
```

Citations after removing duplicate pages: NASA pages 2 and 1; Chandrayaan-3 brochure pages 8 and 6.

Note that the model listed all five NASA sources, including ones it may not have needed. Citations show what the model *claimed* to use, after checks.

## Journey 3: a refusal

Question: `Who was the first person to walk on the Moon during Apollo 11?`

Best score is 0.592 (`nasa_lcross_water.pdf` p1), below 0.71. The model is **never called** (`pipeline.py:43-44`).

```text
answer: Information not found in the uploaded documents.
reason: no passage was similar enough to the question
```

## Journey 4: upload a PDF

1. `app.py:156-166`: choose files and an agency.
2. `store.py:114-127`: size, duplicate check, save to `data/uploads/<id>_<name>.pdf`.
3. `store.py:91-112` → `_build` (63-79): extract, clean, chunk, embed.
4. `store.py:50-55`: save the index.
5. Failure: the saved file is deleted and the UI shows the message.

## Journey 5: first start

`SpaceRAG.bat` → `start.ps1` → Ollama running → model pulled → venv and packages → `download_documents.py` → `build_index.py` → `streamlit run app.py`.

## Journey 6: website visitor

1. Taps a question under "Not sure what to ask?".
2. The script scrolls up, types the question into the box two letters at a time, presses **Launch search** (`make_site.py:101-118`).
3. The submit handler (119-126) shows "Searching the saved answers..." for 0.9 s.
4. `answer` (127-145) finds the saved question and shows its saved answer and sources.

No server or model is involved.
