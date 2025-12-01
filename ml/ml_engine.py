import os
from typing import List, Dict

import numpy as np
from joblib import load

from backend.db_utils import (
    fetch_all_pentest_results,
    fetch_all_scans,
    insert_predictions_batch,
)

# Path to trained model
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.pkl")

_model = None  # cached model instance


def get_model():
    """
    Load and cache the ML model from disk.
    """
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. "
                                    f"Run ml/train_model.py first.")
        _model = load(MODEL_PATH)
    return _model


def _build_feature_matrix(pentest_results: List[Dict], scans_by_ip: Dict[str, list]):
    """
    Build feature matrix X and list of IPs from pentest + scan data.
    Uses the same feature structure as training_dataset.csv.
    """
    X = []
    ips = []

    for p in pentest_results:
        ip = p["device_ip"]
        ports = scans_by_ip.get(ip, [])
        open_ports_count = len(ports)

        # Order must match training_dataset.csv feature columns:
        # rtsp_exposed, http_only, outdated_firmware,
        # default_creds_risk, open_ports_count
        X.append([
            int(bool(p["rtsp_exposed"])),
            int(bool(p["http_only"])),
            int(bool(p["outdated_firmware"])),
            int(bool(p["default_creds_risk"])),
            open_ports_count,
        ])
        ips.append(ip)

    if not X:
        return np.empty((0, 5)), []

    return np.array(X), ips


def predict_and_store_for_all_devices(model_version: str = "v1"):
    """
    Load pentest + scan data from DB, run ML predictions for all devices,
    store results in the predictions table, and return them.
    """
    model = get_model()

    pentest_results = fetch_all_pentest_results()
    scans = fetch_all_scans()

    # Map IP -> ports for quick lookup
    scans_by_ip = {s["device_ip"]: s["ports"] for s in scans}

    X, ips = _build_feature_matrix(pentest_results, scans_by_ip)
    if X.shape[0] == 0:
        return []

    # Convert to DataFrame with feature names to avoid sklearn warnings
    import pandas as pd
    feature_names = ['rtsp_exposed', 'http_only', 'outdated_firmware', 'default_creds_risk', 'open_ports_count']
    X_df = pd.DataFrame(X, columns=feature_names)
    
    # Predict class and probability
    y_pred = model.predict(X_df)
    proba = model.predict_proba(X_df)
    classes = list(model.classes_)

    predictions = []
    batch_inserts = []  # Collect all predictions for batch insert

    for i, ip in enumerate(ips):
        level = y_pred[i]
        # Probability of the predicted class
        class_index = classes.index(level)
        score = float(proba[i][class_index])

        # Prepare for batch insert
        batch_inserts.append((ip, level, score, model_version))

        predictions.append({
            "device_ip": ip,
            "predicted_risk_level": level,
            "prediction_score": score,
            "model_version": model_version,
        })

    # Batch insert all predictions at once (much faster than individual inserts)
    if batch_inserts:
        insert_predictions_batch(batch_inserts)

    return predictions
