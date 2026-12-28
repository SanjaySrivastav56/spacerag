import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from spacerag.config import Settings
from spacerag.embeddings import Embedder
from spacerag.store import DuplicateDocument, Library


def build(settings=None):
    settings = settings or Settings()
    library = Library(settings, Embedder(settings.embedding_model, settings.query_prefix))
    manifest = json.loads((Path(settings.data_dir) / "sources.json").read_text(encoding="utf-8"))
    for entry in manifest:
        metadata = {key: entry.get(key) for key in ("title", "agency", "mission", "url", "page", "published")}
        try:
            document_id = library.add(settings.corpus_dir / entry["file"], metadata)
            document = library.documents[document_id]
            print(f"ok    {entry['file']}: {document['pages']} pages, {document['chunks']} chunks")
        except DuplicateDocument:
            print(f"skip  {entry['file']}: already indexed")
        except Exception as error:
            print(f"FAIL  {entry['file']}: {error}")
    guide = Path(settings.data_dir) / "guide" / "About_SpaceRAG.pdf"
    if guide.exists():
        try:
            library.add(guide, {"title": "About SpaceRAG (project guide)", "agency": "Other"})
            print("ok    project guide")
        except DuplicateDocument:
            print("skip  project guide: already indexed")
    print(f"{len(library.documents)} documents, {len(library.chunks)} chunks")


if __name__ == "__main__":
    build()
