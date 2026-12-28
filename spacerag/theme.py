from html import escape

COLOURS = {"NASA": "#5aa9ff", "ISRO": "#ff9f43", "Other": "#b08cff"}

CSS = """
<style>
.stApp {
  background:
    radial-gradient(1px 1px at 20px 30px, #ffffffaa, transparent),
    radial-gradient(1px 1px at 90px 120px, #ffffff77, transparent),
    radial-gradient(1.5px 1.5px at 160px 60px, #ffffffcc, transparent),
    radial-gradient(1px 1px at 230px 190px, #ffffff66, transparent),
    radial-gradient(ellipse at 80% -10%, #2b1d5e 0%, transparent 55%),
    radial-gradient(ellipse at 0% 100%, #0b3a5b 0%, transparent 50%),
    #070b17;
  background-size: 260px 220px, 260px 220px, 260px 220px, 260px 220px, auto, auto, auto;
  color: #e8ecf8;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1120px; padding-top: 2.5rem; }
.hero { display: flex; justify-content: space-between; align-items: center; gap: 24px; padding: 28px 34px;
  border: 1px solid #ffffff1f; border-radius: 24px; background: linear-gradient(120deg, #141c3acc, #0c1226aa); }
.hero h1 { margin: 0; padding: 0; font-size: 2.8rem; letter-spacing: -1px;
  background: linear-gradient(90deg, #fff, #8fc7ff, #c3a6ff); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.hero p { margin: 8px 0 14px; color: #aab4d4; }
.pill { display: inline-block; margin: 0 8px 6px 0; padding: 4px 12px; border-radius: 99px; font-size: .8rem;
  border: 1px solid #ffffff26; background: #ffffff0d; }
.orbit { position: relative; width: 150px; height: 150px; flex: none; }
.planet { position: absolute; inset: 52px; border-radius: 50%; background: radial-gradient(circle at 32% 30%, #ffb27a, #b8432a 60%, #4a150f);
  box-shadow: 0 0 36px #ff7a4566; }
.ring { position: absolute; inset: 14px; border-radius: 50%; border: 1px dashed #ffffff40; animation: spin 14s linear infinite; }
.ring.outer { inset: 0; animation-duration: 26s; animation-direction: reverse; }
.ring::after { content: ""; position: absolute; top: -6px; left: 50%; width: 12px; height: 12px; border-radius: 50%;
  background: #8fc7ff; box-shadow: 0 0 12px #8fc7ff; }
.ring.outer::after { background: #ff9f43; box-shadow: 0 0 12px #ff9f43; width: 9px; height: 9px; }
@keyframes spin { to { transform: rotate(360deg); } }
@media (max-width: 700px) { .orbit { display: none; } .hero h1 { font-size: 2rem; } }
@media (prefers-reduced-motion: reduce) { .ring { animation: none; } }
.card { border: 1px solid #ffffff1f; border-radius: 18px; padding: 18px 22px; background: #111934cc; margin-bottom: 12px; }
.answer { border-color: #4ade8066; box-shadow: 0 0 40px #4ade801f; }
.answer .text { font-size: 1.35rem; line-height: 1.5; white-space: pre-line; }
.refused { border-color: #fbbf2466; }
.label { font-size: .72rem; letter-spacing: 2px; text-transform: uppercase; color: #8d99bd; margin-bottom: 6px; }
.badge { display: inline-block; padding: 2px 10px; border-radius: 99px; font-size: .74rem; font-weight: 700; color: #07101f; }
.meter { height: 6px; border-radius: 99px; background: #ffffff1a; margin-top: 10px; overflow: hidden; }
.meter span { display: block; height: 100%; border-radius: 99px; }
.trail { display: flex; flex-wrap: wrap; gap: 8px; margin: 4px 0 14px; }
.step { padding: 6px 14px; border-radius: 99px; font-size: .82rem; border: 1px solid #ffffff1f; background: #ffffff0a; }
.step.ok { border-color: #4ade8066; color: #a7f3c0; }
.step.stop { border-color: #fbbf2466; color: #fde68a; }
.stButton button { border-radius: 14px; border: 1px solid #ffffff2b; background: #131c3b; color: #e8ecf8; min-height: 48px; }
.stButton button:hover { border-color: #8fc7ff; color: #fff; transform: translateY(-1px); }
button[kind="primary"], button[kind="primaryFormSubmit"] { background: linear-gradient(90deg, #3b82f6, #8b5cf6) !important; border: 0 !important; color: #fff !important; }
</style>
"""


def hero(documents, passages):
    return (
        '<div class="hero"><div><h1>SpaceRAG</h1>'
        "<p>Your mission-research co-pilot. Ask a question and see the evidence behind the answer.</p>"
        f'<span class="pill">{documents} documents</span><span class="pill">{passages:,} passages</span>'
        '<span class="pill">Runs on this computer</span></div>'
        '<div class="orbit"><div class="ring outer"></div><div class="ring"></div><div class="planet"></div></div></div>'
    )


def badge(agency):
    colour = COLOURS.get(agency, COLOURS["Other"])
    return f'<span class="badge" style="background:{colour}">{escape(agency)}</span>'


def answer_card(answer):
    return f'<div class="card answer"><div class="label">Answer</div><div class="text">{escape(answer)}</div></div>'


def refusal_card(message, reason):
    return (
        f'<div class="card refused"><div class="label">No evidence</div><div>{escape(message)}</div>'
        f'<div style="color:#8d99bd;font-size:.85rem;margin-top:6px">Why: {escape(reason)}.</div></div>'
    )


def source_card(hit):
    colour = COLOURS.get(hit["agency"], COLOURS["Other"])
    width = max(0, min(100, round(hit["score"] * 100)))
    return (
        f'<div class="card">{badge(hit["agency"])} &nbsp;<b>{escape(hit["title"])}</b> · page {int(hit["page"])}'
        f'<div class="meter"><span style="width:{width}%;background:{colour}"></span></div>'
        f'<div style="color:#8d99bd;font-size:.78rem;margin-top:4px">match {width}%</div></div>'
    )


def trail(result):
    steps = [("ok", f"Top {len(result['hits'])} passages retrieved")]
    if result["found"]:
        steps += [("ok", "Evidence found"), ("ok", "Citations checked")]
    else:
        steps += [("stop", "Not enough evidence"), ("stop", "Refused to guess")]
    return '<div class="trail">' + "".join(f'<span class="step {kind}">{escape(text)}</span>' for kind, text in steps) + "</div>"
