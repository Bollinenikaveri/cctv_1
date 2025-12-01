"""Preprocess CCTV ML dataset into train/test splits."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, LabelEncoder

DATA_DIR = Path(__file__).resolve().parent / "data"
ARTIFACT_DIR = Path(__file__).resolve().parent / "artifacts"
DATA_DIR.mkdir(exist_ok=True)
ARTIFACT_DIR.mkdir(exist_ok=True)

DATASET_PATH = DATA_DIR / "dataset.csv"
PROCESSED_DATA_PATH = ARTIFACT_DIR / "processed_data.npz"
PREPROCESSOR_PATH = ARTIFACT_DIR / "feature_pipeline.pkl"
LABELS_PATH = ARTIFACT_DIR / "label_encoders.pkl"
METADATA_PATH = ARTIFACT_DIR / "preprocessing_summary.json"

TARGET_COLUMNS = ["vulnerability_class", "risk_score", "attack_type", "exploitation_method"]

NUMERIC_FEATURES = [
    "default_creds",
    "weak_password",
    "rtsp_anonymous_access",
    "onvif_auth_status",
    "open_ports_count",
    "firmware_age_days",
    "protocol_security_score",
    "known_cve_count",
    "encryption_enabled",
    "cloud_exposure",
    "snapshot_leak",
    "telnet_enabled",
    "ssh_config_score",
    "attack_surface_score",
    "password_policy_strength",
    "device_geo_exposure",
    "external_ip_exposed",
    "cve_severity_max",
    "network_segment_exposure",
    "dos_resilience",
    "brute_force_resilience",
    "udp_flood_resilience",
    "http_hardening_score",
    "firmware_integrity_score",
    "device_uptime_days",
    "failed_login_24h",
    "credential_rotation_days",
    "vulnerability_density",
    "config_drift_score",
    "camera_cluster_size",
    "exposed_services",
    "media_encryption_strength",
    "log_retention_days",
    "backup_status",
    "physical_tamper_resistance",
    "maintenance_window_days",
    "incident_history_score",
    "global_exposure_index",
    "critical_service_count",
    "has_telnet",
    "has_rtsp",
    "has_admin_port",
]

CATEGORICAL_FEATURES = [
    "service_banner",
    "firmware_version",
    "vendor",
    "model",
    "device_type",
]


def derive_features(df: pd.DataFrame) -> pd.DataFrame:
    ports = df["open_ports_list"].fillna("")
    df["critical_service_count"] = ports.apply(
        lambda val: sum(port in {"80", "554", "8000"} for port in val.split("|") if port)
    )
    df["has_telnet"] = ports.str.contains(r"\b23\b").astype(int)
    df["has_rtsp"] = ports.str.contains(r"\b554\b").astype(int)
    df["has_admin_port"] = ports.str.contains(r"\b8000\b").astype(int)
    return df.drop(columns=["open_ports_list"])


def load_dataset(path: Path = DATASET_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found at {path}. Generate it via dataset_generator.py.")
    df = pd.read_csv(path)
    df = derive_features(df)
    return df


def build_preprocessor() -> ColumnTransformer:
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, NUMERIC_FEATURES),
            ("cat", categorical_pipeline, CATEGORICAL_FEATURES),
        ]
    )


def preprocess_dataset():
    df = load_dataset()
    feature_columns = [col for col in df.columns if col not in TARGET_COLUMNS]
    preprocessor = build_preprocessor()
    X = preprocessor.fit_transform(df[feature_columns])

    vuln_encoder = LabelEncoder().fit(df["vulnerability_class"])
    attack_encoder = LabelEncoder().fit(df["attack_type"])
    exploit_encoder = LabelEncoder().fit(df["exploitation_method"])

    y_vuln = vuln_encoder.transform(df["vulnerability_class"])
    y_risk = df["risk_score"].values
    y_attack = attack_encoder.transform(df["attack_type"])
    y_exploit = exploit_encoder.transform(df["exploitation_method"])

    (
        X_train,
        X_test,
        y_vuln_train,
        y_vuln_test,
        y_risk_train,
        y_risk_test,
        y_attack_train,
        y_attack_test,
        y_exploit_train,
        y_exploit_test,
    ) = train_test_split(
        X,
        y_vuln,
        y_risk,
        y_attack,
        y_exploit,
        test_size=0.2,
        random_state=42,
        stratify=y_vuln,
    )

    np.savez_compressed(
        PROCESSED_DATA_PATH,
        X_train=X_train,
        X_test=X_test,
        y_vuln_train=y_vuln_train,
        y_vuln_test=y_vuln_test,
        y_risk_train=y_risk_train,
        y_risk_test=y_risk_test,
        y_attack_train=y_attack_train,
        y_attack_test=y_attack_test,
        y_exploit_train=y_exploit_train,
        y_exploit_test=y_exploit_test,
    )
    joblib.dump(preprocessor, PREPROCESSOR_PATH)
    joblib.dump(
        {
            "vulnerability": vuln_encoder,
            "attack": attack_encoder,
            "exploit": exploit_encoder,
            "class_labels": {
                "vulnerability": list(vuln_encoder.classes_),
                "attack": list(attack_encoder.classes_),
                "exploit": list(exploit_encoder.classes_),
            },
        },
        LABELS_PATH,
    )

    summary = {
        "records": int(df.shape[0]),
        "features": len(feature_columns),
        "numeric_features": len(NUMERIC_FEATURES),
        "categorical_features": len(CATEGORICAL_FEATURES),
        "train_samples": int(X_train.shape[0]),
        "test_samples": int(X_test.shape[0]),
        "preprocessed_shape": list(X_train.shape),
        "artifacts": {
            "data": str(PROCESSED_DATA_PATH),
            "pipeline": str(PREPROCESSOR_PATH),
            "encoders": str(LABELS_PATH),
        },
    }
    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("Preprocessing complete:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    preprocess_dataset()

