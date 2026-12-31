# SpaceRAG

Ask questions about NASA and ISRO space missions, and see which document and page each answer came from.

**Try it online:** [open the SpaceRAG website](https://spacerag-project.vercel.app). If that link does not open, use the [backup copy of the website](https://sanjaysrivastav56.github.io/spacerag/).

The website shows answers that were saved from the app. It does not run the AI model. To type your own questions, [run the app on your computer](#run-it-on-your-computer).

![SpaceRAG home screen with a question box and ready-made questions](docs/images/app-home.png)

## Why this project is useful

Space mission reports are long. The ISRO Annual Report in this project is 262 pages, so finding one fact by hand takes time.

A normal chatbot replies quickly, but it can make things up, and it is hard to check where its answer came from. SpaceRAG works differently:

- It searches only the documents in its library.
- It shows the document name and page number, so you can check the answer yourself.
- When it cannot find enough proof, it says so instead of guessing.
- It runs on your own computer, with no paid AI service.

It is meant for students and anyone curious about space who wants to check a fact against the original report.

This method is called RAG (retrieval augmented generation). In simple words: first find the right text, then write the answer from that text.

## What you can do

- Type a question, or click one of the ready-made questions.
- Read the passage behind an answer and look at the original page.
- Compare NASA and ISRO missions.
- Add your own PDF reports, index them again or remove them.
- See the test scores inside the app.

## Screenshots

### An answer with its source

The answer comes with the document name, the page number and how closely the passage matched the question.

![An answer about the InSight lander with its source document and page](docs/images/app-answer.png)

### When the documents do not have the answer

The documents here say nothing useful about the cost of Apollo 11, so the app does not guess.

![The app replying that the information was not found](docs/images/app-not-found.png)

### Document library

You can see every document, filter by agency and upload your own PDF.

![Library screen with an upload box and the list of documents](docs/images/app-library.png)

### Website

The online version lets you open saved answers without installing anything.

![The online website showing a saved answer](docs/images/website.png)

## How it works

1. The text is read from each PDF, one page at a time, so page numbers are kept.
2. The text is cleaned and cut into small overlapping pieces.
3. Each piece is turned into a list of numbers that stands for its meaning.
4. Your question is turned into numbers in the same way, and the closest pieces are picked.
5. A small AI model on your computer writes an answer using only those pieces.
6. The answer is checked. If the check fails, you get "Information not found in the uploaded documents."

```mermaid
flowchart TD
    A[PDF files] --> B[Read text page by page]
    B --> C[Clean and split into small pieces]
    C --> D[(Saved search index)]
    Q[Your question] --> E[Find the closest pieces]
    D --> E
    E --> F{Close enough?}
    F -- No --> N[Information not found]
    F -- Yes --> G[Model writes an answer]
    G --> H{Does the answer pass the check?}
    H -- No --> N
    H -- Yes --> I[Answer with document and page]
```

When you compare NASA and ISRO, the app splits your question into two parts. Each part is answered from that agency's own documents, and both must have proof.

## Tools used

| Tool | What it does here |
|---|---|
| Python | The language the project is written in |
| Streamlit | The app screens |
| PyMuPDF | Reads text from PDF files |
| Sentence Transformers (`BAAI/bge-small-en-v1.5`) | Turns text into numbers for searching |
| NumPy | Stores those numbers and finds the closest matches |
| Ollama (`qwen2.5:1.5b`) | Runs the answering model on your computer. It is small enough for an 8 GB laptop |
| Matplotlib | Draws the score charts |
| pytest | Runs the automated tests |

The search and answer steps are written directly in Python, without LangChain or LlamaIndex.

## Run it on your computer

These steps are for Windows.

1. Install [Python 3.13](https://www.python.org/downloads/). During setup, tick "Add python.exe to PATH".
2. Install [Ollama](https://ollama.com/download). You do not need an Ollama account.
3. Download this project: press the green **Code** button on GitHub, choose **Download ZIP** and unzip it.
4. Double-click **SpaceRAG.bat**.

The app opens in your browser at http://localhost:8501.

The first start takes several minutes and needs the internet, because it downloads the models and documents and then builds the search index. It also adds a SpaceRAG shortcut to your Desktop. Keep the black window open while you use the app.

If you are not sure what to ask, open the [list of sample questions](SpaceRAG_Questions.pdf).

## Documents used

The library has 18 public documents (11 from NASA and 7 from ISRO) and a short guide about this project. See the [full list of sources](data/sources.json) with their official links. The NASA and ISRO PDF files are not stored here. The app downloads them on the first start.

## How well it works

The app was tested with [50 questions](eval/questions.json). Some ask for a fact, some need more than one page or document, and 10 have no answer in the documents.

| What was measured | Result |
|---|---|
| Answerable questions answered correctly | 68% |
| Questions with no answer that were correctly refused | 90% |
| Answerable questions that were wrongly refused | 18% |
| Right pages found by the search (Recall@5) | 83% |
| Picked pieces that came from a right page (Precision@5) | 49% |
| How near the top the first right piece was (MRR, 1 is best) | 0.85 |
| Citations that pointed to a right page | 65% |
| Answers given without proper support | 3% |

A typical question took about 13 seconds, counting the quick refusals. A full written answer usually takes 20 to 40 seconds on a laptop without a graphics card.

![Chart of correct results for each type of question](eval/results/categories.png)

Keep these points in mind when reading the scores:

- The test questions were drafted from the document text and have not yet been checked by a person.
- Answers are marked by looking for key words, so some marks can be wrong.
- 50 questions is a small test.

## Where it still struggles

- **Comparing NASA and ISRO is the weakest part.** On 6 new comparison questions, correct answers went from 0 to 3 after a fix, and all 3 comparisons with no answer were still refused.
- Sometimes it refuses a question even though the answer is in the documents.
- The small model can copy a long paragraph and miss the fact you asked for, or give a wrong date.
- Pages that are only pictures or scans cannot be read.
- Tables are read as plain text and can lose their layout.

The checks reduce wrong answers but cannot remove them. For anything important, open the page and read it.

## For developers

| Folder or file | What is inside |
|---|---|
| `app.py` | The app screens |
| `spacerag/` | Reading, splitting, searching, answering and checking |
| `scripts/` | Download the documents, build the index, run the tests on questions |
| `data/` | Source list and sample questions |
| `eval/` | Test questions and results |
| `tests/` | Automated tests |
| `docs/` | The website, guides and screenshots |

After the first start, you can run the tests and the 50-question check from the project folder:

```powershell
& "$env:USERPROFILE\.venvs\spacerag\Scripts\python.exe" -m pytest tests
```

```powershell
& "$env:USERPROFILE\.venvs\spacerag\Scripts\python.exe" scripts\run_benchmark.py
```

More guides:

- [How to show this project in an interview](docs/DEMO.md)
- [How to publish, back up and look after it](docs/DEPLOYMENT.md)

## Credits

The documents belong to NASA, ISRO and their authors. This project is not connected to or approved by either agency.
