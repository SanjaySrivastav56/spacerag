from .config import Settings
from .embeddings import Embedder
from .generation import Ollama
from .retrieval import AGENCIES, has_evidence, is_agency_comparison, retrieve
from .store import Library
from .verification import abstention, valid_split, verify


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
        if is_agency_comparison(question) and hasattr(self.llm, "split"):
            parts = self.llm.split(question)
            if valid_split(question, parts):
                return self._compare(parts)
        return self._answer(question, self.search(question))

    def _compare(self, parts):
        results = [
            self._answer(part, retrieve(self.library, part, self.settings.top_k, agency))
            for agency, part in zip(AGENCIES, parts)
        ]
        hits = [hit for result in results for hit in result["hits"]]
        for agency, result in zip(AGENCIES, results):
            if not result["found"]:
                return abstention(f"for {agency}, {result['reason']}", hits)
        answer = "\n".join(f"{agency}: {result['answer']}" for agency, result in zip(AGENCIES, results))
        citations = [citation for result in results for citation in result["citations"]]
        return {"answer": answer, "found": True, "citations": citations, "hits": hits, "reason": ""}

    def _answer(self, question, hits):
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
