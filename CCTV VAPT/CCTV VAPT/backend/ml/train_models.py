"""Train ML models for vulnerability detection and export artifacts."""

from __future__ import annotations

import joblib
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import classification_report, mean_absolute_error
from sklearn.utils.class_weight import compute_class_weight

try:
    from .dataset_schema import TARGETS
except ImportError:
    import os
    import sys
    CURRENT_DIR = Path(__file__).resolve().parent
    ROOT = CURRENT_DIR.parent
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from ml.dataset_schema import TARGETS  # type: ignore

DATA_DIR = Path(__file__).resolve().parent / "data" / "processed"
MODELS_DIR = Path(__file__).resolve().parent / "models"
MODELS_DIR.mkdir(exist_ok=True)


def load_processed():
    X_train = pd.read_csv(DATA_DIR / "X_train.csv")
    X_test = pd.read_csv(DATA_DIR / "X_test.csv")
    y_train = pd.read_csv(DATA_DIR / "y_train.csv")
    y_test = pd.read_csv(DATA_DIR / "y_test.csv")
    return X_train, X_test, y_train, y_test


def train_vulnerability_classifier(X_train, X_test, y_train, y_test):
    import numpy as np

    classes = np.array(TARGETS["vulnerability_class"])
    weights = compute_class_weight(
        class_weight="balanced",
        classes=classes,
        y=y_train["vulnerability_class"],
    )
    class_weight = dict(zip(classes, weights))
    clf = RandomForestClassifier(n_estimators=400, random_state=42, class_weight=class_weight, max_depth=12)
    clf.fit(X_train, y_train["vulnerability_class"])
    preds = clf.predict(X_test)
    report = classification_report(y_test["vulnerability_class"], preds, output_dict=True)
    joblib.dump(clf, MODELS_DIR / "vulnerability_classifier.pkl")
    return report


def train_risk_regressor(X_train, X_test, y_train, y_test):
    reg = RandomForestRegressor(n_estimators=200, random_state=42)
    reg.fit(X_train, y_train["risk_score"])
    preds = reg.predict(X_test)
    mae = mean_absolute_error(y_test["risk_score"], preds)
    joblib.dump(reg, MODELS_DIR / "risk_regressor.pkl")
    return {"mae": mae}


def train_attack_classifier(X_train, X_test, y_train, y_test):
    import numpy as np

    classes = np.array(TARGETS["attack_type"])
    weights = compute_class_weight(
        class_weight="balanced",
        classes=classes,
        y=y_train["attack_type"],
    )
    class_weight = dict(zip(classes, weights))
    clf = RandomForestClassifier(n_estimators=500, random_state=42, class_weight=class_weight, max_depth=14)
    clf.fit(X_train, y_train["attack_type"])
    preds = clf.predict(X_test)
    report = classification_report(y_test["attack_type"], preds, output_dict=True)
    joblib.dump(clf, MODELS_DIR / "attack_classifier.pkl")
    return report


def train_exploit_classifier(X_train, X_test, y_train, y_test):
    import numpy as np

    classes = np.array(TARGETS["exploitation_method"])
    weights = compute_class_weight(
        class_weight="balanced",
        classes=classes,
        y=y_train["exploitation_method"],
    )
    class_weight = dict(zip(classes, weights))
    clf = RandomForestClassifier(n_estimators=500, random_state=42, class_weight=class_weight, max_depth=14)
    clf.fit(X_train, y_train["exploitation_method"])
    preds = clf.predict(X_test)
    report = classification_report(y_test["exploitation_method"], preds, output_dict=True)
    joblib.dump(clf, MODELS_DIR / "exploit_classifier.pkl")
    return report


def main():
    X_train, X_test, y_train, y_test = load_processed()

    reports = {
        "vulnerability_classification": train_vulnerability_classifier(X_train, X_test, y_train, y_test),
        "risk_regression": train_risk_regressor(X_train, X_test, y_train, y_test),
        "attack_classification": train_attack_classifier(X_train, X_test, y_train, y_test),
        "exploit_classification": train_exploit_classifier(X_train, X_test, y_train, y_test),
    }

    (MODELS_DIR / "training_report.json").write_text(pd.Series(reports).to_json(indent=2))
    print("Models trained and saved to", MODELS_DIR)


if __name__ == "__main__":
    main()

