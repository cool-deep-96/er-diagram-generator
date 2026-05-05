import json
from app.config.settings import DATA_PATH
from app.knowledge.chroma_client import ChromaClient


class KnowledgeLoader:
    def __init__(self):
        self.client = ChromaClient()
        self.collection = self.client.get_collection()

    def load_knowledge(self):
        
        existing = self.collection.count()

        if existing > 0:
            print("Knowledge already loaded. Skipping...")
            return
        
        with open(DATA_PATH, "r") as f:
            data = json.load(f)

        documents = []
        metadatas = []
        ids = []

        for i, item in enumerate(data):
            documents.append(item["text"])
            metadatas.append({"type": item["type"]})
            ids.append(f"doc_{i}")

        # Add to ChromaDB
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )

        print("Knowledge base loaded into ChromaDB.")