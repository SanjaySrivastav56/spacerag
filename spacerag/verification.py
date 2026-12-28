import re

from .config import NOT_FOUND
from .retrieval import AGENCIES, is_agency_comparison

STOPWORDS = set(
    "a an the and or of to in on at for from by with was were is are be been being it its this that these those as "
    "which who whom what when where how than then also into about over under between during after before both while "
    "has have had will would can could used using mission spacecraft nasa isro".split()
)


def content_words(text):
    words = re.findall(r"[a-z][a-z0-9-]+", text.lower())
    return {word[:6] for word in words if word not in STOPWORDS}


def numbers(text):
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def verify(question, draft, hits, min_support):
    answer = re.sub(r"\s*\[\d+(?:\s*,\s*\d+)*\]", "", str(draft.get("answer", ""))).strip()
    if not draft.get("found") or not answer or "not found" in answer.lower():
        return None, [], "the model found no answer in the retrieved text"
    cited = sorted({n for n in draft.get("sources", []) if isinstance(n, int) and 1 <= n <= len(hits)})
    if not cited:
        return None, [], "the answer had no valid citation"
    evidence = " ".join(f"{hits[n - 1]['title']} {hits[n - 1]['text']}" for n in cited)
    missing = numbers(answer) - numbers(evidence) - numbers(question)
    for value in sorted(missing):
        match = next((n for n, hit in enumerate(hits, 1) if value in numbers(hit["text"])), None)
        if match is None:
            return None, [], f"the number {value} does not appear in the retrieved text"
        cited = sorted(set(cited) | {match})
    evidence = " ".join(f"{hits[n - 1]['title']} {hits[n - 1]['text']}" for n in cited)
    words = content_words(answer)
    if words and len(words & content_words(evidence)) / len(words) < min_support:
        return None, [], "the answer was not supported by the cited text"
    if is_agency_comparison(question) and not set(AGENCIES) <= {hits[n - 1]["agency"] for n in cited}:
        return None, [], "the comparison did not cite both NASA and ISRO"
    return answer, cited, ""


def valid_split(question, parts):
    allowed = content_words(question)
    for agency, part in zip(AGENCIES, parts):
        other = AGENCIES[1 - AGENCIES.index(agency)]
        words = content_words(part)
        if not words or re.search(rf"\b{other}\b", part, re.I):
            return False
        if len(words & allowed) / len(words) < 0.7 or not numbers(part) <= numbers(question):
            return False
    return True


def abstention(reason, hits):
    return {"answer": NOT_FOUND, "found": False, "citations": [], "hits": hits, "reason": reason}
