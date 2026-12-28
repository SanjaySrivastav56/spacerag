import re
from collections import Counter

REPLACEMENTS = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\u00ad": "",
    "\u00a0": " ",
    "\u200b": "",
}
EDGE_LINES = 3


def _signature(line):
    return re.sub(r"\d+", "#", line.strip().lower())


def repeated_edges(pages):
    if len(pages) < 4:
        return set()
    counts = Counter()
    for text in pages:
        lines = [line for line in text.splitlines() if line.strip()]
        counts.update({_signature(line) for line in lines[:EDGE_LINES] + lines[-EDGE_LINES:]})
    return {signature for signature, count in counts.items() if count > len(pages) / 2}


def clean_page(text, repeated=frozenset()):
    for source, target in REPLACEMENTS.items():
        text = text.replace(source, target)
    text = re.sub(r"[\x00-\x08\x0b-\x1f]", " ", text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    kept = [
        line
        for index, line in enumerate(lines)
        if not ((index < EDGE_LINES or index >= len(lines) - EDGE_LINES) and _signature(line) in repeated)
    ]
    joined = "\n".join(kept)
    joined = re.sub(r"(?<=[a-z])-\n(?=[a-z])", "", joined)
    joined = re.sub(r"\.{4,}", " ", joined)
    return re.sub(r"\s+", " ", joined).strip()


def clean_pages(pages):
    repeated = repeated_edges([page.text for page in pages])
    return [(page.number, clean_page(page.text, repeated)) for page in pages]
