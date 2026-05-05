import chromadb
from chromadb.utils import embedding_functions
from typing import Any
from app.config.settings import EMBEDDING_MODEL, CHROMA_COLLECTION_NAME

# 🔥 GLOBAL SINGLETON (important)
_embedding_function = None


def get_embedding_function():
    global _embedding_function

    if _embedding_function is None:
        _embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=EMBEDDING_MODEL,
            trust_remote_code=False
        )

    return _embedding_function


class ChromaClient:
    def __init__(self):
        # ✅ Use singleton instead of creating every time
        self.embedding_function = get_embedding_function()

        # Create client
        self.client = chromadb.PersistentClient(path="./chroma_db")

        # Collection
        self.collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME,
            embedding_function=self.embedding_function  # type: ignore
        )

    def get_collection(self):
        return self.collection