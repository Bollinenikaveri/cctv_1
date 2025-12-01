"""Simulate scanner outputs and build ML dataset."""

from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import List

try:
    from .dataset_schema import FEATURES, TARGETS
except ImportError:  # direct execution
    import os
    import sys

    CURRENT_DIR = Path(__file__).resolve().parent
    ROOT = CURRENT_DIR.parent
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from ml.dataset_schema import FEATURES, TARGETS  # type: ignore

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(exist_ok=True)
DATASET_PATH = DATA_DIR / "dataset.csv"

VENDORS = ["Hikvision", "Dahua", "Axis", "CP Plus", "Bosch"]
MODELS = ["DS-2CD2143", "Q6000-E", "NVR4108", "VG5-613", "CP-UNC-VA2"]
DEVICE_TYPES = ["Camera", "DVR", "NVR", "Encoder"]
PORTS = [21, 22, 23, 80, 443, 554, 8000, 8080, 8899]
ATTACK_TYPES = TARGETS["attack_type"]
EXPLOIT_METHODS = TARGETS["exploitation_method"]
VULN_CLASSES = TARGETS["vulnerability_class"]


def random_ports() -> List[int]:
    return random.sample(PORTS, k=random.randint(2, min(6, len(PORTS))))


def synthetic_record() -> dict:
    open_ports = random_ports()
    firmware_age = random.randint(30, 1500)
    known_cves = random.randint(0, 6)
    default_creds = random.choice([0, 1])
    rtsp_leak = random.choice([0, 1])
    telnet_enabled = 1 if 23 in open_ports else 0
    risk = min(100, 30 + len(open_ports) * 5 + firmware_age / 30 + known_cves * 7 + default_creds * 20)

    vuln_class = random.choices(
        population=VULN_CLASSES,
        weights=[0.25, 0.3, 0.25, 0.2],
        k=1,
    )[0]
    if risk > 80:
        vuln_class = "critical"
    elif risk > 60:
        vuln_class = "high"

    return {
        "default_creds": default_creds,
        "weak_password": random.choice([0, 1]),
        "rtsp_anonymous_access": rtsp_leak,
        "onvif_auth_status": random.randint(0, 2),
        "open_ports_count": len(open_ports),
        "open_ports_list": "|".join(str(p) for p in open_ports),
        "service_banner": random.choice(["lighttpd/1.4", "nginx/1.18", "custom-embedded"]),
        "firmware_version": random.choice(["V5.5.82", "V4.2.1", "V9.80.3"]),
        "firmware_age_days": firmware_age,
        "protocol_security_score": random.uniform(0, 1),
        "known_cve_count": known_cves,
        "encryption_enabled": random.choice([0, 1]),
        "cloud_exposure": random.choice([0, 1]),
        "snapshot_leak": random.choice([0, 1]),
        "telnet_enabled": telnet_enabled,
        "ssh_config_score": random.uniform(0, 1),
        "attack_surface_score": len(open_ports) * 1.5 + known_cves * 2,
        "password_policy_strength": random.uniform(0, 1),
        "device_geo_exposure": random.uniform(0, 1),
        "external_ip_exposed": random.choice([0, 1]),
        "vendor": random.choice(VENDORS),
        "model": random.choice(MODELS),
        "device_type": random.choice(DEVICE_TYPES),
        "cve_severity_max": random.uniform(0, 10) if known_cves else 0,
        "network_segment_exposure": random.uniform(0, 1),
        "dos_resilience": random.uniform(0, 1),
        "brute_force_resilience": random.uniform(0, 1),
        "udp_flood_resilience": random.uniform(0, 1),
        "http_hardening_score": random.uniform(0, 1),
        "firmware_integrity_score": random.uniform(0, 1),
        "device_uptime_days": random.randint(1, 365),
        "failed_login_24h": random.randint(0, 50),
        "credential_rotation_days": random.randint(1, 365),
        "vulnerability_density": random.uniform(0, 1),
        "config_drift_score": random.uniform(0, 1),
        "camera_cluster_size": random.randint(1, 24),
        "exposed_services": len([p for p in open_ports if p in (80, 554, 8000)]),
        "media_encryption_strength": random.uniform(0, 1),
        "log_retention_days": random.randint(7, 120),
        "backup_status": random.choice([0, 1]),
        "physical_tamper_resistance": random.uniform(0, 1),
        "maintenance_window_days": random.randint(7, 90),
        "incident_history_score": random.uniform(0, 1),
        "global_exposure_index": random.uniform(0, 1),
        "vulnerability_class": vuln_class,
        "risk_score": round(risk, 2),
        "attack_type": random.choice(ATTACK_TYPES),
        "exploitation_method": random.choice(EXPLOIT_METHODS),
    }


def generate_dataset(samples: int = 2000) -> None:
    rows = [
        synthetic_record()
        for _ in range(samples)
    ]
    DATASET_PATH.parent.mkdir(exist_ok=True)
    with open(DATASET_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FEATURES + list(TARGETS.keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote dataset with {samples} samples to {DATASET_PATH}")


if __name__ == "__main__":
    generate_dataset()

