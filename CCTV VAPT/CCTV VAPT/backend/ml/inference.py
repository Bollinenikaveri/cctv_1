"""Inference pipeline combining trained models."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import joblib
import numpy as np
import pandas as pd

try:
    from .dataset_schema import FEATURES
    from .preprocess import ListToDict
except ImportError:
    import os
    import sys

    CURRENT_DIR = Path(__file__).resolve().parent
    ROOT = CURRENT_DIR.parent
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from ml.dataset_schema import FEATURES  # type: ignore
    from ml.preprocess import ListToDict  # type: ignore

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"

PIPELINE_METADATA = json.loads((PROCESSED_DIR / "metadata.json").read_text())
PREPROCESSOR_PATH = PROCESSED_DIR.parent.parent / "models" / "preprocessor.pkl"
CAT_FEATURES = set(PIPELINE_METADATA.get("categorical", []))
LIST_FEATURES = set(PIPELINE_METADATA.get("list_features", []))


def load_models():
    return {
        "vulnerability": joblib.load(MODELS_DIR / "vulnerability_classifier.pkl"),
        "risk": joblib.load(MODELS_DIR / "risk_regressor.pkl"),
        "attack": joblib.load(MODELS_DIR / "attack_classifier.pkl"),
        "exploit": joblib.load(MODELS_DIR / "exploit_classifier.pkl"),
    }


def load_preprocessor():
    return joblib.load(PREPROCESSOR_PATH)


def build_feature_frame(sample: Dict[str, Any]) -> pd.DataFrame:
    row = {}
    for feature in FEATURES:
        if feature in LIST_FEATURES:
            value = sample.get(feature, [])
            if isinstance(value, list):
                row[feature] = "|".join(str(p) for p in value)
            else:
                row[feature] = str(value)
        elif feature in CAT_FEATURES:
            value = sample.get(feature, "unknown")
            row[feature] = str(value)
        else:
            row[feature] = sample.get(feature, 0)
    return pd.DataFrame([row])


def preprocess_sample(sample_df: pd.DataFrame):
    preprocessor = load_preprocessor()
    return preprocessor.transform(sample_df)


def predict(sample: Dict[str, Any]) -> Dict[str, Any]:
    models = load_models()
    feature_df = build_feature_frame(sample)
    X = preprocess_sample(feature_df)

    vuln_pred = models["vulnerability"].predict(X)[0]
    risk_pred = float(models["risk"].predict(X)[0])
    attack_pred = models["attack"].predict(X)[0]
    exploit_pred = models["exploit"].predict(X)[0]

    return {
        "vulnerability_class": vuln_pred,
        "risk_score": round(risk_pred, 2),
        "attack_type": attack_pred,
        "exploitation_method": exploit_pred,
    }


if __name__ == "__main__":
    sample = {
        "default_creds": 1,
        "open_ports_list": "23|80|554",
        "open_ports_count": 3,
        "firmware_version": "V5.5.82",
        "vendor": "Hikvision",
        "model": "DS-2CD2143",
        "device_type": "Camera",
        "known_cve_count": 2,
        "firmware_age_days": 600,
        "attack_surface_score": 8.5,
        "protocol_security_score": 0.2,
    }
    result = predict(sample)
    print(json.dumps(result, indent=2))

