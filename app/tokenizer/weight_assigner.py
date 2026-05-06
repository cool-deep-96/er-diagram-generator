from app.config.settings import INFERENCE_WEIGHTS


class WeightAssigner:
    def __init__(self, weights: dict | None = None):
        self.weights = weights or INFERENCE_WEIGHTS

    def normalize(self, evidence_scores: dict):
        total_weight = 0.0
        weighted_score = 0.0

        for source, weight in self.weights.items():
            score = evidence_scores.get(source)
            if score is None:
                continue
            score = max(0.0, min(1.0, float(score)))
            weighted_score += score * weight
            total_weight += weight

        if total_weight == 0:
            return 0.0

        return round(weighted_score / total_weight, 3)
