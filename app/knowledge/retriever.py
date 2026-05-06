from app.knowledge.chroma_client import ChromaClient


class KnowledgeRetriever:
    def __init__(self):
        self.client = ChromaClient()
        self.collection = self.client.get_collection()

    def query(self, text, top_k=3):
        results = self.collection.query(
            query_texts=[text],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        documents = results.get("documents")
        metadatas = results.get("metadatas")
        distances = results.get("distances")

        if not documents or not metadatas:
            return []

        documents = documents[0]
        metadatas = metadatas[0]
        distances = distances[0] if distances else [None] * len(documents)

        return [
            {
                "text": doc,
                "type": meta.get("type", "unknown"),
                "metadata": meta,
                "distance": distance,
                "confidence": self._distance_to_confidence(distance),
            }
            for doc, meta, distance in zip(documents, metadatas, distances)
        ]

    def _distance_to_confidence(self, distance):
        if distance is None:
            return 0.0
        return max(0.0, min(1.0, 1.0 / (1.0 + float(distance))))
