from .config import Settings
from .embeddings import Embedder
from .generation import Ollama
from .retrieval import has_evidence, retrieve
from .store import Library
from .verification import abstention, verify


class SpaceRag:
    def __init__(self, settings=None, embedder=None, llm=None):
        self.settings = settings or Settings()
        self.embedder = embedder or Embedder(self.settings.embedding_model, self.settings.query_prefix)
        self.llm = llm or Ollama(self.settings)
        self.library = Library(self.settings, self.embedder)

    def search(self, question):
        return retrieve(self.library, question.strip(), self.settings.top_k)

    def ask(self, question):
        question = question.strip()
        if not question:
            return abstention("the question was empty", [])
        hits = self.search(question)
        if not has_evidence(question, hits, self.settings.min_similarity):
            return abstention("no passage was similar enough to the question", hits)
        draft = self.llm.answer(question, hits)
        answer, cited, reason = verify(question, draft, hits, self.settings.min_support)
        if answer is None:
            return abstention(reason, hits)
        pages = {}
        for n in cited:
            pages.setdefault((hits[n - 1]["doc"], hits[n - 1]["page"]), hits[n - 1])
        citations = [
            {key: hit[key] for key in ("doc", "title", "file", "agency", "page", "text", "score")}
            for hit in pages.values()
        ]
        return {"answer": answer, "found": True, "citations": citations, "hits": hits, "reason": ""}
