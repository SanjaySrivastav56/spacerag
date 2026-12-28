# 8. Frontend deep dive

[Contents](README.md) · Previous: [AI/ML](07-ai-ml.md) · Next: [Security](09-security-reliability.md)

There are two frontends.

## Part A: the Streamlit app (`app.py`)

Streamlit reruns the script from top to bottom after each action.

| Function | Lines | Job |
|---|---|---|
| `html`, `plain` | 31-36 | show raw HTML; escape Markdown characters |
| `load_rag` | 39-48 | build the RAG once and cache it |
| `show_source` | 56-69 | source card, evidence text, official link, page image |
| `show_result` | 72-85 | steps, answer or refusal, sources, all passages |
| `answer_question` | 88-97 | run the search with a progress box |
| `example_picker` | 100-112 | example questions in tabs, two columns |
| `demo_view` | 115-132 | hosted demo: saved answers and live search, no Ollama |
| `ask_tab` | 134-150 | the question form |
| `library_tab` | 153-199 | upload, filter, re-index, remove |
| `evaluation_tab` | 202-234 | Scorecard: metric cards, charts, table |
| `main` | 237-254 | CSS, header, three tabs |

**State:** `st.session_state["result"]` and `["asked"]` (lines 89-95) keep the last answer across reruns, so opening a toggle does not call the model again.

**Forms:** `st.form` (138, 156) waits for the button before rerunning.

**Routing:** none. Tabs only (245).

**API integration:** direct Python calls; no HTTP between UI and logic.

**Styling:** `theme.CSS` (`theme.py:5-55`) and `.streamlit/config.toml:11-16`. Below 700 px the orbit is hidden in the app (`theme.py:37`). Reduced-motion settings stop the animation (`theme.py:38`).

## Part B: the website (`scripts/make_site.py` → `docs/index.html`)

Edit the script, never the generated HTML.

| Part | Lines |
|---|---|
| `FEATURED`: nine documents listed | 8-18 |
| `STYLE` | 20-70 |
| `SCRIPT` | 72-151 |
| `source_links` | 154-162 |
| `question_card`: button plus hidden `<template>` | 165-170 |
| `main`: build the page | 173-233 |

**Matching a typed question** (`make_site.py:81-82`, `127-145`): remove common words; a saved question matches only if it contains **all** typed words and they cover at least 60% of it. Otherwise it shows up to three "Did you mean" buttons. This strictness avoids showing an answer to a different question.

**State:** one `timer` variable cancels an earlier animation or search.

**Responsive:** below 700 px, one column and the planet sits above the title (68-69). The website keeps the orbit on phones; the app hides it.

**Accessibility:** a `<label>` for the input (211), `aria-live` on the result (216), tab roles with `aria-selected` (181), `aria-hidden` on decoration (208), real `<button>` elements. **Gaps:** tabs have no arrow-key support; the typing animation ignores reduced-motion settings; the focus outline on the input is replaced by a border colour only (56).

**Performance:** one HTML file with inline CSS and JS, no frameworks, no external requests.

**Data that can go stale:** saved answers come from `data/question_sheet.json`; the counts "19 documents" and "1,345 passages" are typed by hand (206).

After editing:

```powershell
python scripts\make_site.py
```
