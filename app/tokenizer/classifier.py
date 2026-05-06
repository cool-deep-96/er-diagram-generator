from app.knowledge.retriever import KnowledgeRetriever
from app.tokenizer.weight_assigner import WeightAssigner


class TokenClassifier:
    def __init__(self):
        self.retriever = KnowledgeRetriever()
        self.weight_assigner = WeightAssigner()

        self.cardinality_keywords = {"many", "multiple", "several", "few", "one", "single", "each", "every"}
        self.relationship_keywords = {
            "enroll", "register", "assign", "contain", "include", "teach", "place",
            "has", "have", "submit", "create", "update", "evaluate", "delete",
            "belong", "own", "manage", "treat", "book", "write", "store", "make",
            "like", "work", "buy", "sell", "track", "review", "approve", "generate",
        }

    def infer_type_from_knowledge(self, token: str):
        results = self.retriever.query(token)
        scores = {"ENTITY": 0.0, "RELATIONSHIP": 0.0, "CARDINALITY": 0.0, "ATTRIBUTE": 0.0}

        for result in results:
            text = result["text"].lower()
            meta_type = result.get("type", "").lower()
            confidence = float(result.get("confidence", 0.0))

            if meta_type == "entity":
                scores["ENTITY"] += 2.0 * confidence
            if meta_type == "relationship":
                scores["RELATIONSHIP"] += 2.0 * confidence
            if meta_type == "cardinality":
                scores["CARDINALITY"] += 2.0 * confidence
            if meta_type == "attribute":
                scores["ATTRIBUTE"] += 2.0 * confidence
            if meta_type == "pattern" and "relationship" in text:
                scores["RELATIONSHIP"] += confidence

            if "entity" in text:
                scores["ENTITY"] += confidence
            if "relationship" in text:
                scores["RELATIONSHIP"] += confidence
            if "cardinality" in text:
                scores["CARDINALITY"] += confidence
            if "attribute" in text:
                scores["ATTRIBUTE"] += confidence

        best_type = max(scores, key=lambda key: scores[key])
        if scores[best_type] == 0:
            return "UNKNOWN", 0.0, results

        return best_type, round(min(1.0, scores[best_type] / 3.0), 3), results

    def assign_weight(self, token_type: str):
        weights = {
            "ENTITY": 0.9,
            "RELATIONSHIP": 1.0,
            "CARDINALITY": 0.8,
            "ATTRIBUTE": 0.75,
            "UNKNOWN": 0.5,
        }
        return weights.get(token_type, 0.5)

    def classify(
        self,
        value: str,
        dependency_score: float | None = None,
        slm_hint: dict | None = None,
        expected_type: str | None = None,
    ):
        value_lower = value.lower()
        token_type = "UNKNOWN"
        evidence = []
        scores = {
            "rule": 0.0,
            "dependency": dependency_score,
            "rag": 0.0,
            "slm": None,
            "consistency": 0.5,
        }

        if value_lower in self.cardinality_keywords:
            token_type = "CARDINALITY"
            scores["rule"] = 1.0
            evidence.append("rule")
        elif value_lower in self.relationship_keywords:
            token_type = "RELATIONSHIP"
            scores["rule"] = 1.0
            evidence.append("rule")

        rag_type, rag_score, retrieved = self.infer_type_from_knowledge(value)
        scores["rag"] = rag_score
        if rag_score > 0:
            evidence.append("rag")
        if token_type == "UNKNOWN" and rag_type != "UNKNOWN":
            token_type = rag_type

        if expected_type and scores["rule"] < 1.0:
            token_type = expected_type
            scores["rule"] = max(scores["rule"], 0.65)
            evidence.append("spacy")

        if slm_hint:
            slm_confidence = float(slm_hint.get("confidence", 0.0))
            scores["slm"] = slm_confidence
            if slm_hint.get("type"):
                token_type = slm_hint["type"]
            if slm_confidence > 0:
                evidence.append("slm")

        if dependency_score:
            evidence.append("dependency")

        confidence = self.weight_assigner.normalize(scores)
        return {
            "value": value,
            "type": token_type,
            "weight": confidence,
            "confidence": confidence,
            "evidence": sorted(set(evidence)),
            "scores": scores,
            "retrieved": retrieved,
        }
