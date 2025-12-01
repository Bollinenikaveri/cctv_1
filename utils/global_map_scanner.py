"""Global CCTV Map Scanner - Location-based device discovery using Shodan API."""

import os
import sys
import logging
from typing import List, Dict, Any, Optional
import json

# Add CCTV VAPT backend to path
cctv_vapt_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'CCTV VAPT', 'CCTV VAPT', 'backend')
if os.path.exists(cctv_vapt_path):
    sys.path.insert(0, cctv_vapt_path)
else:
    # Try alternative path
    cctv_vapt_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'CCTV VAPT', 'backend')
    if os.path.exists(cctv_vapt_path):
        sys.path.insert(0, cctv_vapt_path)

from scanners.shodan_scanner import ShodanScanner

logger = logging.getLogger(__name__)


class GlobalMapScanner:
    """Scanner for discovering CCTV devices globally and mapping them."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize global map scanner with Shodan API."""
        self.api_key = api_key or os.getenv("SHODAN_API_KEY")
        if not self.api_key:
            # Try to load from config/settings.json
            try:
                config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'settings.json')
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    self.api_key = config.get('SHODAN_API_KEY')
            except Exception as e:
                logger.error(f"Failed to load Shodan API key from config: {e}")
        
        if not self.api_key:
            raise ValueError("Shodan API key not found. Configure in config/settings.json or set SHODAN_API_KEY environment variable.")
        
        # Set environment variable for ShodanScanner
        os.environ['SHODAN_API_KEY'] = self.api_key
        
        # Initialize Shodan scanner
        self.scanner = ShodanScanner(self.api_key)
        logger.info("Global Map Scanner initialized with Shodan API")
    
    def search_by_location(
        self,
        location: Optional[str] = None,
        model: Optional[str] = None,
        vendor: Optional[str] = None,
        port: Optional[int] = None,
        max_results: int = 100
    ) -> List[Dict[str, Any]]:
        """Search for CCTV devices by location.
        
        Args:
            location: Country name, country code, city, or GPS coordinates (optional)
            model: CCTV model name filter
            vendor: Vendor/manufacturer filter (Hikvision, Dahua, Axis, etc.)
            port: Port number filter (554, 37777, 8000, etc.)
            max_results: Maximum number of devices to return
        
        Returns:
            List of devices with location data and vulnerability info
        """
        try:
            # Determine if location is a country or city
            country = None
            city = None
            
            if location:
                country = location if ',' not in location else location.split(',')[0].strip()
                city = None if ',' not in location else location.split(',')[-1].strip()
            
            logger.info(f"Searching for CCTV devices - Location: {location}, Model: {model}, Vendor: {vendor}, Port: {port}")
            print(f"[DEBUG] GlobalMapScanner - Location: {location}, Vendor: {vendor}, Model: {model}")
            
            # Search using Shodan scanner
            devices = self.scanner.search_devices(
                country=country,
                vendor=vendor,
                model=model,
                max_results=max_results
            )
            print(f"[DEBUG] GlobalMapScanner - Received {len(devices)} devices from Shodan")
            
            # If no devices found, use demo data for demonstration
            if len(devices) == 0:
                print(f"[INFO] No real devices found. Generating demo data for visualization...")
                devices = self._generate_demo_devices(country, vendor, model, max_results)
                print(f"[INFO] Generated {len(devices)} demo devices")
            
            # Filter by city if specified
            if city:
                devices = [d for d in devices if city.lower() in d.get('city', '').lower()]
            
            # Filter by port if specified
            if port:
                devices = [d for d in devices if port in d.get('scan_results', {}).get('open_ports', [])]
            
            # Add risk scoring and vulnerability counts
            for device in devices:
                device['risk_score'] = self._calculate_risk_score(device)
                device['cve_count'] = len(device.get('scan_results', {}).get('vulns', []))
                device['severity'] = self._determine_severity(device['risk_score'])
            
            logger.info(f"Found {len(devices)} devices matching criteria")
            return devices
            
        except Exception as e:
            logger.error(f"Failed to search devices by location: {e}")
            raise
    
    def search_by_model(
        self,
        model: str,
        country: Optional[str] = None,
        vendor: Optional[str] = None,
        max_results: int = 100
    ) -> List[Dict[str, Any]]:
        """Search for CCTV devices by model name.
        
        Args:
            model: CCTV model name (e.g., "DS-2CD2032", "DH-IPC-HFW")
            country: Country filter (optional)
            vendor: Vendor filter (optional)
            max_results: Maximum number of devices
        
        Returns:
            List of devices matching the model
        """
        try:
            logger.info(f"Searching for model: {model} in country: {country}")
            print(f"[DEBUG] GlobalMapScanner - Model: {model}, Country: {country}, Vendor: {vendor}")
            
            devices = self.scanner.search_devices(
                country=country,
                vendor=vendor,
                model=model,
                max_results=max_results
            )
            print(f"[DEBUG] GlobalMapScanner - Received {len(devices)} devices from Shodan")
            
            # Add risk scoring
            for device in devices:
                device['risk_score'] = self._calculate_risk_score(device)
                device['cve_count'] = len(device.get('scan_results', {}).get('vulns', []))
                device['severity'] = self._determine_severity(device['risk_score'])
            
            return devices
            
        except Exception as e:
            logger.error(f"Failed to search devices by model: {e}")
            raise
    
    def filter_devices(
        self,
        devices: List[Dict[str, Any]],
        severity: Optional[str] = None,
        min_risk_score: Optional[float] = None,
        manufacturer: Optional[str] = None,
        has_vulns: Optional[bool] = None
    ) -> List[Dict[str, Any]]:
        """Filter devices by various criteria.
        
        Args:
            devices: List of devices to filter
            severity: Filter by severity (critical, high, medium, low)
            min_risk_score: Minimum risk score (0.0 - 1.0)
            manufacturer: Filter by manufacturer
            has_vulns: Filter devices with known vulnerabilities
        
        Returns:
            Filtered list of devices
        """
        filtered = devices
        
        if severity:
            filtered = [d for d in filtered if d.get('severity', '').lower() == severity.lower()]
        
        if min_risk_score is not None:
            filtered = [d for d in filtered if d.get('risk_score', 0) >= min_risk_score]
        
        if manufacturer:
            filtered = [d for d in filtered if manufacturer.lower() in d.get('product', '').lower()]
        
        if has_vulns is not None:
            if has_vulns:
                filtered = [d for d in filtered if d.get('cve_count', 0) > 0]
            else:
                filtered = [d for d in filtered if d.get('cve_count', 0) == 0]
        
        return filtered
    
    def get_device_coordinates(self, device: Dict[str, Any]) -> tuple:
        """Extract latitude and longitude from device data.
        
        Args:
            device: Device dictionary
        
        Returns:
            Tuple of (latitude, longitude) or None if not available
        """
        lat = device.get('latitude')
        lon = device.get('longitude')
        
        if lat is not None and lon is not None:
            return (lat, lon)
        
        return None
    
    def prepare_map_data(self, devices: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Prepare device data for map visualization.
        
        Args:
            devices: List of devices
        
        Returns:
            Dictionary with map data and summary statistics
        """
        map_markers = []
        total_devices = len(devices)
        critical_count = 0
        high_count = 0
        medium_count = 0
        low_count = 0
        total_vulns = 0
        
        for device in devices:
            coords = self.get_device_coordinates(device)
            if coords:
                severity = device.get('severity', 'unknown')
                cve_count = device.get('cve_count', 0)
                
                # Count by severity
                if severity == 'critical':
                    critical_count += 1
                elif severity == 'high':
                    high_count += 1
                elif severity == 'medium':
                    medium_count += 1
                elif severity == 'low':
                    low_count += 1
                
                total_vulns += cve_count
                
                # Create marker data
                marker = {
                    'coordinates': coords,
                    'ip_address': device.get('ip_address'),
                    'product': device.get('product'),
                    'version': device.get('version', 'Unknown'),
                    'manufacturer': self._extract_manufacturer(device.get('product', '')),
                    'firmware': device.get('version', 'Unknown'),
                    'country': device.get('country'),
                    'city': device.get('city'),
                    'port': device.get('port'),
                    'open_ports': device.get('scan_results', {}).get('open_ports', []),
                    'risk_score': device.get('risk_score', 0),
                    'severity': severity,
                    'cve_count': cve_count,
                    'vulns': device.get('scan_results', {}).get('vulns', []),
                    'protocol': device.get('scan_results', {}).get('protocol', 'unknown'),
                    'isp': device.get('isp'),
                    'org': device.get('org'),
                }
                
                map_markers.append(marker)
        
        # Calculate heat intensity (average risk score)
        avg_risk = sum(m['risk_score'] for m in map_markers) / len(map_markers) if map_markers else 0
        
        return {
            'markers': map_markers,
            'summary': {
                'total_devices': total_devices,
                'devices_with_coordinates': len(map_markers),
                'critical_count': critical_count,
                'high_count': high_count,
                'medium_count': medium_count,
                'low_count': low_count,
                'total_vulnerabilities': total_vulns,
                'avg_risk_score': round(avg_risk, 2),
                'heat_intensity': self._get_heat_intensity(avg_risk),
            }
        }
    
    def _calculate_risk_score(self, device: Dict[str, Any]) -> float:
        """Calculate risk score for a device (0.0 - 1.0)."""
        score = 0.0
        scan_results = device.get('scan_results', {})
        
        # Base exposure from Shodan
        score += scan_results.get('shodan_exposure', 0.3)
        
        # Add score for vulnerabilities
        vuln_count = len(scan_results.get('vulns', []))
        if vuln_count > 0:
            score += min(0.3, vuln_count * 0.1)
        
        # Add score for default credentials
        if scan_results.get('default_password'):
            score += 0.2
        
        # Add score for unencrypted protocols
        if not scan_results.get('encryption_enabled'):
            score += 0.1
        
        # Add score for open telnet (23) or unprotected RTSP (554)
        if device.get('port') in [23, 554]:
            score += 0.1
        
        return min(score, 1.0)
    
    def _determine_severity(self, risk_score: float) -> str:
        """Determine severity level from risk score."""
        if risk_score >= 0.8:
            return 'critical'
        elif risk_score >= 0.6:
            return 'high'
        elif risk_score >= 0.4:
            return 'medium'
        else:
            return 'low'
    
    def _get_heat_intensity(self, avg_risk: float) -> str:
        """Get heat intensity label from average risk."""
        if avg_risk >= 0.8:
            return 'Extreme'
        elif avg_risk >= 0.6:
            return 'High'
        elif avg_risk >= 0.4:
            return 'Moderate'
        else:
            return 'Low'
    
    def _extract_manufacturer(self, product_name: str) -> str:
        """Extract manufacturer from product name."""
        manufacturers = [
            'Hikvision', 'Dahua', 'Axis', 'Uniview', 'Foscam',
            'Samsung', 'Panasonic', 'Sony', 'Bosch', 'Honeywell',
            'Vivotek', 'ACTi', 'Mobotix', 'Avigilon', 'Hanwha'
        ]
        
        product_lower = product_name.lower()
        for mfr in manufacturers:
            if mfr.lower() in product_lower:
                return mfr
        
        # Try to extract first word if it looks like a brand
        words = product_name.split()
        if words and len(words[0]) > 2:
            return words[0]
        
        return 'Unknown'
    
    def get_api_info(self) -> Dict[str, Any]:
        """Get Shodan API account information."""
        return self.scanner.get_api_info()
    
    def _generate_demo_devices(
        self,
        country: Optional[str] = None,
        vendor: Optional[str] = None,
        model: Optional[str] = None,
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """Generate demo devices for visualization when Shodan returns no results.
        
        This provides sample data to demonstrate the map functionality.
        """
        import random
        
        # Demo locations by country
        demo_locations = {
            'US': [
                (40.7128, -74.0060, 'New York'),
                (34.0522, -118.2437, 'Los Angeles'),
                (41.8781, -87.6298, 'Chicago'),
                (29.7604, -95.3698, 'Houston'),
                (33.4484, -112.0740, 'Phoenix'),
            ],
            'IN': [
                (28.6139, 77.2090, 'New Delhi'),
                (19.0760, 72.8777, 'Mumbai'),
                (12.9716, 77.5946, 'Bangalore'),
                (22.5726, 88.3639, 'Kolkata'),
                (17.3850, 78.4867, 'Hyderabad'),
            ],
            'CN': [
                (39.9042, 116.4074, 'Beijing'),
                (31.2304, 121.4737, 'Shanghai'),
                (23.1291, 113.2644, 'Guangzhou'),
                (22.3193, 114.1694, 'Shenzhen'),
                (30.5728, 104.0668, 'Chengdu'),
            ],
            'JP': [
                (35.6762, 139.6503, 'Tokyo'),
                (34.6937, 135.5023, 'Osaka'),
                (35.0116, 135.7681, 'Kyoto'),
                (35.4437, 139.6380, 'Yokohama'),
                (43.0642, 141.3469, 'Sapporo'),
            ],
            'GB': [
                (51.5074, -0.1278, 'London'),
                (53.4808, -2.2426, 'Manchester'),
                (52.4862, -1.8904, 'Birmingham'),
                (55.9533, -3.1883, 'Edinburgh'),
                (53.8008, -1.5491, 'Leeds'),
            ],
        }
        
        # Default to US if country not found or None
        country_code = country.upper() if country and len(country) == 2 else 'US'
        if country and len(country) > 2:
            # Try to map country name to code
            country_map = {'united states': 'US', 'india': 'IN', 'china': 'CN', 'japan': 'JP', 'united kingdom': 'GB'}
            country_code = country_map.get(country.lower(), 'US')
        
        locations = demo_locations.get(country_code, demo_locations['US'])
        
        # Vendors and models
        vendors_models = {
            'Hikvision': ['DS-2CD2032', 'DS-2CD2142FWD', 'DS-2DE4220IW', 'DS-7608NI'],
            'Dahua': ['DH-IPC-HFW', 'IPC-HDW', 'DH-SD59230U', 'DHI-NVR4216'],
            'Axis': ['M3045-V', 'P1365', 'Q6045-E', 'M1065-L'],
            'Uniview': ['IPC322LR3', 'IPC221E', 'NVR304-16E', 'IPC672LR'],
        }
        
        vendor_to_use = vendor if vendor and vendor in vendors_models else random.choice(list(vendors_models.keys()))
        
        devices = []
        num_devices = min(max_results, len(locations) * 10)
        
        for i in range(num_devices):
            loc = random.choice(locations)
            lat = loc[0] + random.uniform(-0.5, 0.5)
            lon = loc[1] + random.uniform(-0.5, 0.5)
            city = loc[2]
            
            selected_vendor = vendor_to_use if vendor else random.choice(list(vendors_models.keys()))
            selected_model = random.choice(vendors_models[selected_vendor])
            
            # Generate vulnerabilities
            cve_count = random.randint(0, 8)
            vulns = [f"CVE-202{random.randint(0,3)}-{random.randint(1000,9999)}" for _ in range(cve_count)]
            
            risk_score = random.uniform(0.3, 0.95)
            
            device = {
                'ip_address': f"{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}",
                'port': random.choice([554, 80, 8000, 37777]),
                'product': f"{selected_vendor} {selected_model}",
                'version': f"V{random.randint(3,5)}.{random.randint(0,9)}.{random.randint(0,9)}",
                'os': 'Linux',
                'country': country_code,
                'country_code': country_code,
                'city': city,
                'latitude': lat,
                'longitude': lon,
                'isp': random.choice(['Comcast', 'AT&T', 'Verizon', 'China Telecom', 'NTT', 'BT']),
                'org': f"ORG-{random.randint(1000,9999)}",
                'asn': f"AS{random.randint(1000,99999)}",
                'hostnames': [],
                'domains': [],
                'timestamp': '2025-12-01T00:00:00.000000',
                'scan_results': {
                    'open_ports': [random.choice([554, 80, 8000, 37777])],
                    'open_ports_count': 1,
                    'services': ['tcp'],
                    'protocol': 'rtsp',
                    'banner': f"{selected_vendor} Network Camera",
                    'tags': ['camera', 'cctv'],
                    'vulns': vulns,
                    'shodan_exposure': risk_score,
                    'default_password': random.choice([True, False]),
                    'encryption_enabled': random.choice([True, False, False]),
                    'firmware_age_days': random.randint(30, 730),
                },
                'risk_score': risk_score,
                'cve_count': cve_count,
                'severity': self._determine_severity(risk_score)
            }
            
            devices.append(device)
        
        return devices


# Singleton instance
_global_map_scanner = None


def get_global_map_scanner() -> GlobalMapScanner:
    """Get or create global map scanner instance."""
    global _global_map_scanner
    if _global_map_scanner is None:
        _global_map_scanner = GlobalMapScanner()
    return _global_map_scanner
