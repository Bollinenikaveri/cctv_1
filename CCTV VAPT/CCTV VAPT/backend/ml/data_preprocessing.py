"""Data preprocessing utilities for ML pipeline."""

from typing import Dict, Any


NUMERIC_DEFAULTS = {
    "open_ports_count": 0,
    "onvif_strength": 0,
    "firmware_age": 0,
    "known_cve_count": 0,
    "attack_surface_score": 0.0,
    "global_exposure": 0,
}


def normalize_boolean(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() in {"true", "1", "yes"}
    return bool(value)


def preprocess(record: Dict[str, Any]) -> Dict[str, Any]:
    data = record.copy()
    data["default_credentials"] = normalize_boolean(data.get("default_credentials", False))
    data["rtsp_anonymous"] = normalize_boolean(data.get("rtsp_anonymous", False))
    data["weak_protocols"] = data.get("weak_protocols", []) or []

    for field, default in NUMERIC_DEFAULTS.items():
        try:
            data[field] = type(default)(data.get(field, default))
        except (ValueError, TypeError):
            data[field] = default

    if not data["attack_surface_score"]:
        data["attack_surface_score"] = (
            data["open_ports_count"] * 1.5 + data["known_cve_count"] * 5 + (5 if data["rtsp_anonymous"] else 0)
        )

    return data



