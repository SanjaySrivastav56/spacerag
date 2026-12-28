import json
import os
import re

import streamlit as st

from spacerag import theme
from spacerag.config import NOT_FOUND, ROOT, Settings
from spacerag.generation import ModelUnavailable
from spacerag.pdf import PdfError, render_page
from spacerag.pipeline import SpaceRag
from spacerag.store import DuplicateDocument

RESULTS = ROOT / "eval" / "results"
EXAMPLES = ROOT / "data" / "examples.json"
DEMO = os.environ.get("SPACERAG_DEMO") == "1"
METRICS = {
    "precision_at_k": "Precision@5",
    "recall_at_k": "Recall@5",
    "mrr": "MRR",
    "answer_correctness": "Answer correctness",
    "citation_accuracy": "Citation accuracy",
    "unsupported_answer_rate": "Unsupported answers",
    "correct_abstention_rate": "Correct abstention",
    "false_abstention_rate": "False abstention",
}

st.set_page_config(page_title="SpaceRAG", page_icon="🛰️", layout="wide")


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def plain(text):
    return re.sub(r"([\\`*_{}\[\]<>()#+\-!|$~:])", r"\\\1", text)


@st.cache_resource(show_spinner="Preparing mission control...")
def load_rag():
    settings = Settings()
    if DEMO and not (settings.index_dir / "index.npz").exists():
        from scripts.build_index import build
        from scripts.download_documents import main as download

        download()
        build(settings)
    return SpaceRag(settings)


def saved_report():
    path = RESULTS / "latest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def show_source(rag, hit, key):
    html(theme.source_card(hit))
    with st.expander("Read the evidence"):
        st.text(hit["text"])
        document = rag.library.documents.get(hit["doc"])
        if not document:
            return
        if document.get("page"):
            st.link_button("Open official source", document["page"])
        if st.toggle("Show the original page", key=key):
            try:
                st.image(render_page(rag.library.file_path(hit["doc"]), hit["page"]))
            except (OSError, PdfError) as error:
                st.warning(f"The page cannot be shown: {error}")


def show_result(rag, result):
    html(theme.trail(result))
    if result["found"]:
        html(theme.answer_card(result["answer"]))
        st.markdown("#### Where this comes from")
        columns = st.columns(min(2, len(result["citations"])))
        for number, citation in enumerate(result["citations"]):
            with columns[number % len(columns)]:
                show_source(rag, citation, f"cite-{number}")
    else:
        html(theme.refusal_card(NOT_FOUND, result["reason"]))
    if result["hits"] and st.toggle("See every passage the search considered", key="all-hits"):
        for number, hit in enumerate(result["hits"]):
            show_source(rag, hit, f"hit-{number}")


def answer_question(rag, question):
    st.session_state.pop("result", None)
    try:
        with st.status("Searching the mission archive...", expanded=False) as status:
            st.write("Finding the closest passages, then checking the answer against them.")
            st.session_state["result"] = rag.ask(question)
            status.update(label="Done", state="complete")
        st.session_state["asked"] = question
    except ModelUnavailable as error:
        st.error(str(error))


def example_picker():
    if not EXAMPLES.exists():
        return None
    examples = json.loads(EXAMPLES.read_text(encoding="utf-8"))
    st.markdown("#### Not sure what to ask? Pick one")
    chosen = None
    for tab, (topic, questions) in zip(st.tabs(list(examples)), examples.items()):
        with tab:
            columns = st.columns(2)
            for number, question in enumerate(questions):
                if columns[number % 2].button(question, key=f"ex-{topic}-{number}", use_container_width=True):
                    chosen = question
    return chosen


def demo_view(rag):
    st.info(
        "Public demo: search and source passages are live. Written answers are saved results from the local "
        "Ollama benchmark, because this host does not run Ollama."
    )
    report = saved_report()
    saved = {row["question"]: row for row in (report or {}).get("rows", [])}
    choice = st.selectbox("Saved benchmark question", list(saved), index=None)
    if choice:
        row = saved[choice]
        html(theme.answer_card(row["answer"]))
        for citation in row["citations"]:
            st.caption(f"{citation['file']} · page {citation['page']}")
    query = st.text_input("Or search the documents")
    if query:
        for number, hit in enumerate(rag.search(query)):
            show_source(rag, hit, f"demo-{number}")


def ask_tab(rag):
    if DEMO:
        demo_view(rag)
        return
    with st.form("ask", border=False):
        question = st.text_input(
            "Your question", placeholder="Ask about Mars, the Moon, the Sun, or this project", max_chars=500
        )
        submitted = st.form_submit_button("Launch search", type="primary")
    result_area = st.container()
    chosen = example_picker()
    with result_area:
        if submitted or chosen:
            answer_question(rag, chosen or question)
        if "result" in st.session_state:
            st.caption(f"You asked: {plain(st.session_state['asked'])}")
            show_result(rag, st.session_state["result"])


def library_tab(rag):
    library = rag.library
    if not DEMO:
        with st.form("upload", clear_on_submit=True):
            files = st.file_uploader("Add your own PDF reports", type="pdf", accept_multiple_files=True)
            agency = st.selectbox("Agency", ["NASA", "ISRO", "Other"], index=2)
            if st.form_submit_button("Add to library", type="primary") and files:
                for file in files:
                    try:
                        with st.spinner(f"Indexing {file.name}"):
                            library.add_upload(file.name, file.getvalue(), agency)
                        st.success(f"Added {plain(file.name)}")
                    except (PdfError, DuplicateDocument) as error:
                        st.error(f"{plain(file.name)}: {error}")
    agency_filter = st.radio("Show", ["All", "NASA", "ISRO", "Other"], horizontal=True)
    shown = [
        (key, value) for key, value in library.documents.items() if agency_filter in ("All", value["agency"])
    ]
    columns = st.columns(2)
    for number, (document_id, document) in enumerate(shown):
        with columns[number % 2]:
            note = f"{document['pages']} pages · {document['chunks']} passages"
            if document["unreadable_pages"]:
                note += f" · {document['unreadable_pages']} picture pages not readable"
            html(
                f'<div class="card">{theme.badge(document["agency"])}<br><b>{theme.escape(document["title"])}</b>'
                f'<div style="color:#8d99bd;font-size:.8rem">{note}</div></div>'
            )
            with st.expander("Manage"):
                if document.get("published"):
                    st.write(f"Published: {document['published']}")
                if document.get("page"):
                    st.link_button("Official source", document["page"])
                if DEMO:
                    continue
                left, right = st.columns(2)
                if left.button("Re-index", key=f"reindex-{document_id}"):
                    try:
                        with st.spinner("Re-indexing"):
                            library.reindex(document_id)
                        st.rerun()
                    except (OSError, PdfError) as error:
                        st.error(str(error))
                if right.button("Remove", key=f"remove-{document_id}"):
                    library.remove(document_id)
                    st.session_state.pop("result", None)
                    st.rerun()


def evaluation_tab():
    report = saved_report()
    if not report:
        st.info("No benchmark has been run yet. Run: python scripts/run_benchmark.py")
        return
    summary, config = report["summary"], report["config"]
    st.caption(
        f"Measured {report['run_at']} with {config['llm_model']} on {config['documents']} documents. "
        "Correctness is an automatic keyword check. The questions were drafted by an AI assistant and still "
        "need human verification."
    )
    columns = st.columns(4)
    for index, (key, name) in enumerate(METRICS.items()):
        value = summary[key]
        shown = "n/a" if value is None else f"{value:.0%}"
        columns[index % 4].markdown(
            f'<div class="card"><div class="label">{name}</div><div style="font-size:2rem">{shown}</div>'
            f'<div class="meter"><span style="width:{(value or 0) * 100:.0f}%;background:#8b5cf6"></span></div></div>',
            unsafe_allow_html=True,
        )
    for image in ("metrics.png", "categories.png"):
        if (RESULTS / image).exists():
            st.image(str(RESULTS / image))
    st.markdown("#### Every question")
    only_failed = st.checkbox("Show only failures")
    rows = [row for row in report["rows"] if not only_failed or not row["correct"] or row["unsupported"]]
    st.dataframe(
        [
            {key: row[key] for key in ("id", "category", "question", "correct", "abstained", "answer", "reason", "seconds")}
            for row in rows
        ],
        hide_index=True,
    )


def main():
    html(theme.CSS)
    try:
        rag = load_rag()
    except RuntimeError as error:
        st.error(str(error))
        return
    html(theme.hero(len(rag.library.documents), len(rag.library.chunks)))
    ask, library, evaluation = st.tabs(["🚀 Ask", "🗂️ Library", "📊 Scorecard"])
    with ask:
        ask_tab(rag)
    with library:
        library_tab(rag)
    with evaluation:
        evaluation_tab()


main()
