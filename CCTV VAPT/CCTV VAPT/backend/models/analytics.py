"""Machine Learning analytics models."""

from pydantic import BaseModel


class FeatureImportance(BaseModel):
    name: str
    value: float


class MLPrediction(BaseModel):
    breach_probability: int
    attack_type: str
    impact_score: float
    future_vulnerability_prediction: str
    feature_importance: list[FeatureImportance]



