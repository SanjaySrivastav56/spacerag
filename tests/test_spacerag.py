import re
import zlib

import numpy as np
import pymupdf
import pytest

from spacerag.chunking import chunk_text
from spacerag.config import NOT_FOUND, Settings
from spacerag.evaluation import is_correct, retrieval_scores
from spacerag.generation import ModelUnavailable, Ollama
from spacerag.pdf import PdfError, extract_pages
from spacerag.pipeline import SpaceRag
from spacerag.preprocess import clean_page
from spacerag.store import DuplicateDocument, Library, safe_name
from spacerag.verification import valid_split


class WordEmbedder:
    def documents(self, texts):
        vectors = np.zeros((len(texts), 256), dtype=np.float32)
        for row, text in enumerate(texts):
            for word in re.findall(r"[a-z0-9]+", text.lower()):
                vectors[row, zlib.crc32(word.encode()) % 256] += 1
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        return vectors / np.where(norms == 0, 1, norms)

    def query(self, text):
        return self.documents([text])[0]


class ScriptedModel:
    def __init__(self, draft):
        self.draft = draft
        self.calls = 0

    def answer(self, question, hits):
        self.calls += 1
        return self.draft


def make_pdf(*pages, **save):
    document = pymupdf.open()
    for text in pages:
        document.new_page().insert_textbox(pymupdf.Rect(50, 50, 550, 750), text, fontsize=11)
    return document.tobytes(**save)


LANDER = "The test lander has a mass of 1749 kg and carries three payloads to the lunar south pole region."
ORBITER = "The sample orbiter was launched in November and circles Mars in an elliptical orbit for science."


@pytest.fixture
def settings(tmp_path):
    return Settings(data_dir=tmp_path, min_similarity=0.2)


def build(settings, draft, agency="ISRO"):
    rag = SpaceRag(settings, embedder=WordEmbedder(), llm=ScriptedModel(draft))
    rag.library.add_upload("lander.pdf", make_pdf(ORBITER, LANDER), agency)
    return rag


def test_answer_cites_the_correct_page(settings):
    rag = build(settings, {"found": True, "answer": "The test lander mass is 1749 kg.", "sources": [1]})
    result = rag.ask("What is the mass of the test lander?")
    assert result["found"]
    assert result["citations"][0]["page"] == 2


@pytest.mark.parametrize(
    "draft",
    [
        {"found": False, "answer": "", "sources": []},
        {"found": True, "answer": "The test lander mass is 1749 kg.", "sources": []},
        {"found": True, "answer": "The test lander mass is 1749 kg.", "sources": [99]},
        {"found": True, "answer": "The test lander mass is 5000 kg.", "sources": [1]},
        {"found": True, "answer": "Astronauts planted several flags during celebrations.", "sources": [1]},
    ],
)
def test_weak_or_wrongly_cited_answers_are_refused(settings, draft):
    result = build(settings, draft).ask("What is the mass of the test lander?")
    assert result["answer"] == NOT_FOUND
    assert result["citations"] == []


def test_unrelated_question_never_reaches_the_model(settings):
    rag = build(settings, {"found": True, "answer": "x", "sources": [1]})
    rag.settings.min_similarity = 0.9
    assert rag.ask("bitcoin price today")["answer"] == NOT_FOUND
    assert rag.llm.calls == 0


def test_empty_library_and_empty_question(settings):
    rag = SpaceRag(settings, embedder=WordEmbedder(), llm=ScriptedModel({}))
    assert rag.ask("anything")["answer"] == NOT_FOUND
    assert rag.ask("   ")["answer"] == NOT_FOUND


def test_comparison_needs_both_agencies(settings):
    draft = {"found": True, "answer": "The test lander mass is 1749 kg.", "sources": [1]}
    result = build(settings, draft).ask("Compare the NASA and ISRO test lander mass")
    assert result["answer"] == NOT_FOUND


@pytest.mark.parametrize("data", [b"", b"hello", b"%PDF-1.7 broken", make_pdf("")])
def test_malformed_pdfs_are_rejected_and_not_kept(settings, data):
    library = Library(settings, WordEmbedder())
    with pytest.raises(PdfError):
        library.add_upload("bad.pdf", data)
    assert not library.documents
    assert not list(settings.upload_dir.glob("*"))


def test_password_protected_pdf_is_rejected():
    data = make_pdf(LANDER, encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="secret", owner_pw="owner")
    with pytest.raises(PdfError, match="password"):
        extract_pages(data)


def test_duplicates_persistence_reindex_and_remove(settings):
    library = Library(settings, WordEmbedder())
    data = make_pdf(ORBITER, LANDER)
    document_id = library.add_upload("a.pdf", data)
    with pytest.raises(DuplicateDocument):
        library.add_upload("copy.pdf", data)
    reloaded = Library(settings, WordEmbedder())
    assert list(reloaded.documents) == [document_id]
    assert len(reloaded.chunks) == len(reloaded.vectors) == 2
    reloaded.reindex(document_id)
    assert len(reloaded.chunks) == 2
    reloaded.remove(document_id)
    assert not Library(settings, WordEmbedder()).chunks
    assert not list(settings.upload_dir.glob("*"))


def test_damaged_index_gives_a_clear_error(settings):
    settings.index_dir.mkdir(parents=True)
    (settings.index_dir / "index.npz").write_bytes(b"junk")
    with pytest.raises(RuntimeError, match="damaged"):
        Library(settings, WordEmbedder())


def test_upload_names_cannot_escape_the_folder():
    assert safe_name("..\\..\\evil name.pdf") == "evil_name.pdf"
    assert "/" not in safe_name("../../etc/passwd")


def test_missing_model_and_stopped_server(settings, monkeypatch):
    llm = Ollama(settings)
    monkeypatch.setattr(llm, "models", lambda: ["other:latest"])
    with pytest.raises(ModelUnavailable, match="ollama pull"):
        llm.check()
    settings.ollama_url = "http://127.0.0.1:1"
    with pytest.raises(ModelUnavailable, match="not running"):
        Ollama(settings).models()


def test_chunks_overlap_and_respect_size():
    text = " ".join(f"Sentence number {i} talks about orbit insertion and landing." for i in range(100))
    chunks = chunk_text(text, max_words=80, min_words=30, overlap_words=20)
    assert len(chunks) > 1
    assert all(len(chunk.split()) <= 80 for chunk in chunks)
    assert chunks[0].split(". ")[-1].rstrip(".") in chunks[1]


def test_cleaning_joins_broken_words():
    assert clean_page("space-\ncraft in the \ufb01rst orbit") == "spacecraft in the first orbit"


def test_metrics():
    hits = [{"file": "a", "page": 1}, {"file": "a", "page": 2}]
    assert retrieval_scores(hits, {("a", 2), ("a", 3)}) == {"precision": 0.5, "recall": 0.5, "rr": 0.5}
    assert is_correct("It weighs 1,749 kg", [["1749"]])
    assert not is_correct("It weighs 17 kg", [["1749"]])


class SplittingModel:
    def __init__(self, parts):
        self.parts = parts

    def split(self, question):
        return self.parts

    def answer(self, question, hits):
        value = "1749" if "lander" in question else "November"
        return {"found": True, "answer": f"It is {value}.", "sources": [1]}


COMPARISON = "Compare the NASA sample orbiter launch month with the ISRO test lander mass"
PARTS = ("When was the NASA sample orbiter launched month?", "What is the ISRO test lander mass?")


def comparison_rag(settings, parts, nasa_text=ORBITER):
    rag = SpaceRag(settings, embedder=WordEmbedder(), llm=SplittingModel(parts))
    rag.library.add_upload("nasa.pdf", make_pdf(nasa_text), "NASA")
    rag.library.add_upload("isro.pdf", make_pdf(LANDER), "ISRO")
    return rag


def test_comparison_answers_each_agency_from_its_own_documents(settings):
    result = comparison_rag(settings, PARTS).ask(COMPARISON)
    assert result["answer"] == "NASA: It is November.\nISRO: It is 1749."
    assert [c["agency"] for c in result["citations"]] == ["NASA", "ISRO"]


def test_comparison_refuses_when_one_side_has_no_evidence(settings):
    result = comparison_rag(settings, PARTS, nasa_text="Completely different words about gardens and cooking recipes today.").ask(COMPARISON)
    assert result["answer"] == NOT_FOUND
    assert result["reason"].startswith("for NASA")


def test_split_that_invents_content_is_rejected():
    assert valid_split(COMPARISON, PARTS)
    assert not valid_split(COMPARISON, ("What is the Saturn moon Titan diameter?", PARTS[1]))
    assert not valid_split(COMPARISON, (PARTS[1], PARTS[1].replace("ISRO", "NASA")))
    assert not valid_split(COMPARISON, ("", ""))