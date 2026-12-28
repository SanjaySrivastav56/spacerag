# Showing SpaceRAG in an interview

Before you start: close heavy apps, open Ollama, run `.\start.ps1`, and ask one question to load the model.

1. **The problem** (30 seconds): a chatbot can invent facts. SpaceRAG answers only from documents and shows the page.
2. **A fact**: ask "When did the Mars Orbiter Spacecraft successfully enter orbit around Mars?" Open the citation and show the PDF page.
3. **A comparison**: ask "Compare the mass of NASA's Ingenuity helicopter with the mass of ISRO's Chandrayaan-3 rover."
4. **A refusal**: ask "How many astronauts were aboard Apollo 11?"
5. **Your own PDF**: add one in the Library tab, ask about it, then remove it.
6. **Honesty about quality**: open the Evaluation tab and explain one failure.

Try each question yourself before the interview. A small model does not answer every question correctly.

## Questions you may get

**Why no LangChain?** To show how extraction, chunking, retrieval and citation checking work.

**Why NumPy and not a vector database?** About 1,300 passages can be compared directly in a few milliseconds.

**How do you stop made-up answers?** A similarity threshold, a model instruction to say when it cannot answer, then checks on citations, numbers and word overlap. These reduce errors and do not remove them.

**What would you improve?** A larger model, OCR for picture pages, keyword search combined with embeddings, and better table reading.
