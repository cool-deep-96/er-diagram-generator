import hashlib
import math
import os

import chromadb
from chromadb.utils import embedding_functions

from app.config.settings import CHROMA_COLLECTION_NAME, EMBEDDING_MODEL

_embedding_function = None


class HashEmbeddingFunction:
    def __init__(self, dimensions=384):
        self.dimensions = dimensions

    def __call__(self, input):
        return [self._embed(text) for text in input]

    def name(self):
        return "hash-embedding"

    def embed_documents(self, input):
        return self(input)

    def embed_query(self, input):
        return self(input)

    def _embed(self, text):
        vector = [0.0] * self.dimensions
        tokens = text.lower().replace(".", " ").replace(",", " ").split()

        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimensions
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign

        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


def get_embedding_function():
    global _embedding_function

    if _embedding_function is not None:
        return _embedding_function

    use_sentence_transformer = os.getenv("USE_SENTENCE_TRANSFORMER_EMBEDDINGS", "0") == "1"
    if not use_sentence_transformer:
        _embedding_function = HashEmbeddingFunction()
        return _embedding_function

    try:
        _embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=EMBEDDING_MODEL,
            trust_remote_code=False,
        )
    except Exception:
        _embedding_function = HashEmbeddingFunction()

    return _embedding_function


class ChromaClient:
    def __init__(self):
        self.embedding_function = get_embedding_function()
        try:
            self.client = chromadb.PersistentClient(path="./chroma_db")
        except Exception:
            self.client = chromadb.EphemeralClient()
        self.collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME,
            embedding_function=self.embedding_function,
        )

    def get_collection(self):
        return self.collection
