"""
CVE Vulnerability Fetcher
Integrates with NVD API to fetch real CVE data for CCTV devices
"""

import requests
import time
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import json
import os

# NVD API Configuration
NVD_API_BASE = "https://services.nvd.nist.gov/rest/json/cves/2.0"
REQUEST_DELAY = 6  # seconds between requests (NVD rate limit: 5 requests per 30 seconds without API key)

# CCTV-related keywords for filtering CVEs
CCTV_KEYWORDS = [
    'camera', 'cctv', 'dvr', 'nvr', 'surveillance', 'ipcam', 'ip camera',
    'hikvision', 'dahua', 'axis', 'vivotek', 'foscam', 'panasonic',
    'sony', 'bosch', 'cp plus', 'cpplus', 'video surveillance',
    'rtsp', 'onvif', 'video recorder', 'security camera'
]

# Cache directory
CACHE_DIR = os.path.join(os.path.dirname(__file__), 'cve_cache')
os.makedirs(CACHE_DIR, exist_ok=True)


class CVEFetcher:
    """Fetches CVE data from NVD API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize CVE fetcher
        
        Args:
            api_key: Optional NVD API key for higher rate limits
        """
        self.api_key = api_key
        self.session = requests.Session()
        if api_key:
            self.session.headers.update({'apiKey': api_key})
            self.request_delay = 0.6  # With API key: 50 requests per 30 seconds
        else:
            self.request_delay = REQUEST_DELAY
    
    def fetch_cves_for_vendor(self, vendor: str, product: Optional[str] = None, 
                             max_results: int = 100) -> List[Dict]:
        """
        Fetch CVEs for specific vendor/product
        
        Args:
            vendor: Vendor name (e.g., 'hikvision', 'dahua')
            product: Optional product name
            max_results: Maximum number of results to return
            
        Returns:
            List of CVE dictionaries
        """
        # Check cache first
        cache_key = f"{vendor}_{product or 'all'}".lower().replace(' ', '_')
        cached_cves = self._get_from_cache(cache_key)
        if cached_cves:
            print(f"[*] Using cached CVEs for {vendor}")
            return cached_cves[:max_results]
        
        print(f"[*] Fetching CVEs for vendor: {vendor}" + (f", product: {product}" if product else ""))
        
        params = {
            'keywordSearch': vendor,
            'resultsPerPage': min(max_results, 2000)  # NVD max is 2000
        }
        
        if product:
            params['keywordSearch'] += f" {product}"
        
        try:
            time.sleep(self.request_delay)
            response = self.session.get(NVD_API_BASE, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            vulnerabilities = data.get('vulnerabilities', [])
            
            # Process CVEs
            cves = []
            for vuln in vulnerabilities:
                cve_data = vuln.get('cve', {})
                cve_id = cve_data.get('id', '')
                
                # Extract description
                descriptions = cve_data.get('descriptions', [])
                description = ''
                for desc in descriptions:
                    if desc.get('lang') == 'en':
                        description = desc.get('value', '')
                        break
                
                # Check if it's CCTV-related
                if not self._is_cctv_related(description):
                    continue
                
                # Extract CVSS score
                metrics = cve_data.get('metrics', {})
                cvss_score = 0.0
                severity = 'UNKNOWN'
                
                # Try CVSS v3.1 first, then v3.0, then v2.0
                for version in ['cvssMetricV31', 'cvssMetricV30', 'cvssMetricV2']:
                    if version in metrics and metrics[version]:
                        metric = metrics[version][0]
                        if version.startswith('cvssMetricV3'):
                            cvss_data = metric.get('cvssData', {})
                            cvss_score = cvss_data.get('baseScore', 0.0)
                            severity = cvss_data.get('baseSeverity', 'UNKNOWN')
                        else:  # v2
                            cvss_data = metric.get('cvssData', {})
                            cvss_score = cvss_data.get('baseScore', 0.0)
                            severity = metric.get('baseSeverity', 'UNKNOWN')
                        break
                
                # Extract published date
                published = cve_data.get('published', '')
                
                # Extract references
                references = []
                for ref in cve_data.get('references', [])[:5]:  # Limit to 5 refs
                    references.append({
                        'url': ref.get('url', ''),
                        'source': ref.get('source', '')
                    })
                
                cves.append({
                    'cve_id': cve_id,
                    'description': description,
                    'cvss_score': cvss_score,
                    'severity': severity,
                    'published_date': published,
                    'references': references,
                    'vendor': vendor,
                    'product': product or 'Various'
                })
            
            print(f"[+] Found {len(cves)} CCTV-related CVEs for {vendor}")
            
            # Cache results
            self._save_to_cache(cache_key, cves)
            
            return cves[:max_results]
            
        except requests.exceptions.RequestException as e:
            print(f"[!] Error fetching CVEs: {e}")
            return []
    
    def fetch_recent_cctv_cves(self, days: int = 365, max_results: int = 200) -> List[Dict]:
        """
        Fetch recent CCTV-related CVEs
        
        Args:
            days: Number of days to look back
            max_results: Maximum results to return
            
        Returns:
            List of recent CVE dictionaries
        """
        cache_key = f"recent_{days}days"
        cached_cves = self._get_from_cache(cache_key)
        if cached_cves:
            print(f"[*] Using cached recent CVEs")
            return cached_cves[:max_results]
        
        print(f"[*] Fetching CCTV CVEs from last {days} days")
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        params = {
            'pubStartDate': start_date.strftime('%Y-%m-%dT00:00:00.000'),
            'pubEndDate': end_date.strftime('%Y-%m-%dT23:59:59.999'),
            'resultsPerPage': 2000  # Max allowed
        }
        
        all_cves = []
        
        # Search for each CCTV keyword
        for keyword in ['camera', 'surveillance', 'dvr', 'nvr', 'hikvision', 'dahua']:
            try:
                params['keywordSearch'] = keyword
                time.sleep(self.request_delay)
                
                response = self.session.get(NVD_API_BASE, params=params, timeout=30)
                response.raise_for_status()
                
                data = response.json()
                vulnerabilities = data.get('vulnerabilities', [])
                
                for vuln in vulnerabilities:
                    cve_data = vuln.get('cve', {})
                    cve_id = cve_data.get('id', '')
                    
                    # Skip duplicates
                    if any(c['cve_id'] == cve_id for c in all_cves):
                        continue
                    
                    # Extract description
                    descriptions = cve_data.get('descriptions', [])
                    description = ''
                    for desc in descriptions:
                        if desc.get('lang') == 'en':
                            description = desc.get('value', '')
                            break
                    
                    # Verify CCTV-related
                    if not self._is_cctv_related(description):
                        continue
                    
                    # Extract CVSS
                    metrics = cve_data.get('metrics', {})
                    cvss_score = 0.0
                    severity = 'UNKNOWN'
                    
                    for version in ['cvssMetricV31', 'cvssMetricV30', 'cvssMetricV2']:
                        if version in metrics and metrics[version]:
                            metric = metrics[version][0]
                            if version.startswith('cvssMetricV3'):
                                cvss_data = metric.get('cvssData', {})
                                cvss_score = cvss_data.get('baseScore', 0.0)
                                severity = cvss_data.get('baseSeverity', 'UNKNOWN')
                            else:
                                cvss_data = metric.get('cvssData', {})
                                cvss_score = cvss_data.get('baseScore', 0.0)
                                severity = metric.get('baseSeverity', 'UNKNOWN')
                            break
                    
                    all_cves.append({
                        'cve_id': cve_id,
                        'description': description,
                        'cvss_score': cvss_score,
                        'severity': severity,
                        'published_date': cve_data.get('published', ''),
                        'vendor': self._extract_vendor(description),
                        'product': 'CCTV/Surveillance'
                    })
                    
                    if len(all_cves) >= max_results:
                        break
                
                if len(all_cves) >= max_results:
                    break
                    
            except requests.exceptions.RequestException as e:
                print(f"[!] Error fetching CVEs for keyword '{keyword}': {e}")
                continue
        
        print(f"[+] Found {len(all_cves)} recent CCTV CVEs")
        
        # Cache results
        self._save_to_cache(cache_key, all_cves)
        
        return all_cves[:max_results]
    
    def fetch_cves_by_cpe(self, cpe_name: str, max_results: int = 50) -> List[Dict]:
        """
        Fetch CVEs by CPE (Common Platform Enumeration) name
        
        Args:
            cpe_name: CPE identifier (e.g., 'cpe:2.3:h:hikvision:ds-2cd2032-i:*:*:*:*:*:*:*:*')
            max_results: Maximum results
            
        Returns:
            List of CVEs
        """
        print(f"[*] Fetching CVEs for CPE: {cpe_name}")
        
        params = {
            'cpeName': cpe_name,
            'resultsPerPage': min(max_results, 2000)
        }
        
        try:
            time.sleep(self.request_delay)
            response = self.session.get(NVD_API_BASE, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            vulnerabilities = data.get('vulnerabilities', [])
            
            cves = []
            for vuln in vulnerabilities:
                cve_data = vuln.get('cve', {})
                
                # Extract description
                descriptions = cve_data.get('descriptions', [])
                description = ''
                for desc in descriptions:
                    if desc.get('lang') == 'en':
                        description = desc.get('value', '')
                        break
                
                # Extract CVSS
                metrics = cve_data.get('metrics', {})
                cvss_score = 0.0
                severity = 'UNKNOWN'
                
                for version in ['cvssMetricV31', 'cvssMetricV30', 'cvssMetricV2']:
                    if version in metrics and metrics[version]:
                        metric = metrics[version][0]
                        if version.startswith('cvssMetricV3'):
                            cvss_data = metric.get('cvssData', {})
                            cvss_score = cvss_data.get('baseScore', 0.0)
                            severity = cvss_data.get('baseSeverity', 'UNKNOWN')
                        else:
                            cvss_data = metric.get('cvssData', {})
                            cvss_score = cvss_data.get('baseScore', 0.0)
                            severity = metric.get('baseSeverity', 'UNKNOWN')
                        break
                
                cves.append({
                    'cve_id': cve_data.get('id', ''),
                    'description': description,
                    'cvss_score': cvss_score,
                    'severity': severity,
                    'published_date': cve_data.get('published', ''),
                    'cpe': cpe_name
                })
            
            return cves
            
        except requests.exceptions.RequestException as e:
            print(f"[!] Error fetching CVEs by CPE: {e}")
            return []
    
    def _is_cctv_related(self, text: str) -> bool:
        """Check if text is CCTV/surveillance related"""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in CCTV_KEYWORDS)
    
    def _extract_vendor(self, description: str) -> str:
        """Extract vendor name from description"""
        description_lower = description.lower()
        vendors = {
            'hikvision': 'Hikvision',
            'dahua': 'Dahua',
            'axis': 'Axis',
            'vivotek': 'Vivotek',
            'foscam': 'Foscam',
            'panasonic': 'Panasonic',
            'sony': 'Sony',
            'bosch': 'Bosch',
            'cpplus': 'CP Plus',
            'cp plus': 'CP Plus'
        }
        
        for key, value in vendors.items():
            if key in description_lower:
                return value
        
        return 'Generic'
    
    def _get_from_cache(self, cache_key: str, max_age_hours: int = 24) -> Optional[List[Dict]]:
        """Get CVEs from cache if not expired"""
        cache_file = os.path.join(CACHE_DIR, f"{cache_key}.json")
        
        if not os.path.exists(cache_file):
            return None
        
        # Check file age
        file_age = time.time() - os.path.getmtime(cache_file)
        if file_age > max_age_hours * 3600:
            return None
        
        try:
            with open(cache_file, 'r') as f:
                return json.load(f)
        except Exception:
            return None
    
    def _save_to_cache(self, cache_key: str, data: List[Dict]):
        """Save CVEs to cache"""
        cache_file = os.path.join(CACHE_DIR, f"{cache_key}.json")
        
        try:
            with open(cache_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"[!] Failed to cache CVEs: {e}")


def get_cves_for_device(manufacturer: str, model: str = None) -> List[Dict]:
    """
    Convenience function to get CVEs for a device
    
    Args:
        manufacturer: Device manufacturer
        model: Optional device model
        
    Returns:
        List of CVEs
    """
    fetcher = CVEFetcher()
    return fetcher.fetch_cves_for_vendor(manufacturer, model)


def get_recent_cctv_cves(days: int = 365) -> List[Dict]:
    """
    Get recent CCTV-related CVEs
    
    Args:
        days: Number of days to look back
        
    Returns:
        List of CVEs
    """
    fetcher = CVEFetcher()
    return fetcher.fetch_recent_cctv_cves(days)


if __name__ == "__main__":
    # Test the CVE fetcher
    print("=== Testing CVE Fetcher ===\n")
    
    # Test 1: Fetch Hikvision CVEs
    print("Test 1: Fetching Hikvision CVEs...")
    fetcher = CVEFetcher()
    hikvision_cves = fetcher.fetch_cves_for_vendor("hikvision", max_results=10)
    print(f"Found {len(hikvision_cves)} CVEs")
    if hikvision_cves:
        print(f"Example: {hikvision_cves[0]['cve_id']} - {hikvision_cves[0]['severity']}")
    
    print("\n" + "="*50 + "\n")
    
    # Test 2: Fetch recent CCTV CVEs
    print("Test 2: Fetching recent CCTV CVEs...")
    recent_cves = fetcher.fetch_recent_cctv_cves(days=180, max_results=10)
    print(f"Found {len(recent_cves)} recent CVEs")
    if recent_cves:
        print(f"Example: {recent_cves[0]['cve_id']} - {recent_cves[0]['severity']}")
