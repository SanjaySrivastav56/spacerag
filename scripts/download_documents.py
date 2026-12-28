import datetime
import hashlib
import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "catalog.json"
CORPUS = ROOT / "data" / "corpus"
MANIFEST = ROOT / "data" / "sources.json"
HEADERS = {"User-Agent": "SpaceRAG-research/1.0"}
NTRS = "https://ntrs.nasa.gov"
MAX_BYTES = 80 * 1024 * 1024


def ntrs_entry(entry):
    record = requests.get(f"{NTRS}/api/citations/{entry['ntrs']}", headers=HEADERS, timeout=90).json()
    link = next(d["links"]["pdf"] for d in record["downloads"] if d.get("links", {}).get("pdf"))
    publications = record.get("publications") or [{}]
    meetings = record.get("meetings") or [{}]
    published = publications[0].get("publicationDate") or meetings[0].get("startDate") or record.get("distributionDate")
    return {
        **entry,
        "title": record["title"].strip(),
        "url": NTRS + link,
        "page": f"{NTRS}/citations/{entry['ntrs']}",
        "published": (published or "")[:10] or None,
        "rights": record.get("copyright", {}).get("determinationType"),
    }


def download(url):
    response = requests.get(url, headers=HEADERS, timeout=180, stream=True)
    response.raise_for_status()
    content = bytearray()
    for block in response.iter_content(65536):
        content.extend(block)
        if len(content) > MAX_BYTES:
            raise ValueError("file exceeds size limit")
    if not content.startswith(b"%PDF"):
        raise ValueError("response is not a PDF")
    return bytes(content)


def main():
    CORPUS.mkdir(parents=True, exist_ok=True)
    previous = {}
    if MANIFEST.exists():
        previous = {e["file"]: e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))}
    manifest, failures = [], []
    for entry in json.loads(CATALOG.read_text(encoding="utf-8")):
        target = CORPUS / entry["file"]
        try:
            if target.exists() and entry["file"] in previous:
                manifest.append(previous[entry["file"]])
                continue
            item = ntrs_entry(entry) if "ntrs" in entry else {**entry, "published": None, "rights": None}
            content = download(item["url"])
            target.write_bytes(content)
            item["sha256"] = hashlib.sha256(content).hexdigest()
            item["bytes"] = len(content)
            item["retrieved"] = datetime.date.today().isoformat()
            manifest.append(item)
            print(f"ok    {entry['file']}  {len(content) / 1e6:.1f} MB")
        except Exception as error:
            failures.append(entry["file"])
            print(f"FAIL  {entry['file']}  {error}")
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{len(manifest)} documents available, {len(failures)} failed")


if __name__ == "__main__":
    main()
