import json

from app.config.settings import DATA_PATH
from app.knowledge.chroma_client import ChromaClient


class KnowledgeLoader:
    def __init__(self):
        self.client = ChromaClient()
        self.collection = self.client.get_collection()

    def load_knowledge(self):
        with open(DATA_PATH, "r") as f:
            data = json.load(f)

        documents = []
        metadatas = []
        ids = []

        for i, item in enumerate(data):
            documents.append(item["text"])
            metadatas.append({
                "type": item.get("type", "unknown"),
                "domain": item.get("domain", "general"),
                "pattern": item.get("pattern", ""),
                "confidence_hint": float(item.get("confidence_hint", 0.7)),
            })
            ids.append(f"doc_{i}")

        self.collection.upsert(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
        )

        print("Knowledge base loaded into ChromaDB.")
