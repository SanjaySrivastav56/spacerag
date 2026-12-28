# Glossary

[Contents](README.md)

| Term | Meaning in this project |
|---|---|
| Abstention | refusing with the "Information not found" sentence |
| Agency | label on a document: NASA, ISRO or Other |
| Calibration | choosing the similarity threshold on development questions |
| Catalog | `data/catalog.json`, the documents to download |
| Manifest | `data/sources.json`, what was downloaded |
| Chunk / passage | up to 180 words from one page |
| Overlap | words repeated at the start of the next chunk |
| Citation | document and PDF page shown with an answer |
| PDF page number | position in the file; can differ from the printed number |
| Gold page | a page marked as correct for a benchmark question |
| Holdout | questions not used while building a change |
| Index | `data/index/index.npz`: chunks, documents, vectors |
| Embedding | list of numbers representing meaning |
| Hit | a retrieved chunk with its score |
| Draft | the model's JSON before checking |
| Split | turning a comparison into two questions |
| Saved answer | an answer stored for the website |
| Demo mode | app without Ollama (`SPACERAG_DEMO=1`) |
| NTRS | NASA Technical Reports Server |
| Unreadable page | a page with fewer than 8 words of text |
