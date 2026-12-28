import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/SanjaySrivastav56/spacerag"
FEATURED = [
    "isro_mom_illustrated_book.pdf",
    "isro_chandrayaan3_brochure.pdf",
    "nasa_ingenuity_performance.pdf",
    "nasa_lro_overview.pdf",
    "isro_aditya_l1_booklet.pdf",
    "isro_pslv_c58_xposat.pdf",
    "nasa_insight_edl.pdf",
    "nasa_maven_trajectory.pdf",
    "nasa_lcross_operations.pdf",
]

STYLE = """
*{box-sizing:border-box}
body{margin:0;font:16px/1.6 "Source Sans Pro",system-ui,Segoe UI,sans-serif;color:#e8ecf8;background-color:#070b17;
background-image:radial-gradient(1px 1px at 20px 30px,#ffffffaa,transparent),radial-gradient(1px 1px at 90px 120px,#ffffff77,transparent),
radial-gradient(1.5px 1.5px at 160px 60px,#ffffffcc,transparent),radial-gradient(1px 1px at 230px 190px,#ffffff66,transparent),
radial-gradient(ellipse at 80% -10%,#2b1d5e,transparent 55%),radial-gradient(ellipse at 0 100%,#0b3a5b,transparent 50%);
background-size:260px 220px,260px 220px,260px 220px,260px 220px,auto,auto;background-attachment:fixed}
main{max-width:1120px;margin:auto;padding:32px 20px}
a{color:#8fc7ff}
h2{margin:48px 0 14px}
.hero{display:flex;justify-content:space-between;align-items:center;gap:24px;padding:28px 34px;border:1px solid #ffffff1f;border-radius:24px;
background:linear-gradient(120deg,#141c3acc,#0c1226aa)}
.hero h1{margin:0;font-size:2.8rem;line-height:1.2;letter-spacing:-1px;background:linear-gradient(90deg,#fff,#8fc7ff,#c3a6ff);
-webkit-background-clip:text;color:transparent;width:max-content}
.hero p{margin:8px 0 14px;color:#aab4d4}
.pill{display:inline-block;margin:0 8px 6px 0;padding:4px 12px;border-radius:99px;font-size:.8rem;border:1px solid #ffffff26;background:#ffffff0d}
.orbit{position:relative;width:150px;height:150px;flex:none}
.planet{position:absolute;inset:52px;border-radius:50%;background:radial-gradient(circle at 32% 30%,#ffb27a,#b8432a 60%,#4a150f);box-shadow:0 0 36px #ff7a4566}
.ring{position:absolute;inset:14px;border-radius:50%;border:1px dashed #ffffff40;animation:spin 14s linear infinite}
.ring.outer{inset:0;animation-duration:26s;animation-direction:reverse}
.ring::after{content:"";position:absolute;top:-6px;left:50%;width:12px;height:12px;border-radius:50%;background:#8fc7ff;box-shadow:0 0 12px #8fc7ff}
.ring.outer::after{background:#ff9f43;box-shadow:0 0 12px #ff9f43;width:9px;height:9px}
@keyframes spin{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.ring{animation:none}}
.button{display:inline-block;padding:11px 18px;border-radius:14px;border:1px solid #ffffff2b;margin:14px 8px 0 0;text-decoration:none;color:#fff;background:#131c3b}
.button.main{background:linear-gradient(90deg,#3b82f6,#8b5cf6);border-color:transparent}
.muted{color:#9aa6c8}
.tabs{display:flex;flex-wrap:wrap;gap:4px 18px;border-bottom:1px solid #ffffff1f;margin-bottom:18px}
.tabs button{background:none;border:0;border-bottom:2px solid transparent;color:inherit;font:inherit;padding:8px 0;cursor:pointer}
.tabs button[aria-selected=true]{color:#a78bfa;border-bottom-color:#8b5cf6}
.columns{display:grid;grid-template-columns:1fr 1fr;gap:0 18px;align-items:start}
.columns[hidden]{display:none}
.q{display:block;width:100%;margin-bottom:16px;padding:13px 18px;border:1px solid #ffffff2b;border-radius:14px;background:#131c3b;color:inherit;font:inherit;cursor:pointer}
.q:hover{border-color:#8fc7ff}
.ask label{display:block;margin-bottom:6px}
.ask input{width:100%;padding:13px 16px;border-radius:10px;border:1px solid #ffffff2b;background:#131c3b;color:inherit;font:inherit}
.ask input:focus{outline:none;border-color:#8b5cf6}
.ask button{margin-top:12px;padding:11px 18px;border:0;border-radius:14px;background:linear-gradient(90deg,#3b82f6,#8b5cf6);color:#fff;font:inherit;cursor:pointer}
.ask button{transition:transform .15s,filter .15s}
.ask button.pressed{transform:scale(.94);filter:brightness(1.45)}
#result:empty{display:none}
#result{margin-top:16px;border:1px solid #4ade8066;border-radius:18px;background:#111934cc;padding:16px 20px;overflow-wrap:anywhere}
#result p{margin:6px 0 8px;white-space:pre-line}
#result a,#result .reply span{display:block;font-size:.9rem}
#result .reply{margin:0;border:0;padding:0}
#result .suggestion{display:block;width:100%;text-align:left;margin-top:8px;padding:10px 14px;border-radius:12px;border:1px solid #ffffff2b;background:#131c3b;color:inherit;font:inherit;cursor:pointer}
.flow{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.flow span{padding:8px 14px;border-radius:99px;border:1px solid #ffffff1f;background:#ffffff0a}
@media (max-width:700px){.columns{grid-template-columns:1fr}.hero{flex-direction:column-reverse;align-items:flex-start;padding:22px}
.orbit{align-self:center}.hero h1{font-size:2.2rem}}
"""

SCRIPT = """
const saved = [...document.querySelectorAll(".q")].map(button => ({
  button,
  question: button.textContent,
  reply: button.nextElementSibling.content.querySelector(".reply")
}));
const form = document.getElementById("ask");
const input = document.getElementById("question");
const result = document.getElementById("result");
const ignored = new Set("a an and are at be by did do does for from how i in is it its many much of on or s tell me the there this to was were what when where which who why with will was about please".split(" "));
const words = text => new Set((text.toLowerCase().match(/[a-z0-9]+/g) || []).filter(word => !ignored.has(word)));
function add(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  result.appendChild(node);
  return node;
}
let timer;
function search(work) {
  clearTimeout(timer);
  result.textContent = "";
  add("span", "Searching the saved answers...");
  timer = setTimeout(() => { result.textContent = ""; work(); }, 900);
}
function show(item) {
  add("strong", item.question);
  result.appendChild(item.reply.cloneNode(true));
}
const launch = form.querySelector("button");
function ask(item) {
  clearTimeout(timer);
  result.textContent = "";
  input.value = "";
  document.getElementById("try").scrollIntoView({behavior: "smooth"});
  let length = 0;
  const type = () => {
    length += 2;
    input.value = item.question.slice(0, length);
    if (length < item.question.length) { timer = setTimeout(type, 25); return; }
    timer = setTimeout(() => {
      launch.classList.add("pressed");
      setTimeout(() => launch.classList.remove("pressed"), 350);
      form.requestSubmit();
    }, 400);
  };
  timer = setTimeout(type, 500);
}saved.forEach(item => item.button.addEventListener("click", () => ask(item)));
form.addEventListener("submit", event => {
  event.preventDefault();
  const typed = words(input.value);
  clearTimeout(timer);
  result.textContent = "";
  if (!typed.size) { add("span", "Type a question, or pick one below."); return; }
  search(() => answer(typed));
});
function answer(typed) {
  const ranked = saved.map(item => {
    const own = words(item.question);
    const shared = [...typed].filter(word => own.has(word)).length;
    return {item, shared, inside: shared === typed.size, cover: shared / own.size};
  }).sort((a, b) => b.cover - a.cover || b.shared - a.shared);
  const match = ranked.find(entry => entry.inside && entry.cover >= 0.6);
  if (match) { show(match.item); return; }
  add("strong", "No saved answer for that question.");
  add("p", "This website only holds saved answers. The app on a computer can answer new questions.");
  const close = ranked.filter(entry => entry.shared).slice(0, 3);
  if (close.length) add("span", "Did you mean:");
  close.forEach(entry => {
    const button = add("button", entry.item.question);
    button.type = "button";
    button.className = "suggestion";
    button.addEventListener("click", () => ask(entry.item));
  });
}
const tabs = document.querySelectorAll(".tabs button");
tabs.forEach(tab => tab.addEventListener("click", () => {
  tabs.forEach(other => other.setAttribute("aria-selected", other === tab));
  document.querySelectorAll(".columns").forEach(panel => panel.hidden = panel.id !== tab.getAttribute("aria-controls"));
}));
"""


def source_links(text, pages):
    lines = []
    for part in dict.fromkeys(text.split("; ")):
        title = re.sub(r", page \d+$", "", part)
        if title in pages:
            lines.append(f'<a href="{escape(pages[title])}">{escape(part)}</a>')
        else:
            lines.append(f"<span>{escape(part)}</span>")
    return "".join(lines)


def question_card(item, pages):
    answer = item["answer"].replace(" | ", "\n")
    return (
        f'<button type="button" class="q">{escape(item["question"])}</button>'
        f'<template><div class="reply"><p>{escape(answer)}</p>{source_links(item["source"], pages)}</div></template>'
    )


def main():
    sheet = json.loads((ROOT / "data" / "question_sheet.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
    pages = {entry["title"]: entry["page"] for entry in manifest}
    by_file = {entry["file"]: entry for entry in manifest}
    tabs, panels = "", ""
    for number, (name, items) in enumerate(sheet.items()):
        selected = "true" if number == 0 else "false"
        tabs += f'<button role="tab" aria-selected="{selected}" aria-controls="group{number}">{escape(name)}</button>'
        columns = "".join(
            "<div>" + "".join(question_card(item, pages) for item in items[side::2]) + "</div>" for side in (0, 1)
        )
        hidden = "" if number == 0 else " hidden"
        panels += f'<div class="columns" role="tabpanel" id="group{number}"{hidden}>{columns}</div>'
    options = "".join(f'<option value="{escape(item["question"])}">' for items in sheet.values() for item in items)
    documents = "".join(
        f'<li><a href="{escape(by_file[f]["page"])}">{escape(by_file[f]["title"])}</a> '
        f'<span class="muted">({by_file[f]["agency"]})</span></li>'
        for f in FEATURED
    )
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
<div class="hero"><div><h1>SpaceRAG</h1>
<p>Your mission-research co-pilot. Ask a question and see the evidence behind the answer.</p>
<span class="pill">19 documents</span><span class="pill">1,345 passages</span><span class="pill">NASA and ISRO</span><br>
<a class="button main" href="#try">Pick a question</a><a class="button" href="{REPO}">Source code</a><a class="button" href="{REPO}#readme">Setup guide</a></div>
<div class="orbit" aria-hidden="true"><div class="ring outer"></div><div class="ring"></div><div class="planet"></div></div></div>
<h2 id="try">Pick a question</h2>
<form class="ask" id="ask">
<label for="question">Your question</label>
<input id="question" list="saved" autocomplete="off" placeholder="Type a question, or choose a frequently asked one">
<datalist id="saved">{options}</datalist>
<button type="submit">Launch search</button>
</form>
<div id="result" aria-live="polite"></div>
<h2>Not sure what to ask? Pick one</h2>
<p class="muted">These are saved answers from the app.</p>
<div class="tabs" role="tablist">{tabs}</div>
{panels}
<h2>How it works</h2>
<div class="flow"><span>PDF</span>→<span>PyMuPDF with page numbers</span>→<span>Overlapping chunks</span>→<span>Embeddings</span>→<span>NumPy cosine search</span>→<span>Ollama</span>→<span>Citation check</span></div>
<h2>Documents used</h2>
<ul>{documents}</ul>
<p class="muted">Documents belong to their publishers. This project is not affiliated with or endorsed by NASA or ISRO.</p>
</main>
<script>{SCRIPT}</script>
</body>
</html>
"""
    (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")
    (ROOT / "docs" / ".nojekyll").write_text("", encoding="utf-8")
    print(f"site written with {sum(len(items) for items in sheet.values())} saved answers")


if __name__ == "__main__":
    main()
