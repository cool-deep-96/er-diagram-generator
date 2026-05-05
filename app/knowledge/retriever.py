from app.knowledge.chroma_client import ChromaClient


class KnowledgeRetriever:
    def __init__(self):
        self.client = ChromaClient()
        self.collection = self.client.get_collection()

    def query(self, text, top_k=3):
        results = self.collection.query(
            query_texts=[text],
            n_results=top_k
        )

        documents = results.get("documents")
        metadatas = results.get("metadatas")

        # Safe handling
        if not documents or not metadatas:
            return []

        documents = documents[0]
        metadatas = metadatas[0]

        return [
            {
                "text": doc,
                "type": meta.get("type", "unknown")
            }
            for doc, meta in zip(documents, metadatas)
        ]