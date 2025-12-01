"""Mitigation Recommendation Engine for CCTV / DVR VAPT platform.

Usage:
    from utils.mitigation_engine import MitigationEngine, get_mitigation_engine
    
    # In FastAPI dependency
    engine = get_mitigation_engine()
    
    # Generate recommendations
    recs = engine.generate_recommendations(
        scan_row=device_data,
        breach_prob=0.8,
        attack_type="Brute Force",
        severity="High",
        future_vul="High"
    )
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any
import pandas as pd


# Default CVE database path (relative to this file)
BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CVE_DB_PATH = BASE_DIR / "ml" / "data" / "dataset.csv"


class MitigationEngine:
    """Generate prioritized mitigation recommendations based on scan results and ML predictions."""
    
    def __init__(self, cve_db_path: Optional[str] = None):
        """
        Initialize the mitigation engine.
        
        Args:
            cve_db_path: Path to CVE database CSV file. If None, uses default path.
        """
        if cve_db_path is None:
            cve_db_path = str(DEFAULT_CVE_DB_PATH)
        
        self.cve_db_path = cve_db_path
        self.cve_index = self._load_cve_db(cve_db_path)
    
    def _load_cve_db(self, path: str) -> Dict[str, Dict[str, Any]]:
        """
        Load a local CVE CSV (if available) and create an index by CVE id.
        
        Expected columns (if present): cve_id, cvss_score, summary, mitigation, product
        If file not present or doesn't have expected columns, return empty dict.
        """
        index = {}
        if not path or not os.path.exists(path):
            print(f"⚠️  CVE database not found at {path}, using generic recommendations")
            return index
        
        try:
            df = pd.read_csv(path, dtype=str)
        except Exception as e:
            print(f"⚠️  Failed to load CVE database: {e}")
            return index
        
        # Normalize column names
        cols = {c.lower().strip(): c for c in df.columns}
        
        # Identify likely CVE column name
        cve_col = None
        for candidate in ["cve", "cve_id", "vulnerability", "vulnerabilities"]:
            if candidate in cols:
                cve_col = cols[candidate]
                break
        
        # Other optional columns
        cvss_col = cols.get("cvss") or cols.get("cvss_score") or cols.get("cvssv3") or None
        summary_col = cols.get("summary") or cols.get("description") or None
        mitigation_col = cols.get("mitigation") or cols.get("workaround") or None
        product_col = cols.get("product") or cols.get("vendor") or None
        
        if cve_col is None:
            return index
        
        for _, row in df.iterrows():
            raw = row.get(cve_col, "")
            if not isinstance(raw, str) or not raw.strip():
                continue
            
            # If cell contains multiple CVEs, separate by common delimiters
            parts = []
            for sep in [",", ";", "|"]:
                if sep in raw:
                    parts = [p.strip() for p in raw.split(sep) if p.strip()]
                    break
            if not parts:
                parts = [raw.strip()]
            
            for p in parts:
                key = p.strip()
                entry = {
                    "cve_id": key,
                    "cvss_score": None,
                    "summary": None,
                    "mitigation": None,
                    "product": None,
                }
                if cvss_col and cvss_col in df.columns:
                    try:
                        entry["cvss_score"] = float(row.get(cvss_col))
                    except Exception:
                        entry["cvss_score"] = None
                if summary_col and summary_col in df.columns:
                    entry["summary"] = row.get(summary_col)
                if mitigation_col and mitigation_col in df.columns:
                    entry["mitigation"] = row.get(mitigation_col)
                if product_col and product_col in df.columns:
                    entry["product"] = row.get(product_col)
                index[key.upper()] = entry
        
        print(f"✅ Loaded {len(index)} CVE entries from database")
        return index
    
    def _score_exposure(self, scan_row: Dict[str, Any]) -> float:
        """
        Compute a simple exposure score from scan_row fields.
        Range 0..1, higher means more exposed.
        """
        score = 0.0
        
        # shodan_exposure (0..1) if available
        shodan = self._safe_float(scan_row.get("shodan_exposure", None))
        if shodan is not None:
            score += 0.5 * self._clip(shodan, 0, 1)
        
        # open ports proxy: if open_ports_count present
        if "open_ports_count" in scan_row and scan_row.get("open_ports_count") is not None:
            try:
                pc = int(scan_row.get("open_ports_count", 0))
                score += 0.02 * self._clip(pc, 0, 50)
            except Exception:
                pass
        
        # public ip indicator: if ip not in private ranges and 'external_access' flagged
        external = False
        if "external_access" in scan_row:
            external = bool(scan_row.get("external_access"))
        else:
            ip = scan_row.get("ip_address", "")
            if ip and not ip.startswith(("10.", "192.168.", "172.16.", "172.17.", "172.18.", "172.19.")):
                external = True
        score += 0.2 if external else 0.0
        
        # encryption disabled penalty
        enc = scan_row.get("encryption_enabled")
        if enc in (0, "0", False, "False", None):
            score += 0.2
        
        return self._clip(score, 0.0, 1.0)
    
    def _clip(self, v, lo, hi):
        try:
            return max(lo, min(hi, float(v)))
        except Exception:
            return lo
    
    def _safe_float(self, v):
        try:
            return float(v)
        except Exception:
            return None
    
    def _collect_cve_recommendations(self, scan_row: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        For each CVE listed in the scan_row's vulnerabilities field (string or list),
        collect mitigation advice from local CVE DB if available, otherwise give generic actions.
        """
        recs = []
        raw = scan_row.get("vulnerabilities") or scan_row.get("vuln_list") or scan_row.get("cves")
        cve_list = []
        
        if isinstance(raw, str):
            # split common delimiters
            for sep in [",", ";", "|"]:
                if sep in raw:
                    cve_list = [x.strip().upper() for x in raw.split(sep) if x.strip()]
                    break
            if not cve_list:
                cve_list = [raw.strip().upper()]
        elif isinstance(raw, (list, tuple)):
            cve_list = [str(x).strip().upper() for x in raw if str(x).strip()]
        
        # dedupe
        seen = set()
        final = []
        for c in cve_list:
            if c and c not in seen:
                seen.add(c)
                final.append(c)
        
        for cve in final:
            entry = self.cve_index.get(cve)
            if entry:
                # create a structured recommendation from CVE DB entry
                rationale = f"Identified CVE {cve}. CVSS: {entry.get('cvss_score')}. {entry.get('summary')}"
                mitigation_text = entry.get("mitigation") or "Apply vendor patch or follow vendor mitigation guidance."
                recs.append({
                    "type": "cve_fix",
                    "cve_id": cve,
                    "cvss_score": entry.get("cvss_score"),
                    "rationale": rationale,
                    "recommendation": mitigation_text,
                    "priority": self._priority_from_cvss(entry.get("cvss_score"))
                })
            else:
                recs.append({
                    "type": "cve_fix",
                    "cve_id": cve,
                    "cvss_score": None,
                    "rationale": f"CVE {cve} detected (no local CVE metadata available).",
                    "recommendation": "Fetch CVE details from NVD and apply vendor-provided patches/workarounds.",
                    "priority": "High"
                })
        return recs
    
    def _priority_from_cvss(self, cvss_score: Optional[float]) -> str:
        if cvss_score is None:
            return "High"
        try:
            s = float(cvss_score)
        except Exception:
            return "High"
        if s >= 9.0:
            return "Critical"
        if s >= 7.0:
            return "High"
        if s >= 4.0:
            return "Medium"
        return "Low"
    
    def _recommend_default_hardening(self, scan_row: Dict[str, Any]) -> List[Dict[str, Any]]:
        recs = []
        
        # default password
        if str(scan_row.get("default_password", "")).strip() in ("1", "True", "true", "Yes", "yes"):
            recs.append({
                "type": "credential",
                "rationale": "Device uses default or weak credentials.",
                "recommendation": "Immediately change default credentials. Enforce strong password policy (min 12 chars, complexity).",
                "priority": "Critical"
            })
        
        # failed login brute-force pattern
        fl = scan_row.get("failed_login_count")
        try:
            if int(fl) >= 5:
                recs.append({
                    "type": "bruteforce",
                    "rationale": f"High number of failed login attempts detected ({fl}).",
                    "recommendation": "Implement account lockout or rate-limit login attempts. Enable 2FA where possible.",
                    "priority": "High"
                })
        except Exception:
            pass
        
        # encryption
        enc = scan_row.get("encryption_enabled")
        if enc in (0, "0", False, "False", None, ""):
            recs.append({
                "type": "encryption",
                "rationale": "Device traffic is not encrypted.",
                "recommendation": "Enable TLS/HTTPS/RTSPS where supported. Use VPN tunnels for remote access.",
                "priority": "High"
            })
        
        # exposure/shodan
        sh = self._safe_float(scan_row.get("shodan_exposure", 0))
        if sh and sh > 0.2:
            recs.append({
                "type": "exposure",
                "rationale": f"Device is exposed to the internet (Shodan exposure score {sh}).",
                "recommendation": "Block public access. Place device behind firewall or VPN. Use access control lists (ACLs).",
                "priority": "High"
            })
        
        # open admin ports
        port = scan_row.get("port")
        if port and int(port) in (23, 22, 80, 443, 554, 8080, 8000):
            recs.append({
                "type": "port_hardening",
                "rationale": f"Administrative or streaming port {port} is open.",
                "recommendation": "Restrict access to management ports to internal networks only. Use port forwarding via jump host if remote access is required.",
                "priority": "Medium"
            })
        
        return recs
    
    def _recommend_attack_specific(self, attack_type: Optional[str], scan_row: Dict[str, Any]) -> List[Dict[str, Any]]:
        recs = []
        if not attack_type:
            return recs
        
        at = attack_type.lower()
        
        if "brute" in at:
            recs.append({
                "type": "mitigation_bruteforce",
                "rationale": "Predicted Brute Force attack pattern.",
                "recommendation": "Enable account lockout, implement IP-based rate limiting, and deploy intrusion prevention rules to block repeated failed attempts.",
                "priority": "High"
            })
        
        if "ddos" in at:
            recs.append({
                "type": "mitigation_ddos",
                "rationale": "Predicted DDoS attack pattern.",
                "recommendation": "Use upstream DDoS protection, rate-limit UDP traffic, and implement traffic scrubbing for high-volume events.",
                "priority": "High"
            })
        
        if "rtsp" in at or "stream" in at or "onvif" in at:
            recs.append({
                "type": "mitigation_rtsp_onvif",
                "rationale": "Predicted stream hijacking or ONVIF exploitation.",
                "recommendation": "Disable RTSP/ONVIF if not required, require authentication for streams, use secure stream protocols and rotate credentials regularly.",
                "priority": "High"
            })
        
        if "malware" in at or "inject" in at:
            recs.append({
                "type": "mitigation_malware",
                "rationale": "Predicted firmware-level compromise or malware injection.",
                "recommendation": "Isolate device, pull forensic logs, reimage or update firmware, and revoke credentials. Block outbound command-and-control endpoints.",
                "priority": "Critical"
            })
        
        if "port scan" in at or "scan" in at:
            recs.append({
                "type": "mitigation_portscan",
                "rationale": "Detected port scanning activity.",
                "recommendation": "Enable firewall logging, block scanner IPs, and reduce exposed services.",
                "priority": "Medium"
            })
        
        if "unauthorized" in at or "access" in at:
            recs.append({
                "type": "mitigation_unauthorized",
                "rationale": "Predicted unauthorized access attempts.",
                "recommendation": "Review user accounts and access logs, rotate credentials, and enforce least-privilege.",
                "priority": "High"
            })
        
        return recs
    
    def generate_recommendations(
        self,
        scan_row: Dict[str, Any],
        breach_prob: Optional[float] = None,
        attack_type: Optional[str] = None,
        severity: Optional[str] = None,
        future_vul: Optional[str] = None,
        max_recs: int = 12
    ) -> Dict[str, Any]:
        """
        Main API: Generate a ranked list of mitigation recommendations for a single scan row.
        
        Args:
            scan_row: dictionary containing scan fields (ip_address, port, product, vuln_count, vulnerabilities, etc.)
            breach_prob: float in 0..1 (optional)
            attack_type: predicted attack type string (optional)
            severity: severity label string (Low/Medium/High/Critical)
            future_vul: predicted future vulnerability (High/Low)
            max_recs: maximum number of recommendations to return
        
        Returns:
            Dictionary with recommendations and metadata
        """
        recommendations = []
        
        # 1) CVE-specific recommendations (high priority)
        cve_recs = self._collect_cve_recommendations(scan_row)
        recommendations.extend(cve_recs)
        
        # 2) Default hardening recommendations (credential, encryption, exposure)
        hardening = self._recommend_default_hardening(scan_row)
        recommendations.extend(hardening)
        
        # 3) Attack-type specific recommendations
        atk = self._recommend_attack_specific(attack_type, scan_row)
        recommendations.extend(atk)
        
        # 4) Trend and future-based recommendations
        if future_vul and str(future_vul).lower() == "high":
            recommendations.append({
                "type": "future_vulnerability",
                "rationale": "Model predicts high future vulnerability.",
                "recommendation": "Schedule immediate patching window; consider vendor replacement for persistently vulnerable devices; increase monitoring.",
                "priority": "High"
            })
        
        if breach_prob is not None:
            try:
                bp = float(breach_prob)
                if bp >= 0.8:
                    recommendations.append({
                        "type": "breach_prob_high",
                        "rationale": f"Breach probability is high ({bp:.2f}).",
                        "recommendation": "Isolate the device from the network and perform forensic triage. Block all external connections until resolved.",
                        "priority": "Critical"
                    })
                elif bp >= 0.5:
                    recommendations.append({
                        "type": "breach_prob_medium",
                        "rationale": f"Breach probability is medium ({bp:.2f}).",
                        "recommendation": "Increase monitoring and apply recommended patches within 7 days.",
                        "priority": "High"
                    })
            except Exception:
                pass
        
        # 5) Generic recommendations for firmware, logging, and network segmentation
        try:
            fa = int(scan_row.get("firmware_age_days", 0))
            if fa > 365:
                recommendations.append({
                    "type": "firmware_update",
                    "rationale": f"Firmware age is {fa} days, which is old.",
                    "recommendation": "Check vendor portal and apply latest firmware. Test in staging before wide rollout.",
                    "priority": "High"
                })
        except Exception:
            pass
        
        # Logging and monitoring
        recommendations.append({
            "type": "logging_monitoring",
            "rationale": "Device may not be adequately monitored.",
            "recommendation": "Enable detailed logging, centralize logs to SIEM, and create alerts for anomalous behavior.",
            "priority": "Medium"
        })
        
        # Network segmentation
        recommendations.append({
            "type": "network_segmentation",
            "rationale": "Device may be on flat network segment.",
            "recommendation": "Move cameras/DVRs to isolated VLANs with restricted outbound internet access.",
            "priority": "Medium"
        })
        
        # 6) Rank recommendations by priority and by derived score
        pri_score = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}
        
        def rec_score(r):
            p = r.get("priority") or "Medium"
            return pri_score.get(p, 2)
        
        # Remove duplicates by (type, recommendation) keeping highest priority
        dedup = {}
        for r in recommendations:
            key = (r.get("type"), str(r.get("recommendation")).strip())
            existing = dedup.get(key)
            if not existing:
                dedup[key] = r
            else:
                # keep the one with higher priority
                if rec_score(r) > rec_score(existing):
                    dedup[key] = r
        dedup_list = list(dedup.values())
        
        # sort by computed score: priority first, then simple heuristics
        def sort_key(r):
            score = rec_score(r)
            # bump if relates to CVE fix
            if r.get("type") == "cve_fix":
                score += 1
            # bump if severity/ breach suggests urgency
            sev_bonus = 0
            if severity:
                sev_map = {"Critical": 2, "High": 1, "Medium": 0, "Low": -1}
                sev_bonus += sev_map.get(severity, 0)
            try:
                bp = float(breach_prob) if breach_prob is not None else 0.0
            except Exception:
                bp = 0.0
            score += (bp * 0.5)
            # exposure factor
            exposure = self._score_exposure(scan_row)
            score += exposure
            return -score  # negative for descending
        
        ranked = sorted(dedup_list, key=sort_key)
        
        # limit to max_recs
        final_recs = ranked[:max_recs]
        
        # build human readable summary
        summary = []
        for r in final_recs:
            summary.append({
                "priority": r.get("priority"),
                "recommendation": r.get("recommendation"),
                "rationale": r.get("rationale"),
                "type": r.get("type"),
                "meta": {k: v for k, v in r.items() if k not in ("priority", "recommendation", "rationale", "type")}
            })
        
        # Count by priority
        priority_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
        for r in summary:
            pri = r.get("priority", "Medium")
            if pri in priority_counts:
                priority_counts[pri] += 1
        
        return {
            "ip_address": scan_row.get("ip_address"),
            "port": scan_row.get("port"),
            "product": scan_row.get("product"),
            "severity": severity,
            "attack_type": attack_type,
            "breach_probability": breach_prob,
            "future_vulnerability": future_vul,
            "exposure_score": self._score_exposure(scan_row),
            "total_recommendations": len(summary),
            "critical_count": priority_counts["Critical"],
            "high_count": priority_counts["High"],
            "medium_count": priority_counts["Medium"],
            "low_count": priority_counts["Low"],
            "recommendations": summary
        }


# Singleton instance for FastAPI dependency injection
_mitigation_engine_instance: Optional[MitigationEngine] = None


def get_mitigation_engine() -> MitigationEngine:
    """
    FastAPI dependency for mitigation engine.
    Returns singleton instance.
    """
    global _mitigation_engine_instance
    if _mitigation_engine_instance is None:
        _mitigation_engine_instance = MitigationEngine()
    return _mitigation_engine_instance
