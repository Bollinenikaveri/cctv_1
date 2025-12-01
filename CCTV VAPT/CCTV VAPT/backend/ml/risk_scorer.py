"""Risk scoring utilities."""

from typing import Dict


def score(features: Dict) -> Dict:
    base = 30
    base += features.get("attack_surface_score", 0)
    base += features.get("known_cve_count", 0) * 4
    base += 10 if features.get("default_credentials") else 0
    base += 6 if features.get("rtsp_anonymous") else 0
    base += max(0, 10 - features.get("onvif_strength", 0))
    base += features.get("global_exposure", 0) * 2

    risk = min(100, int(base))
    tier = "critical" if risk >= 85 else "high" if risk >= 65 else "medium" if risk >= 40 else "low"
    return {
        "risk": risk,
        "tier": tier,
        "impact_score": round(min(10.0, risk / 10), 1),
    }



