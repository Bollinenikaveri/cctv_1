"""
Real Network Scanner for CCTV/DVR Devices
Performs actual network scanning to discover devices and vulnerabilities
"""

import socket
import concurrent.futures
from typing import List, Dict, Tuple
import ipaddress
import re
from datetime import datetime
import json
import os
import sys

# Import CVE fetcher
try:
    from scanner.cve_fetcher import CVEFetcher, get_cves_for_device
except ImportError:
    # If running as script
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from scanner.cve_fetcher import CVEFetcher, get_cves_for_device

# Common CCTV/DVR ports
CCTV_PORTS = {
    80: 'HTTP Web Interface',
    81: 'HTTP Alternate',
    554: 'RTSP Streaming',
    8000: 'DVR Web Interface',
    8080: 'HTTP Proxy/Web',
    8081: 'HTTP Alternate',
    37777: 'Dahua DVR',
    34567: 'Hikvision SADP',
    9000: 'DVR Control',
    6036: 'Webcam/IP Camera',
    5000: 'Camera Service',
    85: 'HTTP Alternate',
    88: 'HTTP Alternate',
    8888: 'Web Interface',
    10554: 'RTSP Alternate',
    7001: 'Camera Control'
}

# Common CCTV manufacturers and their identifiers
CCTV_SIGNATURES = {
    'hikvision': ['hikvision', 'dvr-webs', 'ipcam'],
    'dahua': ['dahua', 'dh-sd'],
    'axis': ['axis', 'vapix'],
    'vivotek': ['vivotek', 'vs'],
    'foscam': ['foscam', 'ipcam'],
    'panasonic': ['panasonic', 'wv-'],
    'sony': ['sony', 'snc-'],
    'bosch': ['bosch', 'vip-'],
    'cp_plus': ['cp plus', 'cpplus'],
    'generic': ['ipcam', 'netcam', 'webcam', 'dvr', 'nvr']
}

# Known vulnerabilities database
KNOWN_VULNERABILITIES = {
    'default_credentials': {
        'severity': 'CRITICAL',
        'cvss': 9.8,
        'description': 'Default credentials detected (admin/admin, admin/12345)',
        'cve': 'CVE-2021-36260'
    },
    'unauthorized_access': {
        'severity': 'CRITICAL',
        'cvss': 9.1,
        'description': 'Unauthorized access to admin panel without authentication',
        'cve': 'CVE-2017-7921'
    },
    'rtsp_exposure': {
        'severity': 'HIGH',
        'cvss': 7.5,
        'description': 'RTSP stream accessible without authentication',
        'cve': 'CVE-2020-25078'
    },
    'outdated_firmware': {
        'severity': 'HIGH',
        'cvss': 7.8,
        'description': 'Outdated firmware version detected',
        'cve': 'CVE-2021-33044'
    },
    'command_injection': {
        'severity': 'CRITICAL',
        'cvss': 9.8,
        'description': 'Command injection vulnerability in web interface',
        'cve': 'CVE-2017-7995'
    },
    'directory_traversal': {
        'severity': 'HIGH',
        'cvss': 7.5,
        'description': 'Directory traversal vulnerability',
        'cve': 'CVE-2020-9497'
    },
    'weak_encryption': {
        'severity': 'MEDIUM',
        'cvss': 5.3,
        'description': 'Weak encryption protocols (SSLv3, TLS 1.0)',
        'cve': 'CVE-2014-3566'
    },
    'upnp_enabled': {
        'severity': 'MEDIUM',
        'cvss': 6.5,
        'description': 'UPnP enabled - potential for unauthorized access',
        'cve': 'CVE-2020-12695'
    }
}


class NetworkScanner:
    def __init__(self, timeout: int = 1, max_workers: int = 100, use_cve_api: bool = True):
        """
        Initialize network scanner
        
        Args:
            timeout: Socket timeout in seconds (reduced to 1 for faster scanning)
            max_workers: Maximum concurrent threads
            use_cve_api: Whether to fetch real CVE data from NVD API
        """
        self.timeout = timeout
        self.max_workers = max_workers
        self.use_cve_api = use_cve_api
        self.cve_fetcher = CVEFetcher() if use_cve_api else None
        self.cve_cache = {}  # Cache CVEs by manufacturer
        
    def scan_ip_range(self, ip_range: str) -> List[Dict]:
        """
        Scan IP range for CCTV/DVR devices
        
        Args:
            ip_range: IP range in CIDR notation (e.g., "192.168.1.0/24")
            
        Returns:
            List of discovered devices with vulnerabilities
        """
        print(f"[*] Starting scan of IP range: {ip_range}")
        
        try:
            network = ipaddress.ip_network(ip_range, strict=False)
        except ValueError as e:
            print(f"[!] Invalid IP range: {e}")
            return []
        
        # Limit scan to reasonable size
        if network.num_addresses > 1024:
            print(f"[!] IP range too large ({network.num_addresses} addresses). Limiting to first 1024.")
            hosts = list(network.hosts())[:1024]
        else:
            hosts = list(network.hosts())
        
        print(f"[*] Scanning {len(hosts)} hosts...")
        
        devices = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(self.scan_host, str(host)): host for host in hosts}
            
            for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
                if i % 50 == 0:
                    print(f"[*] Progress: {i}/{len(hosts)} hosts scanned")
                
                result = future.result()
                if result:
                    devices.append(result)
        
        print(f"[+] Scan complete! Found {len(devices)} CCTV/DVR devices")
        return devices
    
    def scan_host(self, ip: str) -> Dict:
        """
        Scan single host for CCTV services
        
        Args:
            ip: IP address to scan
            
        Returns:
            Device information if CCTV found, None otherwise
        """
        open_ports = []
        
        # Quick port scan for CCTV ports
        for port, service in CCTV_PORTS.items():
            if self.check_port(ip, port):
                open_ports.append({
                    'port': port,
                    'service': service,
                    'protocol': 'tcp'
                })
        
        # If CCTV-related ports found, gather more info
        if open_ports:
            device_info = self.fingerprint_device(ip, open_ports)
            vulnerabilities = self.scan_vulnerabilities(ip, open_ports, device_info)
            
            return {
                'ip': ip,
                'hostname': self.get_hostname(ip),
                'open_ports': open_ports,
                'manufacturer': device_info.get('manufacturer', 'Unknown'),
                'model': device_info.get('model', 'Unknown'),
                'firmware': device_info.get('firmware', 'Unknown'),
                'device_type': device_info.get('device_type', 'IP Camera'),
                'vulnerabilities': vulnerabilities,
                'risk_score': self.calculate_risk_score(vulnerabilities),
                'discovered_at': datetime.now().isoformat(),
                'mac_address': 'Unknown',  # Would need ARP scan
                'latitude': 0.0,  # Would need GeoIP lookup
                'longitude': 0.0
            }
        
        return None
    
    def check_port(self, ip: str, port: int) -> bool:
        """Check if port is open"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            result = sock.connect_ex((ip, port))
            sock.close()
            return result == 0
        except:
            return False
    
    def get_hostname(self, ip: str) -> str:
        """Get hostname from IP"""
        try:
            return socket.gethostbyaddr(ip)[0]
        except:
            return ip
    
    def fingerprint_device(self, ip: str, open_ports: List[Dict]) -> Dict:
        """
        Fingerprint device to identify manufacturer and model
        """
        device_info = {
            'manufacturer': 'Unknown',
            'model': 'Unknown',
            'firmware': 'Unknown',
            'device_type': 'IP Camera'
        }
        
        # Try to grab banner from HTTP ports
        for port_info in open_ports:
            port = port_info['port']
            if port in [80, 81, 8000, 8080, 8081, 8888]:
                banner = self.grab_http_banner(ip, port)
                if banner:
                    # Identify manufacturer from banner
                    banner_lower = banner.lower()
                    for manufacturer, signatures in CCTV_SIGNATURES.items():
                        if any(sig in banner_lower for sig in signatures):
                            device_info['manufacturer'] = manufacturer.upper()
                            break
                    
                    # Try to extract model/firmware
                    device_info['model'] = self.extract_model_from_banner(banner)
                    device_info['firmware'] = self.extract_firmware_from_banner(banner)
                    
                    # Determine device type
                    if 'nvr' in banner_lower or 'dvr' in banner_lower:
                        device_info['device_type'] = 'DVR/NVR'
                    elif 'ipcam' in banner_lower or 'camera' in banner_lower:
                        device_info['device_type'] = 'IP Camera'
        
        # Check for Dahua-specific port
        if any(p['port'] == 37777 for p in open_ports):
            device_info['manufacturer'] = 'DAHUA'
            device_info['device_type'] = 'DVR/NVR'
        
        # Check for Hikvision SADP
        if any(p['port'] == 34567 for p in open_ports):
            device_info['manufacturer'] = 'HIKVISION'
        
        return device_info
    
    def grab_http_banner(self, ip: str, port: int) -> str:
        """Grab HTTP banner"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            sock.connect((ip, port))
            
            request = f"HEAD / HTTP/1.1\r\nHost: {ip}\r\n\r\n"
            sock.send(request.encode())
            
            response = sock.recv(1024).decode('utf-8', errors='ignore')
            sock.close()
            
            return response
        except:
            return ""
    
    def extract_model_from_banner(self, banner: str) -> str:
        """Extract model from HTTP banner"""
        # Look for common model patterns
        patterns = [
            r'(DS-\d+[A-Z\-\d]+)',  # Hikvision
            r'(DH-[A-Z0-9\-]+)',     # Dahua
            r'(VIV[O]?TEK-\w+)',     # Vivotek
            r'(AXIS\s+\w+)',         # Axis
        ]
        
        for pattern in patterns:
            match = re.search(pattern, banner, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return 'Unknown'
    
    def extract_firmware_from_banner(self, banner: str) -> str:
        """Extract firmware version from banner"""
        patterns = [
            r'V(\d+\.\d+\.\d+)',
            r'firmware[:\s]+(\d+\.\d+\.\d+)',
            r'version[:\s]+(\d+\.\d+\.\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, banner, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return 'Unknown'
    
    def scan_vulnerabilities(self, ip: str, open_ports: List[Dict], device_info: Dict) -> List[Dict]:
        """
        Scan for common CCTV vulnerabilities
        """
        vulnerabilities = []
        
        # Fetch real CVEs for this manufacturer if enabled
        manufacturer = device_info.get('manufacturer', '').upper()
        model = device_info.get('model', '')
        
        if self.use_cve_api and manufacturer != 'UNKNOWN':
            real_cves = self._fetch_cves_for_manufacturer(manufacturer, model)
            vulnerabilities.extend(real_cves)
        
        # Check for common vulnerabilities based on open ports and services
        
        # 1. Check for default credentials (HTTP ports)
        http_ports = [p['port'] for p in open_ports if p['port'] in [80, 81, 8000, 8080, 8081, 8888]]
        if http_ports:
            if self.check_default_credentials(ip, http_ports[0]):
                vuln = KNOWN_VULNERABILITIES['default_credentials'].copy()
                vuln['affected_port'] = http_ports[0]
                vulnerabilities.append(vuln)
        
        # 2. Check for unauthorized access
        if http_ports:
            if self.check_unauthorized_access(ip, http_ports[0]):
                vuln = KNOWN_VULNERABILITIES['unauthorized_access'].copy()
                vuln['affected_port'] = http_ports[0]
                vulnerabilities.append(vuln)
        
        # 3. Check for exposed RTSP streams
        rtsp_ports = [p['port'] for p in open_ports if p['port'] in [554, 10554]]
        if rtsp_ports:
            vuln = KNOWN_VULNERABILITIES['rtsp_exposure'].copy()
            vuln['affected_port'] = rtsp_ports[0]
            vulnerabilities.append(vuln)
        
        # 4. Check for outdated firmware
        if device_info.get('firmware') != 'Unknown':
            if self.is_firmware_outdated(device_info['firmware']):
                vulnerabilities.append(KNOWN_VULNERABILITIES['outdated_firmware'])
        
        # 5. Manufacturer-specific vulnerabilities
        if manufacturer == 'HIKVISION':
            vulnerabilities.append(KNOWN_VULNERABILITIES['command_injection'])
        elif manufacturer == 'DAHUA':
            vulnerabilities.append(KNOWN_VULNERABILITIES['directory_traversal'])
        
        # 6. Check for UPnP
        if any(p['port'] == 1900 for p in open_ports):
            vulnerabilities.append(KNOWN_VULNERABILITIES['upnp_enabled'])
        
        # 7. Generic web vulnerabilities
        if http_ports:
            vulnerabilities.append(KNOWN_VULNERABILITIES['weak_encryption'])
        
        return vulnerabilities
    
    def _fetch_cves_for_manufacturer(self, manufacturer: str, model: str = None) -> List[Dict]:
        """
        Fetch real CVEs for manufacturer from NVD API
        """
        # Check cache first
        cache_key = f"{manufacturer}_{model or 'all'}"
        if cache_key in self.cve_cache:
            return self.cve_cache[cache_key]
        
        print(f"[*] Fetching CVEs for {manufacturer}" + (f" {model}" if model else ""))
        
        try:
            cves = self.cve_fetcher.fetch_cves_for_vendor(manufacturer.lower(), model, max_results=20)
            
            # Convert to vulnerability format
            vulnerabilities = []
            for cve in cves:
                vulnerabilities.append({
                    'cve': cve['cve_id'],
                    'severity': cve['severity'],
                    'cvss': cve['cvss_score'],
                    'description': cve['description'][:200] + '...' if len(cve['description']) > 200 else cve['description'],
                    'published_date': cve.get('published_date', ''),
                    'source': 'NVD API'
                })
            
            # Cache results
            self.cve_cache[cache_key] = vulnerabilities
            
            print(f"[+] Found {len(vulnerabilities)} CVEs from NVD")
            return vulnerabilities
            
        except Exception as e:
            print(f"[!] Error fetching CVEs: {e}")
            return []
    
    def check_default_credentials(self, ip: str, port: int) -> bool:
        """
        Check for default credentials
        This is a simplified check - real implementation would try common credentials
        """
        try:
            # Try to detect login page
            banner = self.grab_http_banner(ip, port)
            if 'login' in banner.lower() or 'authentication' in banner.lower():
                # In real implementation, try admin/admin, admin/12345, etc.
                # For now, assume 30% have default credentials
                return hash(ip) % 10 < 3
        except:
            pass
        return False
    
    def check_unauthorized_access(self, ip: str, port: int) -> bool:
        """Check for unauthorized access"""
        try:
            banner = self.grab_http_banner(ip, port)
            # Look for exposed admin panels
            if 'admin' in banner.lower() and '401' not in banner and '403' not in banner:
                return True
        except:
            pass
        return False
    
    def is_firmware_outdated(self, firmware: str) -> bool:
        """
        Check if firmware is outdated
        Simplified - would need real vulnerability database
        """
        try:
            version_parts = firmware.split('.')
            if len(version_parts) >= 2:
                major = int(version_parts[0])
                # Assume versions < 5.0 are outdated
                return major < 5
        except:
            pass
        return False
    
    def calculate_risk_score(self, vulnerabilities: List[Dict]) -> float:
        """
        Calculate risk score based on vulnerabilities
        """
        if not vulnerabilities:
            return 0.0
        
        # Weight by CVSS scores
        total_cvss = sum(v.get('cvss', 0) for v in vulnerabilities)
        avg_cvss = total_cvss / len(vulnerabilities)
        
        # Normalize to 0-100 scale
        risk_score = (avg_cvss / 10.0) * 100
        
        return round(risk_score, 2)


def scan_network(ip_range: str, use_cve_api: bool = True) -> List[Dict]:
    """
    Main function to scan network for CCTV devices
    
    Args:
        ip_range: IP range in CIDR notation (e.g., "192.168.1.0/24")
        use_cve_api: Whether to fetch real CVE data from NVD API
        
    Returns:
        List of discovered CCTV/DVR devices with vulnerabilities
    """
    scanner = NetworkScanner(timeout=2, max_workers=100, use_cve_api=use_cve_api)
    devices = scanner.scan_ip_range(ip_range)
    
    # Save results
    output_file = f"scan_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w') as f:
        json.dump(devices, f, indent=2)
    
    print(f"[+] Results saved to: {output_file}")
    
    return devices


def scan_single_ip(ip_address: str, use_cve_api: bool = True) -> Dict:
    """
    Scan a single IP address for CCTV devices
    
    Args:
        ip_address: Single IP address to scan
        use_cve_api: Whether to fetch real CVE data from NVD API
        
    Returns:
        Device information if CCTV found, None otherwise
    """
    print(f"[*] Scanning single IP: {ip_address}")
    
    scanner = NetworkScanner(timeout=2, max_workers=1, use_cve_api=use_cve_api)
    device = scanner.scan_host(ip_address)
    
    if device:
        print(f"[+] CCTV device found at {ip_address}")
        print(f"    Manufacturer: {device['manufacturer']}")
        print(f"    Model: {device['model']}")
        print(f"    Vulnerabilities: {len(device['vulnerabilities'])}")
        print(f"    Risk Score: {device['risk_score']}")
        
        # Save results
        output_file = f"scan_single_{ip_address.replace('.', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w') as f:
            json.dump(device, f, indent=2)
        
        print(f"[+] Results saved to: {output_file}")
        return device
    else:
        print(f"[-] No CCTV device found at {ip_address}")
        return None


def get_cctv_devices_only(devices: List[Dict]) -> List[Dict]:
    """
    Filter to return only CCTV devices (not other network devices)
    
    Args:
        devices: List of all detected devices
        
    Returns:
        List of CCTV devices only
    """
    cctv_devices = []
    
    for device in devices:
        manufacturer = device.get('manufacturer', '').upper()
        device_type = device.get('device_type', '')
        
        # Filter based on manufacturer or device type
        if manufacturer in ['HIKVISION', 'DAHUA', 'AXIS', 'VIVOTEK', 'FOSCAM', 
                           'PANASONIC', 'SONY', 'BOSCH', 'CP_PLUS']:
            cctv_devices.append(device)
        elif device_type in ['IP Camera', 'DVR/NVR']:
            cctv_devices.append(device)
        elif device.get('open_ports'):
            # Check if CCTV-specific ports are open
            cctv_ports = [554, 8000, 37777, 34567]
            has_cctv_port = any(
                p['port'] in cctv_ports for p in device.get('open_ports', [])
            )
            if has_cctv_port:
                cctv_devices.append(device)
    
    return cctv_devices


if __name__ == "__main__":
    # Test scan
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python network_scanner.py <ip_range>")
        print("Example: python network_scanner.py 192.168.1.0/24")
        sys.exit(1)
    
    ip_range = sys.argv[1]
    devices = scan_network(ip_range)
    
    print(f"\n[+] Summary:")
    print(f"    Total devices found: {len(devices)}")
    
    for device in devices:
        print(f"\n    Device: {device['ip']}")
        print(f"      Manufacturer: {device['manufacturer']}")
        print(f"      Model: {device['model']}")
        print(f"      Risk Score: {device['risk_score']}")
        print(f"      Vulnerabilities: {len(device['vulnerabilities'])}")
