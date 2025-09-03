from typing import Dict, Any


class SimpleModel:
    def __init__(self, params: Dict[str, Any] | None = None):
        self.params = params or {}
        self.thresholds = {}

    def fit(self, feature_stats: Dict[str, float]):
        # store thresholds as simple means
        self.thresholds = feature_stats

    def predict_score(self, x: Dict[str, float]) -> float:
        # naive difference from mean as score
        score = 0.0
        for k, v in x.items():
            mu = self.thresholds.get(k, 0.0)
            score += abs(v - mu)
        return score


def train_simple(feature_stats: Dict[str, float]) -> SimpleModel:
    m = SimpleModel()
    m.fit(feature_stats)
    return m

