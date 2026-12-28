import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from spacerag.evaluation import calibrate, load_questions, run
from spacerag.pipeline import SpaceRag

EVAL = ROOT / "eval"
RESULTS = EVAL / "results"
LABELS = {
    "precision_at_k": "Precision@5",
    "recall_at_k": "Recall@5",
    "mrr": "MRR",
    "answer_correctness": "Answer correctness",
    "citation_accuracy": "Citation accuracy",
    "unsupported_answer_rate": "Unsupported answers",
    "correct_abstention_rate": "Correct abstention",
    "false_abstention_rate": "False abstention",
}


def bar_chart(path, names, values, title):
    figure, axis = plt.subplots(figsize=(8, 4.5))
    bars = axis.barh(names, values, color="#3566a8")
    axis.set_xlim(0, 1.08)
    axis.invert_yaxis()
    axis.set_title(title)
    axis.bar_label(bars, labels=[f"{value:.2f}" for value in values], padding=4)
    axis.spines[["top", "right"]].set_visible(False)
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def main():
    rag = SpaceRag()
    library = rag.library
    for document_id, document in list(library.documents.items()):
        if document["agency"] not in ("NASA", "ISRO"):
            library.documents.pop(document_id)
            library._drop_chunks(document_id)
    if "--calibrate" in sys.argv:
        print(calibrate(rag, load_questions(EVAL / "dev_questions.json")))
        return
    report = run(rag, load_questions(EVAL / "questions.json"), progress=lambda line: print(line, flush=True))
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "latest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    present = [key for key in LABELS if report["summary"][key] is not None]
    bar_chart(RESULTS / "metrics.png", [LABELS[k] for k in present], [report["summary"][k] for k in present], "Benchmark results")
    categories = report["categories"]
    values = [
        summary["correct_abstention_rate"] if summary["answer_correctness"] is None else summary["answer_correctness"]
        for summary in categories.values()
    ]
    bar_chart(RESULTS / "categories.png", list(categories), values, "Correct outcome by question type")
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()
