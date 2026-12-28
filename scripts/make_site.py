import json
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/SanjaySrivastav56/spacerag"
METRICS = [
    ("precision_at_k", "Precision@5"),
    ("recall_at_k", "Recall@5"),
    ("mrr", "MRR"),
    ("answer_correctness", "Answer correctness"),
    ("citation_accuracy", "Citation accuracy"),
    ("unsupported_answer_rate", "Unsupported answers"),
    ("correct_abstention_rate", "Correct refusals"),
    ("false_abstention_rate", "Wrong refusals"),
]

STYLE = """
:root{--line:#ffffff1f;--muted:#9aa6c8}
*{box-sizing:border-box}
body{margin:0;font:16px/1.6 system-ui,Segoe UI,sans-serif;color:#e8ecf8;
background:radial-gradient(ellipse at 80% -10%,#2b1d5e,transparent 55%),radial-gradient(ellipse at 0 100%,#0b3a5b,transparent 50%),#070b17;background-attachment:fixed}
main{max-width:1000px;margin:auto;padding:24px}
a{color:#8fc7ff}
h1{font-size:clamp(2.4rem,8vw,4rem);margin:40px 0 8px;background:linear-gradient(90deg,#fff,#8fc7ff,#c3a6ff);-webkit-background-clip:text;color:transparent}
h2{margin-top:56px}
.button{display:inline-block;padding:12px 20px;border-radius:14px;border:1px solid var(--line);margin:0 8px 8px 0;text-decoration:none;color:#fff}
.button.main{background:linear-gradient(90deg,#3b82f6,#8b5cf6);border:0}
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(210px,1fr))}
.card{border:1px solid var(--line);border-radius:18px;padding:16px 20px;background:#111934cc}
.big{font-size:2rem}
.muted{color:var(--muted)}
.flow{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.flow span{padding:8px 14px;border-radius:99px;border:1px solid var(--line);background:#ffffff0a}
.questions button{display:block;width:100%;text-align:left;margin:0 0 8px;padding:12px 16px;border-radius:12px;border:1px solid var(--line);background:#131c3b;color:inherit;font:inherit;cursor:pointer}
.questions button:hover,.questions button[aria-pressed=true]{border-color:#8fc7ff}
#answer{min-height:120px;border-color:#4ade8066}
img{max-width:100%;border-radius:18px;border:1px solid var(--line)}
pre{overflow:auto;background:#0b1124;border:1px solid var(--line);border-radius:12px;padding:14px}
"""

SCRIPT = """
const data = JSON.parse(document.getElementById("data").textContent);
const box = document.getElementById("answer");
function add(tag, text, parent) {
  const node = document.createElement(tag);
  node.textContent = text;
  (parent || box).appendChild(node);
  return node;
}
document.querySelectorAll(".questions button").forEach(button => button.addEventListener("click", () => {
  document.querySelectorAll(".questions button").forEach(other => other.setAttribute("aria-pressed", other === button));
  const item = data[button.dataset.index];
  box.textContent = "";
  add("strong", item.question);
  add("p", item.answer);
  item.sources.forEach(source => {
    const line = add("div", "");
    const link = add("a", source.title + ", page " + source.page, line);
    link.href = source.url;
  });
  box.scrollIntoView({block: "nearest", behavior: "smooth"});
}));
"""


def recorded(report, sources):
    good = [r for r in report["rows"] if r["correct"] and not r["unsupported"]]
    answered = [r for r in good if r["answerable"]][:12]
    refused = [r for r in good if not r["answerable"]][:3]
    items = []
    for row in answered + refused:
        cited = {(c["file"], c["page"]) for c in row["citations"]}
        items.append(
            {
                "question": row["question"],
                "answer": row["answer"],
                "sources": [
                    {"title": sources[f]["title"], "page": p, "url": sources[f]["page"]} for f, p in sorted(cited)
                ],
            }
        )
    return items


def percent(value):
    return "n/a" if value is None else f"{value:.0%}"


def main():
    report = json.loads((ROOT / "eval" / "results" / "latest.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
    sources = {entry["file"]: entry for entry in manifest}
    items = recorded(report, sources)
    for image in ("metrics.png", "categories.png"):
        shutil.copy(ROOT / "eval" / "results" / image, ROOT / "docs" / image)
    summary = report["summary"]
    cards = "".join(
        f'<div class="card"><div class="muted">{name}</div><div class="big">{percent(summary[key])}</div></div>'
        for key, name in METRICS
    )
    buttons = "".join(
        f'<button data-index="{index}" aria-pressed="false">{escape(item["question"])}</button>'
        for index, item in enumerate(items)
    )
    rows = report["rows"]
    failed = [r for r in rows if not r["correct"]]
    refused_wrongly = sum(1 for r in failed if r["answerable"] and r["abstained"])
    wrong = sum(1 for r in failed if r["answerable"] and not r["abstained"])
    invented = sum(1 for r in failed if not r["answerable"])
    documents = "".join(
        f'<li><a href="{escape(e["page"])}">{escape(e["title"])}</a> <span class="muted">({e["agency"]})</span></li>'
        for e in manifest
    )
    shot = '<p><img src="screenshot.png" alt="SpaceRAG app screen"></p>' if (ROOT / "docs" / "screenshot.png").exists() else ""
    payload = json.dumps(items).replace("<", "\\u003c")
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SpaceRAG: space mission research assistant</title>
<meta name="description" content="A RAG application that answers from NASA and ISRO documents with page citations.">
<style>{STYLE}</style>
</head>
<body>
<main>
<h1>SpaceRAG</h1>
<p class="muted">A research assistant that answers from NASA and ISRO documents, shows the page behind each answer, and refuses when the evidence is missing.</p>
<p><a class="button main" href="#try">Try recorded answers</a><a class="button" href="{REPO}">Source code</a><a class="button" href="{REPO}#readme">Setup guide</a></p>
{shot}
<h2>What it does</h2>
<div class="grid">
<div class="card"><b>Page citations</b><br>Every answer names the document and PDF page.</div>
<div class="card"><b>Refuses to guess</b><br>Weak evidence gives "Information not found in the uploaded documents."</div>
<div class="card"><b>NASA and ISRO</b><br>Comparisons need evidence from both.</div>
<div class="card"><b>Runs locally</b><br>Ollama and NumPy. No paid API or RAG framework.</div>
</div>
<h2 id="try">Try recorded answers</h2>
<p class="muted">These are real answers recorded from the benchmark run, not a live model. This free website cannot run Ollama. Only questions answered correctly are listed here; the full results below include the failures.</p>
<div class="grid">
<div class="questions">{buttons}</div>
<div><div class="card" id="answer" aria-live="polite">Pick a question.</div></div>
</div>
<h2>How it works</h2>
<div class="flow"><span>PDF</span>→<span>PyMuPDF with page numbers</span>→<span>Overlapping chunks</span>→<span>Embeddings</span>→<span>NumPy cosine search</span>→<span>Ollama</span>→<span>Citation check</span></div>
<h2>Measured results</h2>
<p class="muted">{summary["questions"]} questions, model {escape(report["config"]["llm_model"])}, run {report["run_at"][:10]}. Correctness is an automatic keyword check. The questions were drafted by an AI assistant and have not yet been verified by a person.</p>
<div class="grid">{cards}</div>
<p><img src="categories.png" alt="Correct outcome by question type"></p>
<p>Of {len(rows)} questions, {len(failed)} failed: {refused_wrongly} answerable questions were refused, {wrong} were answered wrongly or incompletely, and {invented} unanswerable questions got an answer.</p>
<h2>Run it yourself</h2>
<p>Install Python 3.13 and Ollama, download the repository, then double-click <b>SpaceRAG.bat</b>.</p>
<h2>Documents used</h2>
<ul>{documents}</ul>
<p class="muted">Documents belong to their publishers. This project is not affiliated with or endorsed by NASA or ISRO.</p>
</main>
<script type="application/json" id="data">{payload}</script>
<script>{SCRIPT}</script>
</body>
</html>
"""
    (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")
    (ROOT / "docs" / ".nojekyll").write_text("", encoding="utf-8")
    print(f"site written with {len(items)} recorded answers")


if __name__ == "__main__":
    main()
