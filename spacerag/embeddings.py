import numpy as np


class Embedder:
    def __init__(self, model_name, query_prefix=""):
        self.model_name = model_name
        self.query_prefix = query_prefix
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            try:
                self._model = SentenceTransformer(self.model_name, local_files_only=True)
            except Exception:
                self._model = SentenceTransformer(self.model_name)
        return self._model

    def documents(self, texts):
        vectors = self.model.encode(list(texts), batch_size=16, normalize_embeddings=True, show_progress_bar=False)
        return np.asarray(vectors, dtype=np.float32)

    def query(self, text):
        return self.documents([self.query_prefix + text])[0]
