"""Preprocess dataset for ML models."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.feature_extraction import DictVectorizer

DATA_DIR = Path(__file__).resolve().parent / "data"
RAW_DATASET = DATA_DIR / "dataset.csv"
PROCESSED_DIR = DATA_DIR / "processed"
PROCESSED_DIR.mkdir(exist_ok=True)


def load_dataset() -> pd.DataFrame:
    return pd.read_csv(RAW_DATASET)


def build_pipeline(cat_features: list[str], num_features: list[str], list_features: list[str]) -> ColumnTransformer:
    categorical = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    numerical = StandardScaler()

    transformers = [
        ("categorical", categorical, cat_features),
        ("numerical", numerical, num_features),
    ]

    for feature in list_features:
        transformers.append(
            (
                f"vectorize_{feature}",
                Pipeline(
                    steps=[
                        ("to_dict", ListToDict(feature)),
                        ("vectorizer", DictVectorizer(sparse=False)),
                    ]
                ),
                feature,
            )
        )

    return ColumnTransformer(transformers=transformers)


class ListToDict:
    """Custom transformer converting pipe-delimited lists to dicts for DictVectorizer."""

    def __init__(self, feature: str):
        self.feature = feature

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        records = []
        for value in X:
            if pd.isna(value):
                ports = []
            elif isinstance(value, (list, tuple)):
                ports = value
            elif isinstance(value, str):
                ports = str(value).split("|")
            else:
                ports = [value]
            record = {f"{self.feature}_{port}": 1 for port in ports if port}
            records.append(record)
        return records


def preprocess():
    df = load_dataset()

    target_cols = ["vulnerability_class", "risk_score", "attack_type", "exploitation_method"]
    feature_df = df.drop(columns=target_cols)

    categorical = ["vendor", "model", "device_type", "service_banner", "firmware_version"]
    numerical = [col for col in feature_df.columns if col not in categorical + ["open_ports_list"]]
    list_features = ["open_ports_list"]

    pipeline = build_pipeline(categorical, numerical, list_features)
    X_processed = pipeline.fit_transform(feature_df)
    X_dense = pd.DataFrame(X_processed)

    metadata = {
        "categorical": categorical,
        "numerical": numerical,
        "list_features": list_features,
        "target_columns": target_cols,
    }
    (PROCESSED_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2))

    y = df[target_cols]

    # Save the fitted preprocessor for inference
    preprocessor_path = PROCESSED_DIR.parent.parent / "models" / "preprocessor.pkl"
    joblib.dump(pipeline, preprocessor_path)
    X_train, X_test, y_train, y_test = train_test_split(X_dense, y, test_size=0.2, random_state=42)

    pd.DataFrame(X_train).to_csv(PROCESSED_DIR / "X_train.csv", index=False)
    pd.DataFrame(X_test).to_csv(PROCESSED_DIR / "X_test.csv", index=False)
    y_train.to_csv(PROCESSED_DIR / "y_train.csv", index=False)
    y_test.to_csv(PROCESSED_DIR / "y_test.csv", index=False)

    print(f"Preprocessed data saved to {PROCESSED_DIR}")


if __name__ == "__main__":
    preprocess()

