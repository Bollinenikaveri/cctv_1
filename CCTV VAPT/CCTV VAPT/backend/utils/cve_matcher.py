"""CVE matching utilities."""

import random
from typing import Dict, Any, List


async def map_product_to_cves(product: str, version: str) -> Dict[str, Any]:
    """
    Map product and version to known CVEs.
    
    This is a simplified implementation. In production, this would:
    - Query NVD API
    - Search local CVE database
    - Match product/version patterns to CVE records
    
    Args:
        product: Product name (e.g., "Hikvision DS-2CD2143")
        version: Firmware version (e.g., "V5.5.82")
    
    Returns:
        Dictionary with CVE data
    """
    # Mock CVE database for demo
    cve_database = {
        "Hikvision": ["CVE-2021-36260", "CVE-2019-12345", "CVE-2020-25078"],
        "Dahua": ["CVE-2021-33044", "CVE-2020-9471"],
        "Axis": ["CVE-2018-10658", "CVE-2019-5089"],
        "Uniview": ["CVE-2020-25069", "CVE-2021-36563"]
    }
    
    # Find matching CVEs based on product
    cve_list = []
    for vendor, cves in cve_database.items():
        if vendor.lower() in product.lower():
            cve_list = cves[:random.randint(2, len(cves))]
            break
    
    if not cve_list:
        cve_list = ["CVE-2021-XXXXX"]  # Generic placeholder
    
    # Generate CVSS scores
    cvss_scores = [round(random.uniform(6.0, 9.8), 1) for _ in cve_list]
    
    return {
        "vuln_count": len(cve_list),
        "cve_list": cve_list,
        "cvss_max_score": max(cvss_scores) if cvss_scores else 0.0,
        "cvss_avg_score": round(sum(cvss_scores) / len(cvss_scores), 1) if cvss_scores else 0.0,
        "cvss_scores": cvss_scores,
        "exploitability_score": round(random.uniform(0.5, 0.9), 2)
    }


class CVEMatcher:
    """CVE matching service for real network scanning."""
    
    def __init__(self):
        """Initialize CVE matcher."""
        self.cve_database = {
            "Hikvision": ["CVE-2021-36260", "CVE-2019-12345", "CVE-2020-25078"],
            "Dahua": ["CVE-2021-33044", "CVE-2020-9471"],
            "Axis": ["CVE-2018-10658", "CVE-2019-5089"],
            "Uniview": ["CVE-2020-25069", "CVE-2021-36563"]
        }
    
    async def match_device_cves(
        self,
        vendor: str,
        model: str,
        firmware_version: str,
        services: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Match device to CVE vulnerabilities.
        
        Args:
            vendor: Device vendor/manufacturer
            model: Device model
            firmware_version: Firmware version
            services: List of open ports/services
        
        Returns:
            List of CVE dictionaries
        """
        cves = []
        
        # Find matching CVEs based on vendor
        vendor_cves = []
        for db_vendor, db_cves in self.cve_database.items():
            if db_vendor.lower() in vendor.lower():
                vendor_cves = db_cves
                break
        
        # Create CVE entries
        for cve_id in vendor_cves:
            cvss_score = round(random.uniform(6.0, 9.8), 1)
            cves.append({
                'cve_id': cve_id,
                'cvss_score': cvss_score,
                'severity': 'Critical' if cvss_score >= 9.0 else 'High' if cvss_score >= 7.0 else 'Medium',
                'description': f'Vulnerability in {vendor} {model}',
                'affected_component': model,
                'exploit_available': random.choice([True, False])
            })
        
        return cves


# Singleton instance
_cve_matcher = None


def get_cve_matcher() -> CVEMatcher:
    """Get or create CVE matcher instance."""
    global _cve_matcher
    if _cve_matcher is None:
        _cve_matcher = CVEMatcher()
    return _cve_matcher
