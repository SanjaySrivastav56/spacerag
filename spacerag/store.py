import hashlib
import json
import os
import re
from pathlib import Path

import numpy as np

from .chunking import chunk_text
from .pdf import PdfError, extract_pages
from .preprocess import clean_pages


class DuplicateDocument(ValueError):
    pass


def safe_name(name):
    stem = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(name.replace("\\", "/")).name).strip("._")
    stem = stem[:80] or "document"
    return stem if stem.lower().endswith(".pdf") else stem + ".pdf"


class Library:
    def __init__(self, settings, embedder):
        self.settings = settings
        self.embedder = embedder
        self.documents = {}
        self.chunks = []
        self.vectors = np.zeros((0, 0), dtype=np.float32)
        self.load()

    @property
    def path(self):
        return self.settings.index_dir / "index.npz"

    def load(self):
        if not self.path.exists():
            return
        try:
            with np.load(self.path, allow_pickle=False) as saved:
                meta = json.loads(str(saved["meta"]))
                vectors = saved["vectors"]
            if len(meta["chunks"]) != len(vectors):
                raise ValueError("mismatch")
        except Exception as error:
            raise RuntimeError(f"The index at {self.path} is damaged. Delete it and rebuild the index.") from error
        self.documents, self.chunks, self.vectors = meta["documents"], meta["chunks"], vectors

    def save(self):
        self.settings.index_dir.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp.npz")
        meta = json.dumps({"documents": self.documents, "chunks": self.chunks})
        np.savez_compressed(temporary, meta=np.array(meta), vectors=self.vectors)
        os.replace(temporary, self.path)

    def _relative(self, path):
        return Path(path).resolve().relative_to(Path(self.settings.data_dir).resolve()).as_posix()

    def file_path(self, document_id):
        return Path(self.settings.data_dir) / self.documents[document_id]["path"]

    def _build(self, data, title):
        pages = extract_pages(data)
        records = []
        for number, text in clean_pages(pages):
            pieces = chunk_text(
                text,
                self.settings.chunk_words,
                self.settings.min_chunk_words,
                self.settings.overlap_words,
                self.embedder.documents,
            )
            records.extend({"page": number, "text": piece} for piece in pieces if len(piece.split()) >= 8)
        if not records:
            raise PdfError("The PDF has too little readable text to index.")
        vectors = self.embedder.documents([f"{title}. {record['text']}" for record in records])
        unreadable = sum(1 for page in pages if len(page.text.split()) < 8)
        return records, vectors, len(pages), unreadable

    def _append(self, document_id, records, vectors):
        for position, record in enumerate(records):
            self.chunks.append({"id": f"{document_id}-{position}", "doc": document_id, **record})
        self.vectors = vectors if len(self.vectors) == 0 else np.vstack([self.vectors, vectors])

    def _drop_chunks(self, document_id):
        keep = [index for index, chunk in enumerate(self.chunks) if chunk["doc"] != document_id]
        self.chunks = [self.chunks[index] for index in keep]
        self.vectors = self.vectors[keep] if keep else np.zeros((0, 0), dtype=np.float32)

    def add(self, path, metadata=None, save=True):
        path = Path(path)
        data = path.read_bytes()
        document_id = hashlib.sha256(data).hexdigest()[:16]
        if document_id in self.documents:
            raise DuplicateDocument(f"Already indexed as {self.documents[document_id]['title']}.")
        metadata = dict(metadata or {})
        title = metadata.pop("title", None) or path.stem.replace("_", " ")
        records, vectors, page_count, unreadable = self._build(data, title)
        self._append(document_id, records, vectors)
        self.documents[document_id] = {
            "title": title,
            "agency": metadata.pop("agency", "Other"),
            "path": self._relative(path),
            "pages": page_count,
            "unreadable_pages": unreadable,
            "chunks": len(records),
            **metadata,
        }
        if save:
            self.save()
        return document_id

    def add_upload(self, name, data, agency="Other"):
        if len(data) > self.settings.max_upload_bytes:
            raise PdfError("The file is larger than the upload limit.")
        digest = hashlib.sha256(data).hexdigest()[:16]
        if digest in self.documents:
            raise DuplicateDocument(f"Already indexed as {self.documents[digest]['title']}.")
        self.settings.upload_dir.mkdir(parents=True, exist_ok=True)
        target = self.settings.upload_dir / f"{digest}_{safe_name(name)}"
        target.write_bytes(data)
        try:
            return self.add(target, {"title": Path(safe_name(name)).stem.replace("_", " "), "agency": agency, "uploaded": True})
        except Exception:
            target.unlink(missing_ok=True)
            raise

    def remove(self, document_id):
        document = self.documents.pop(document_id)
        self._drop_chunks(document_id)
        if document.get("uploaded"):
            (Path(self.settings.data_dir) / document["path"]).unlink(missing_ok=True)
        self.save()

    def reindex(self, document_id):
        document = self.documents[document_id]
        data = self.file_path(document_id).read_bytes()
        records, vectors, page_count, unreadable = self._build(data, document["title"])
        self._drop_chunks(document_id)
        self._append(document_id, records, vectors)
        document.update(pages=page_count, unreadable_pages=unreadable, chunks=len(records))
        self.save()
