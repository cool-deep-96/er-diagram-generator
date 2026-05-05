from app.knowledge.retriever import KnowledgeRetriever


class TokenClassifier:
    def __init__(self):
        self.retriever = KnowledgeRetriever()

        # 🔹 Rule-based hints (lightweight, not hardcoding logic)
        self.cardinality_keywords = {"many", "multiple", "several", "few", "one", "single"}
        self.relationship_keywords = {
            "enroll", "register", "assign", "contain", "include", "teach", "place"
            "has", "have", "submit", "create", "update", "evaluate", "delete"
        }

    # -----------------------------
    # 🔹 RAG-based inference
    # -----------------------------
    def infer_type_from_knowledge(self, token: str):
        results = self.retriever.query(token)

        scores = {
            "ENTITY": 0,
            "RELATIONSHIP": 0,
            "CARDINALITY": 0
        }

        for r in results:
            text = r["text"].lower()
            meta_type = r.get("type", "").lower()

            # 🔹 Use metadata (strong signal)
            if meta_type == "entity":
                scores["ENTITY"] += 2
            if meta_type == "pattern" and "relationship" in text:
                scores["RELATIONSHIP"] += 1
            if meta_type == "cardinality":
                scores["CARDINALITY"] += 2

            # 🔹 fallback text signals
            if "entity" in text:
                scores["ENTITY"] += 1
            if "relationship" in text:
                scores["RELATIONSHIP"] += 1
            if "cardinality" in text:
                scores["CARDINALITY"] += 1

        best_type = max(scores, key=lambda k: scores[k])

        if scores[best_type] == 0:
            return "UNKNOWN"

        return best_type

    # -----------------------------
    # 🔹 Weight assignment
    # -----------------------------
    def assign_weight(self, token_type: str):
        weights = {
            "ENTITY": 0.9,
            "RELATIONSHIP": 1.0,
            "CARDINALITY": 0.8,
            "UNKNOWN": 0.5
        }
        return weights.get(token_type, 0.5)

    # -----------------------------
    # 🔹 Final classification (HYBRID)
    # -----------------------------
    def classify(self, value: str):
        value_lower = value.lower()

        # 🔥 Step 1: Rule boost (fast + reliable)
        if value_lower in self.cardinality_keywords:
            token_type = "CARDINALITY"

        elif value_lower in self.relationship_keywords:
            token_type = "RELATIONSHIP"

        else:
            # 🔥 Step 2: RAG-based inference
            token_type = self.infer_type_from_knowledge(value)

        # 🔥 Step 3: Assign weight
        weight = self.assign_weight(token_type)

        return {
            "value": value,
            "type": token_type,
            "weight": weight
        }