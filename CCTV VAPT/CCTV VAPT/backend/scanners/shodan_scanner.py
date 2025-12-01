"""Real Shodan API integration for global CCTV/DVR device discovery."""

import os
import logging
from typing import List, Dict, Any, Optional
import shodan

logger = logging.getLogger(__name__)


class ShodanScanner:
    """Shodan API scanner for discovering CCTV/DVR devices globally."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize Shodan scanner with API key."""
        self.api_key = api_key or os.getenv("SHODAN_API_KEY")
        if not self.api_key:
            raise ValueError("Shodan API key not found. Set SHODAN_API_KEY environment variable.")
        
        self.api = shodan.Shodan(self.api_key)
        logger.info("Shodan scanner initialized")
    
    def build_cctv_query(
        self,
        country: Optional[str] = None,
        vendor: Optional[str] = None,
        model: Optional[str] = None
    ) -> str:
        """Build Shodan query for CCTV/DVR devices.
        
        Args:
            country: Country code (e.g., "IN", "US", "JP")
            vendor: Vendor name (e.g., "Hikvision", "Dahua")
            model: Model name
        
        Returns:
            Shodan query string
        """
        # Vendor-specific queries
        vendor_queries = {
            "hikvision": 'product:"Hikvision"',
            "dahua": 'product:"Dahua"',
            "axis": 'product:"AXIS"',
            "uniview": 'product:"Uniview"',
            "foscam": 'product:"Foscam"',
        }
        
        # Build query parts
        query_parts = []
        
        # Add vendor filter (most important)
        if vendor:
            vendor_lower = vendor.lower()
            if vendor_lower in vendor_queries:
                query_parts.append(vendor_queries[vendor_lower])
            else:
                query_parts.append(f'product:"{vendor}"')
        
        # Add model filter only if provided (optional)
        # Make it less strict - search in product or banner
        if model:
            query_parts.append(f'"{model}"')
        
        # If no vendor/model, search for generic CCTV devices
        if not vendor and not model:
            query_parts.append('(port:554 OR port:37777 OR product:"camera" OR product:"DVR")')
        
        # Add country filter (convert name to code)
        if country:
            from utils.country_codes import normalize_country
            country_code = normalize_country(country)
            if country_code and len(country_code) == 2:
                query_parts.append(f'country:{country_code}')
                logger.info(f"Country filter: '{country}' -> '{country_code}'")
        
        # Join with spaces (Shodan uses implicit AND)
        query = ' '.join(query_parts)
        
        # If query is empty, default to basic CCTV search
        if not query.strip():
            query = 'port:554 OR port:37777'
        
        logger.info(f"Built Shodan query: {query}")
        print(f"[SHODAN] Query built: {query}")
        return query
    
    def search_devices(
        self,
        country: Optional[str] = None,
        vendor: Optional[str] = None,
        model: Optional[str] = None,
        max_results: int = 100
    ) -> List[Dict[str, Any]]:
        """Search for CCTV/DVR devices using Shodan API.
        
        Args:
            country: Country code filter
            vendor: Vendor name filter
            model: Model name filter
            max_results: Maximum number of results to return
        
        Returns:
            List of discovered devices
        """
        query = self.build_cctv_query(country, vendor, model)
        devices = []
        
        try:
            # Shodan search with pagination
            logger.info(f"Searching Shodan for: '{query}' (max: {max_results})")
            print(f"[DEBUG] Shodan Query: {query}")
            
            # First, check API info
            try:
                api_info = self.api.info()
                print(f"[API INFO] Plan: {api_info.get('plan', 'unknown')}")
                print(f"[API INFO] Query Credits: {api_info.get('query_credits', 0)}")
                print(f"[API INFO] Scan Credits: {api_info.get('scan_credits', 0)}")
            except Exception as e:
                print(f"[WARNING] Could not fetch API info: {e}")
            
            # Use cursor-based pagination for better results
            page = 1
            results_fetched = 0
            
            while results_fetched < max_results:
                try:
                    # Search with page parameter
                    print(f"[DEBUG] Searching page {page}...")
                    results = self.api.search(query, page=page)
                    
                    total_available = results.get('total', 0)
                    print(f"[DEBUG] Shodan returned: {total_available} total results available")
                    print(f"[DEBUG] Matches in this page: {len(results.get('matches', []))}")
                    
                    if not results['matches']:
                        logger.info(f"No more results found at page {page}")
                        if page == 1 and total_available == 0:
                            print(f"[INFO] No devices found for query: {query}")
                            print(f"[SUGGESTION] Possible reasons:")
                            print(f"  - Free API key may have limited search access")
                            print(f"  - Query returned 0 results (try broader search)")
                            print(f"  - API credits exhausted")
                            print(f"[SUGGESTION] Try:")
                            print(f"  - Upgrade Shodan API plan for full access")
                            print(f"  - Try simpler query: 'port:554' or 'Hikvision'")
                            print(f"  - Check API credits at https://account.shodan.io/")
                        break
                    
                    logger.info(f"Page {page}: Found {len(results['matches'])} results (total: {total_available})")
                    
                    # Process each result
                    for match in results['matches']:
                        if results_fetched >= max_results:
                            break
                        
                        device = self._parse_shodan_result(match)
                        devices.append(device)
                        results_fetched += 1
                    
                    # Check if we've fetched all available results
                    if results_fetched >= total_available:
                        break
                    
                    page += 1
                    
                except shodan.APIError as e:
                    logger.error(f"Shodan API error on page {page}: {e}")
                    print(f"[ERROR] Shodan API Error: {e}")
                    print(f"[SUGGESTION] This might be due to:")
                    print(f"  - Invalid query syntax")
                    print(f"  - API rate limit exceeded")
                    print(f"  - Invalid API key")
                    break
            
            logger.info(f"Total devices found: {len(devices)}")
            print(f"[RESULT] Successfully retrieved {len(devices)} devices")
            
        except shodan.APIError as e:
            logger.error(f"Shodan API error: {e}")
            raise Exception(f"Shodan search failed: {str(e)}")
        
        return devices
    
    def _parse_shodan_result(self, match: Dict[str, Any]) -> Dict[str, Any]:
        """Parse Shodan result into standardized device format.
        
        Args:
            match: Raw Shodan match result
        
        Returns:
            Standardized device dictionary
        """
        # Extract location data
        location = match.get('location', {})
        
        # Extract product information
        product = match.get('product', 'Unknown Device')
        version = match.get('version', 'Unknown')
        
        # Extract port information
        port = match.get('port', 80)
        
        # Build device object
        device = {
            'ip_address': match.get('ip_str', '0.0.0.0'),
            'port': port,
            'product': product,
            'version': version,
            'os': match.get('os', 'Unknown'),
            'country': location.get('country_name', 'Unknown'),
            'country_code': location.get('country_code', 'XX'),
            'city': location.get('city', 'Unknown'),
            'latitude': location.get('latitude'),
            'longitude': location.get('longitude'),
            'isp': match.get('isp', 'Unknown'),
            'org': match.get('org', 'Unknown'),
            'asn': match.get('asn', 'Unknown'),
            'hostnames': match.get('hostnames', []),
            'domains': match.get('domains', []),
            'timestamp': match.get('timestamp', ''),
            
            # Scan results
            'scan_results': {
                'open_ports': [port],
                'open_ports_count': 1,
                'services': [match.get('transport', 'tcp')],
                'protocol': self._detect_protocol(port, match.get('data', '')),
                'banner': match.get('data', '')[:200],  # First 200 chars
                'tags': match.get('tags', []),
                'vulns': list(match.get('vulns', {}).keys()) if match.get('vulns') else [],
                
                # Security indicators
                'shodan_exposure': self._calculate_exposure_score(match),
                'default_password': self._check_default_creds(match),
                'encryption_enabled': self._check_encryption(match),
                'firmware_age_days': 365,  # Default, would need CVE lookup for real value
            },
            
            # Raw Shodan data for reference
            'shodan_data': {
                'module': match.get('_shodan', {}).get('module'),
                'crawler': match.get('_shodan', {}).get('crawler'),
                'opts': match.get('opts', {}),
            }
        }
        
        return device
    
    def _detect_protocol(self, port: int, banner: str) -> str:
        """Detect protocol based on port and banner."""
        if port == 554 or 'rtsp' in banner.lower():
            return 'rtsp'
        elif port in [80, 8000, 8080, 443]:
            return 'http'
        elif port == 37777:
            return 'dvr'
        elif port == 23:
            return 'telnet'
        elif port == 22:
            return 'ssh'
        else:
            return 'unknown'
    
    def _calculate_exposure_score(self, match: Dict[str, Any]) -> float:
        """Calculate exposure score based on Shodan data."""
        score = 0.5  # Base score
        
        # Increase score for known vulnerabilities
        if match.get('vulns'):
            score += 0.3
        
        # Increase score for default credentials indicators
        data = match.get('data', '').lower()
        if 'admin' in data or 'default' in data:
            score += 0.1
        
        # Increase score for unencrypted protocols
        if match.get('port') in [23, 80, 554]:
            score += 0.1
        
        return min(score, 1.0)
    
    def _check_default_creds(self, match: Dict[str, Any]) -> bool:
        """Check for indicators of default credentials."""
        data = match.get('data', '').lower()
        indicators = ['default password', 'admin/admin', 'unauthorized']
        return any(ind in data for ind in indicators)
    
    def _check_encryption(self, match: Dict[str, Any]) -> bool:
        """Check if encryption is enabled."""
        port = match.get('port', 0)
        ssl = match.get('ssl', {})
        
        # HTTPS or other encrypted ports
        if port in [443, 8443] or ssl:
            return True
        
        return False
    
    def get_api_info(self) -> Dict[str, Any]:
        """Get Shodan API account information."""
        try:
            info = self.api.info()
            return {
                'query_credits': info.get('query_credits', 0),
                'scan_credits': info.get('scan_credits', 0),
                'plan': info.get('plan', 'unknown'),
            }
        except shodan.APIError as e:
            logger.error(f"Failed to get API info: {e}")
            return {}


# Singleton instance
_shodan_scanner = None


def get_shodan_scanner() -> ShodanScanner:
    """Get or create Shodan scanner instance."""
    global _shodan_scanner
    if _shodan_scanner is None:
        _shodan_scanner = ShodanScanner()
    return _shodan_scanner
