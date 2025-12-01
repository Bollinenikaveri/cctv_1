"""Feature engineering utilities for ML models.

This module provides functions to extract and transform raw scan data
into feature vectors suitable for ML model input.
"""

from typing import Dict, Any, List


def extract_numeric_features(scan_data: Dict[str, Any]) -> Dict[str, float]:
    """Extract numeric features from scan results."""
    return {
        "open_ports_count": len(scan_data.get("open_ports", [])),
        "firmware_age_days": scan_data.get("firmware_age_days", 0),
        "failed_login_count": scan_data.get("failed_login_count", 0),
        "traffic_anomaly_score": scan_data.get("traffic_anomaly_score", 0.0),
        "shodan_exposure": scan_data.get("shodan_exposure", 0.0),
    }


def extract_vulnerability_features(vuln_data: Dict[str, Any]) -> Dict[str, float]:
    """Extract vulnerability-related features."""
    cves = vuln_data.get("cve_list", [])
    cvss_scores = vuln_data.get("cvss_scores", [])
    
    return {
        "vuln_count": len(cves),
        "cvss_max_score": max(cvss_scores) if cvss_scores else 0.0,
        "cvss_avg_score": sum(cvss_scores) / len(cvss_scores) if cvss_scores else 0.0,
        "exploitability_score": vuln_data.get("exploitability_score", 0.0),
    }


def extract_categorical_features(device_data: Dict[str, Any]) -> Dict[str, str]:
    """Extract categorical features."""
    return {
        "product": device_data.get("product", "Unknown"),
        "os": device_data.get("os", "Unknown"),
        "protocol": device_data.get("protocol", "unknown"),
        "country": device_data.get("country", "Unknown"),
        "isp": device_data.get("isp", "Unknown"),
    }


def build_complete_feature_vector(device_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build complete feature vector for ML models.
    
    Args:
        device_data: Complete device data with scan_results and vulnerabilities
    
    Returns:
        Feature dictionary ready for ML models
    """
    scan = device_data.get("scan_results", {})
    vulns = device_data.get("vulnerabilities", {})
    
    features = {}
    features.update(extract_numeric_features(scan))
    features.update(extract_vulnerability_features(vulns))
    features.update(extract_categorical_features(device_data))
    
    # Add boolean features
    features["default_password"] = int(scan.get("default_password", False))
    features["encryption_enabled"] = int(scan.get("encryption_enabled", False))
    
    # Add list features as comma-separated strings
    tags = scan.get("tags", [])
    features["tags"] = ",".join(tags) if isinstance(tags, list) else str(tags)
    
    return features
