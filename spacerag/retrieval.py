import re

import numpy as np

AGENCIES = ("NASA", "ISRO")


def is_agency_comparison(question):
    return all(re.search(rf"\b{agency}\b", question, re.I) for agency in AGENCIES)


def cosine(matrix, vector):
    norms = np.linalg.norm(matrix, axis=1) * np.linalg.norm(vector)
    return matrix @ vector / np.where(norms == 0, 1.0, norms)


def _hits(library, order, scores, limit):
    hits = []
    for index in order[:limit]:
        chunk = library.chunks[index]
        document = library.documents[chunk["doc"]]
        hits.append(
            {
                **chunk,
                "title": document["title"],
                "agency": document["agency"],
                "file": document["path"].split("/")[-1],
                "score": float(scores[index]),
            }
        )
    return hits


def retrieve(library, question, top_k, agency=None):
    if not library.chunks:
        return []
    scores = cosine(library.vectors, library.embedder.query(question))
    order = np.argsort(-scores, kind="stable")
    if agency:
        own = [i for i in order if library.documents[library.chunks[i]["doc"]]["agency"] == agency]
        return _hits(library, own, scores, top_k)
    if not is_agency_comparison(question):
        return _hits(library, order, scores, top_k)
    share = (top_k + 1) // 2
    hits = []
    for agency in AGENCIES:
        own = [i for i in order if library.documents[library.chunks[i]["doc"]]["agency"] == agency]
        hits.extend(_hits(library, own, scores, share))
    return sorted(hits, key=lambda hit: -hit["score"])


def has_evidence(question, hits, threshold):
    strong = [hit for hit in hits if hit["score"] >= threshold]
    if is_agency_comparison(question):
        return set(AGENCIES) <= {hit["agency"] for hit in strong}
    return bool(strong)
