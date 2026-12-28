import json
import sys
from html import escape
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]

GUIDE = [
    (
        "What SpaceRAG is",
        [
            "What is SpaceRAG? SpaceRAG is a research assistant for space missions. It answers questions from NASA and ISRO documents and shows the document and page behind every answer.",
            "What is RAG? RAG means retrieval augmented generation. SpaceRAG first retrieves passages from the documents, then a language model writes an answer from those passages.",
            "What can I ask SpaceRAG? You can ask any question. SpaceRAG answers when the documents in its library contain the answer.",
        ],
    ),
    (
        "How SpaceRAG works",
        [
            "How does SpaceRAG find the right passages? SpaceRAG turns passages and questions into embeddings and compares them with cosine similarity using NumPy. It keeps the five closest passages.",
            "How does SpaceRAG read PDF files? SpaceRAG reads PDF files with PyMuPDF, keeps the page numbers, cleans the text and splits it into overlapping chunks.",
            "Which model does SpaceRAG use to write answers? SpaceRAG writes answers with the qwen2.5:1.5b model running locally in Ollama.",
            "Which model does SpaceRAG use for embeddings? SpaceRAG uses the BAAI bge-small-en-v1.5 embedding model.",
        ],
    ),
    (
        "Trust and limits",
        [
            "What does SpaceRAG do when it cannot find an answer? SpaceRAG replies that the information was not found in the uploaded documents, and it does not guess.",
            "Why does SpaceRAG show page numbers? A page number tells you which page of the PDF file the answer came from, so you can check it yourself.",
            "Does SpaceRAG need the internet? After the first setup, SpaceRAG runs on your own computer and does not use a paid API.",
            "What are the limits of SpaceRAG? SpaceRAG cannot read pictures or scanned pages, tables can lose their layout, and the small model can miss answers or make mistakes.",
        ],
    ),
]


def write_pdf(path, pages):
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = pymupdf.DocumentWriter(str(path))
    page = pymupdf.paper_rect("a4")
    area = page + (56, 56, -56, -56)
    for body in pages:
        story = pymupdf.Story(body, user_css="body{font-family:sans-serif;font-size:11pt} h1{font-size:18pt} h2{font-size:13pt}")
        more = True
        while more:
            device = writer.begin_page(page)
            more, _ = story.place(area)
            story.draw(device)
            writer.end_page()
    writer.close()


def guide():
    pages = [
        f"<h1>{escape(title)}</h1>" + "".join(f"<p>{escape(line)}</p>" for line in lines) for title, lines in GUIDE
    ]
    write_pdf(ROOT / "data" / "guide" / "About_SpaceRAG.pdf", pages)


def question_sheet():
    path = ROOT / "data" / "question_sheet.json"
    if not path.exists():
        return
    sheet = json.loads(path.read_text(encoding="utf-8"))
    body = "<h1>SpaceRAG: questions to remember</h1><p>Each question was asked to the app and gave the answer shown. Wording matters, so ask them as written.</p>"
    for topic, items in sheet.items():
        body += f"<h2>{escape(topic)}</h2>"
        body += "".join(f"<p><b>{escape(i['question'])}</b><br>{escape(i['answer'])}<br><i>{escape(i['source'])}</i></p>" for i in items)
    write_pdf(ROOT / "SpaceRAG_Questions.pdf", [body])


if __name__ == "__main__":
    guide()
    question_sheet()
    print("PDF files written")
