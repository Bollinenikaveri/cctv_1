"""Mitigation suggestion engine."""

from typing import Dict, List


RULES = [
    ("default_credentials", "Rotate default credentials and enforce MFA for admin endpoints."),
    ("rtsp_anonymous", "Enable RTSP authentication and restrict streams via VPN."),
    ("weak_protocols", "Disable legacy protocols (Telnet/FTP) and enforce HTTPS/SSH."),
    ("firmware_age", "Upgrade firmware to latest vendor LTS build."),
    ("known_cve_count", "Apply vendor security patches addressing mapped CVEs."),
]


def recommend(features: Dict) -> Dict[str, List[str]]:
    recs: List[str] = []
    if features.get("default_credentials"):
        recs.append(RULES[0][1])
    if features.get("rtsp_anonymous"):
        recs.append(RULES[1][1])
    if features.get("weak_protocols"):
        recs.append(RULES[2][1])
    if features.get("firmware_age", 0) > 365:
        recs.append(RULES[3][1])
    if features.get("known_cve_count", 0) > 0:
        recs.append(RULES[4][1])
    if not recs:
        recs.append("Maintain current controls; monitor telemetry for anomalies.")
    priority = "critical" if len(recs) >= 4 else "high" if len(recs) >= 2 else "medium"
    return {"recommendations": recs, "priority": priority}



