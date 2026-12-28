import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOT_FOUND = "Information not found in the uploaded documents."


@dataclass
class Settings:
    data_dir: Path = field(default_factory=lambda: Path(os.environ.get("SPACERAG_DATA", ROOT / "data")))
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    query_prefix: str = "Represent this sentence for searching relevant passages: "
    llm_model: str = field(default_factory=lambda: os.environ.get("SPACERAG_MODEL", "qwen2.5:1.5b"))
    ollama_url: str = field(default_factory=lambda: os.environ.get("SPACERAG_OLLAMA_URL", "http://127.0.0.1:11434"))
    chunk_words: int = 180
    min_chunk_words: int = 60
    overlap_words: int = 40
    top_k: int = 5
    min_similarity: float = 0.71
    min_support: float = 0.6
    context_tokens: int = 4096
    answer_tokens: int = 300
    max_upload_bytes: int = 80 * 1024 * 1024

    @property
    def index_dir(self):
        return Path(self.data_dir) / "index"

    @property
    def corpus_dir(self):
        return Path(self.data_dir) / "corpus"

    @property
    def upload_dir(self):
        return Path(self.data_dir) / "uploads"
