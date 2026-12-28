import json
import platform
import re
import statistics
import time
from collections import defaultdict
from datetime import datetime, timezone

from .retrieval import has_evidence


def normalise(text):
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text.lower())
    return re.sub(r"\s+", " ", text.replace("\u2013", "-").replace("\u2011", "-"))


def is_correct(answer, keywords):
    text = normalise(answer)
    return all(any(normalise(option) in text for option in group) for group in keywords)


def gold_pages(item):
    return {(source["file"], page) for source in item["gold"] for page in source["pages"]}


def retrieval_scores(hits, gold):
    ranked = [(hit["file"], hit["page"]) for hit in hits]
    relevant = [page in gold for page in ranked]
    first = next((rank for rank, value in enumerate(relevant, 1) if value), 0)
    return {
        "precision": sum(relevant) / len(ranked) if ranked else 0.0,
        "recall": len(gold & set(ranked)) / len(gold),
        "rr": 1 / first if first else 0.0,
    }


def score(item, result):
    row = {
        "id": item["id"],
        "category": item["category"],
        "question": item["question"],
        "answerable": item["answerable"],
        "abstained": not result["found"],
        "answer": result["answer"],
        "reason": result["reason"],
        "citations": [{"file": c["file"], "page": c["page"]} for c in result["citations"]],
        "retrieved": [{"file": h["file"], "page": h["page"], "score": round(h["score"], 4)} for h in result["hits"]],
    }
    if item["answerable"]:
        gold = gold_pages(item)
        row.update(retrieval_scores(result["hits"], gold))
        cited = [(c["file"], c["page"]) for c in result["citations"]]
        row["correct"] = result["found"] and is_correct(result["answer"], item["keywords"])
        row["cited_gold"] = sum(page in gold for page in cited)
        row["cited_total"] = len(cited)
        row["unsupported"] = result["found"] and not row["cited_gold"]
    else:
        row["correct"] = not result["found"]
        row["unsupported"] = result["found"]
    return row


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else None


def summarise(rows):
    answerable = [row for row in rows if row["answerable"]]
    unanswerable = [row for row in rows if not row["answerable"]]
    given = [row for row in rows if not row["abstained"]]
    cited_total = sum(row.get("cited_total", 0) for row in rows)
    return {
        "questions": len(rows),
        "precision_at_k": mean(row["precision"] for row in answerable),
        "recall_at_k": mean(row["recall"] for row in answerable),
        "mrr": mean(row["rr"] for row in answerable),
        "answer_correctness": mean(row["correct"] for row in answerable),
        "citation_accuracy": sum(row.get("cited_gold", 0) for row in rows) / cited_total if cited_total else None,
        "unsupported_answer_rate": mean(row["unsupported"] for row in given),
        "correct_abstention_rate": mean(row["abstained"] for row in unanswerable),
        "false_abstention_rate": mean(row["abstained"] for row in answerable),
        "median_seconds": statistics.median(row["seconds"] for row in rows) if rows and "seconds" in rows[0] else None,
    }


def by_category(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["category"]].append(row)
    return {name: summarise(group) for name, group in groups.items()}


def calibrate(rag, items):
    best = []
    observed = []
    for item in items:
        hits = rag.search(item["question"])
        observed.append((item, hits))
    for step in range(45, 81):
        threshold = step / 100
        answerable = [has_evidence(i["question"], h, threshold) for i, h in observed if i["answerable"]]
        rejected = [not has_evidence(i["question"], h, threshold) for i, h in observed if not i["answerable"]]
        balanced = (mean(answerable) + mean(rejected)) / 2
        best.append((balanced, threshold))
    top = max(value for value, _ in best)
    winners = [threshold for value, threshold in best if value == top]
    return {"threshold": winners[len(winners) // 2], "balanced_accuracy": top}


def run(rag, items, progress=print):
    rows = []
    for number, item in enumerate(items, 1):
        started = time.perf_counter()
        result = rag.ask(item["question"])
        row = score(item, result)
        row["seconds"] = round(time.perf_counter() - started, 1)
        rows.append(row)
        progress(f"{number:2}/{len(items)} {item['id']} correct={row['correct']} abstained={row['abstained']} {row['seconds']}s")
    settings = rag.settings
    return {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config": {
            "llm_model": settings.llm_model,
            "embedding_model": settings.embedding_model,
            "top_k": settings.top_k,
            "chunk_words": settings.chunk_words,
            "overlap_words": settings.overlap_words,
            "min_similarity": settings.min_similarity,
            "min_support": settings.min_support,
            "documents": len(rag.library.documents),
            "chunks": len(rag.library.chunks),
            "platform": platform.platform(),
        },
        "summary": summarise(rows),
        "categories": by_category(rows),
        "rows": rows,
    }


def load_questions(path):
    return json.loads(path.read_text(encoding="utf-8"))
