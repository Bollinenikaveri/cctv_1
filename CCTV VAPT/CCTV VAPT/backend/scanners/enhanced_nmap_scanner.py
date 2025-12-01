"""Enhanced Real Nmap scanning implementation for CCTV/DVR device discovery.

This module provides comprehensive network scanning capabilities specifically
designed for CCTV and DVR device vulnerability assessment per NTRO SIH Problem
Statement ID 25233.
"""

import logging
import subprocess
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
import asyncio
import re
import ipaddress

logger = logging.getLogger(__name__)


class EnhancedNmapScanner:
    """Enhanced Nmap scanner for real CCTV/DVR network scanning."""
    
    # CCTV/DVR specific ports
    CCTV_PORTS = [
        21,      # FTP
        22,      # SSH
        23,      # Telnet
        80,      # HTTP
        443,     # HTTPS
        554,     # RTSP
        1900,    # UPnP
        8000,    # Common camera web interface
        8080,    # Alternative HTTP
        8443,    # Alternative HTTPS
        8899,    # Proprietary DVR
        37777,   # Dahua DVR
        6036,    # Hikvision
        9000,    # Camera management
    ]
    
    # NSE scripts for CCTV enumeration
    CCTV_NSE_SCRIPTS = [
        'http-title',
        'http-headers',
        'http-default-accounts',
        'http-enum',
        'http-useragent-strings',
        'http-favicon',
        'http-server-header',
        'rtsp-methods',
        'rtsp-url-brute',
        'upnp-info',
        'ssh-auth-methods',
        'ftp-anon',
        'snmp-info',
        'banner',
    ]
    
    def __init__(self):
        """Initialize Enhanced Nmap scanner."""
        self.nmap_available = self._check_nmap_installed()
        if not self.nmap_available:
            logger.warning("Nmap not found. Install nmap for full scanning capabilities.")
    
    def _check_nmap_installed(self) -> bool:
        """Check if nmap is installed and available."""
        try:
            result = subprocess.run(
                ['nmap', '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                version = result.stdout.split()[2] if len(result.stdout.split()) > 2 else 'unknown'
                logger.info(f"Nmap found: version {version}")
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            logger.warning(f"Nmap check failed: {e}")
        return False
    
    async def discover_hosts(self, target: str) -> List[str]:
        """Perform host discovery on network range.
        
        Args:
            target: IP address or CIDR range (e.g., 192.168.1.0/24)
        
        Returns:
            List of discovered live hosts
        """
        if not self.nmap_available:
            logger.warning("Nmap not available for host discovery")
            return [target] if self._is_single_ip(target) else []
        
        if self._is_single_ip(target):
            logger.info(f"Target {target} is a single IP, skipping discovery and proceeding to scan")
            return [target]

        logger.info(f"Discovering hosts on {target}")
        
        # Build nmap command for host discovery
        cmd = [
            'nmap',
            '-sn',  # Ping scan (no port scan)
            '-oX', '-',  # XML output to stdout
            target
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=300  # 5 minute timeout for network scans
            )
            
            if process.returncode != 0:
                logger.error(f"Host discovery failed: {stderr.decode()}")
                return []
            
            # Parse XML to get live hosts
            logger.info(f"Nmap output size: {len(stdout)} bytes")
            hosts = self._parse_host_discovery(stdout.decode())
            logger.info(f"Discovered {len(hosts)} live hosts: {hosts}")
            return hosts
            
        except asyncio.TimeoutError:
            logger.error(f"Host discovery timeout for {target}")
            return []
        except Exception as e:
            logger.error(f"Host discovery error: {e}")
            return []
    
    def _parse_host_discovery(self, xml_output: str) -> List[str]:
        """Parse host discovery XML output."""
        try:
            root = ET.fromstring(xml_output)
            hosts = []
            
            for host in root.findall('host'):
                status = host.find('status')
                if status is not None and status.get('state') == 'up':
                    # Find IPv4 address specifically
                    ip = None
                    for address in host.findall('address'):
                        if address.get('addrtype') == 'ipv4':
                            ip = address.get('addr')
                            break
                    
                    if ip:
                        hosts.append(ip)
            
            return hosts
        except ET.ParseError as e:
            logger.error(f"Failed to parse host discovery XML: {e}")
            logger.debug(f"XML Content: {xml_output[:1000]}...") # Log first 1000 chars
            return []
    
    async def scan_cctv_ports(
        self,
        target: str,
        ports: Optional[List[int]] = None,
        service_detection: bool = True
    ) -> Dict[str, Any]:
        """Perform CCTV-specific port scan with service detection.
        
        Args:
            target: Target IP address
            ports: List of ports to scan (default: CCTV_PORTS)
            service_detection: Enable service/version detection
        
        Returns:
            Dictionary with scan results
        """
        if not self.nmap_available:
            logger.warning("Nmap not available, using fallback scan")
            return await self._fallback_scan(target, ports or self.CCTV_PORTS)
        
        ports_to_scan = ports or self.CCTV_PORTS
        port_string = ','.join(map(str, ports_to_scan))
        
        logger.info(f"Scanning CCTV ports on {target}: {port_string}")
        
        # Simplified command for reliability - Basic Port Scan First
        cmd = [
            'nmap',
            '-p', port_string,
            '-Pn',  # Skip host discovery
            '-sT',  # Connect scan (non-admin)
            # Removed -sV and scripts to ensure reliable port detection
            '-oX', '-',
            target
        ]
        
        logger.info(f"Executing Nmap command: {' '.join(cmd)}")
        
        logger.info(f"Executing simplified Nmap command: {' '.join(cmd)}")
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            # 5 minute timeout should be enough for specific ports
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=300 
            )
            
            if process.returncode != 0:
                logger.error(f"Nmap failed: {stderr.decode(errors='replace')}")
                return await self._fallback_scan(target, ports_to_scan)
            
            return self._parse_nmap_xml(stdout.decode(errors='replace'), target)
            
        except asyncio.TimeoutError:
            logger.error(f"Scan timeout for {target}")
            return await self._fallback_scan(target, ports_to_scan)
        except Exception as e:
            logger.error(f"Scan error: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return await self._fallback_scan(target, ports_to_scan)

    async def enumerate_services(
        self,
        target: str,
        open_ports: List[int]
    ) -> Dict[str, Any]:
        """Run NSE scripts for service enumeration.
        
        Args:
            target: Target IP address
            open_ports: List of open ports to enumerate
        
        Returns:
            NSE script results
        """
        if not self.nmap_available or not open_ports:
            return {}
        
        port_string = ','.join(map(str, open_ports))
        script_string = ','.join(self.CCTV_NSE_SCRIPTS)
        
        logger.info(f"Enumerating services on {target}")
        
        cmd = [
            'nmap',
            '-p', port_string,
            '--script', script_string,
            '-oX', '-',
            target
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=240  # 4 minute timeout for scripts
            )
            
            if process.returncode != 0:
                logger.warning(f"NSE enumeration failed: {stderr.decode()}")
                return {}
            
            return self._parse_nse_results(stdout.decode())
            
        except asyncio.TimeoutError:
            logger.error(f"NSE enumeration timeout for {target}")
            return {}
        except Exception as e:
            logger.error(f"NSE enumeration error: {e}")
            return {}
    
    async def fingerprint_firmware(
        self,
        target: str,
        http_ports: List[int]
    ) -> Dict[str, Any]:
        """Fingerprint device firmware and manufacturer.
        
        Args:
            target: Target IP address
            http_ports: List of HTTP/HTTPS ports
        
        Returns:
            Firmware fingerprint data
        """
        if not http_ports:
            return {}
        
        port_string = ','.join(map(str, http_ports))
        
        logger.info(f"Fingerprinting firmware on {target}")
        
        cmd = [
            'nmap',
            '-p', port_string,
            '--script', 'http-useragent-strings,http-favicon,http-server-header,http-title',
            '-oX', '-',
            target
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=120
            )
            
            if process.returncode != 0:
                logger.warning(f"Firmware fingerprinting failed: {stderr.decode()}")
                return {}
            
            return self._parse_firmware_data(stdout.decode())
            
        except Exception as e:
            logger.error(f"Firmware fingerprinting error: {e}")
            return {}
    
    def _parse_nmap_xml(self, xml_output: str, ip: str) -> Dict[str, Any]:
        """Parse Nmap XML output."""
        try:
            root = ET.fromstring(xml_output)
            host = root.find('host')
            
            if host is None:
                return self._empty_result(ip)
            
            # Check if host is up
            status = host.find('status')
            if status is None or status.get('state') != 'up':
                return self._empty_result(ip)
            
            # Parse ports
            ports_elem = host.find('ports')
            findings = []
            
            if ports_elem is not None:
                for port_elem in ports_elem.findall('port'):
                    port_info = self._parse_port(port_elem)
                    if port_info:
                        findings.append(port_info)
            
            logger.info(f"Parsed {len(findings)} ports for {ip}. Open: {len([p for p in findings if p['state'] == 'open'])}")
            if not findings:
                 logger.debug(f"No ports found in XML for {ip}. XML snippet: {xml_output[:500]}...")

            # Parse OS detection
            os_guess = "Unknown"
            os_elem = host.find('os')
            if os_elem is not None:
                osmatch = os_elem.find('osmatch')
                if osmatch is not None:
                    os_guess = osmatch.get('name', 'Unknown')
            
            
            # Get hostnames
            hostnames = []
            hostnames_elem = host.find('hostnames')
            if hostnames_elem is not None:
                for hostname_elem in hostnames_elem.findall('hostname'):
                    name = hostname_elem.get('name')
                    if name:
                        hostnames.append(name)
            
            # Extract MAC address
            mac_address = None
            mac_vendor = None
            for address_elem in host.findall('address'):
                if address_elem.get('addrtype') == 'mac':
                    mac_address = address_elem.get('addr')
                    mac_vendor = address_elem.get('vendor', 'Unknown')
                    break
            
            
            # Extract vulnerabilities from NSE scripts
            vulnerabilities = self._extract_vulnerabilities_from_scripts(findings)
            
            result = {
                'target': ip,
                'state': 'up',
                'ports': findings,
                'open_ports_count': len([p for p in findings if p['state'] == 'open']),
                'os_guess': os_guess,
                'hostnames': hostnames,
                'mac_address': mac_address,
                'mac_vendor': mac_vendor,
                'vulnerabilities': vulnerabilities,  # Add detected vulnerabilities
            }
            
            logger.info(f"Scan complete for {ip}: {result['open_ports_count']} open ports")
            return result
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse Nmap XML: {e}")
            logger.debug(f"XML Content: {xml_output[:1000]}...")
            return self._empty_result(ip)
    
    def _parse_port(self, port_elem: ET.Element) -> Optional[Dict[str, Any]]:
        """Parse individual port element from XML."""
        try:
            port_id = int(port_elem.get('portid', 0))
            protocol = port_elem.get('protocol', 'tcp')
            
            # Get state
            state_elem = port_elem.find('state')
            state = state_elem.get('state', 'unknown') if state_elem is not None else 'unknown'
            
            # Get service info
            service_elem = port_elem.find('service')
            service_name = 'unknown'
            product = ''
            version = ''
            banner = ''
            
            if service_elem is not None:
                service_name = service_elem.get('name', 'unknown')
                product = service_elem.get('product', '')
                version = service_elem.get('version', '')
                extrainfo = service_elem.get('extrainfo', '')
                
                # Build banner
                banner_parts = [p for p in [product, version, extrainfo] if p]
                banner = ' '.join(banner_parts)
            
            # Get script output
            scripts = {}
            for script_elem in port_elem.findall('script'):
                script_id = script_elem.get('id', '')
                script_output = script_elem.get('output', '')
                if script_id:
                    scripts[script_id] = script_output
            
            return {
                'port': port_id,
                'protocol': protocol,
                'state': state,
                'service': service_name,
                'product': product,
                'version': version,
                'banner': banner,
                'scripts': scripts,
            }
            
        except Exception as e:
            logger.error(f"Failed to parse port element: {e}")
            return None
    
    def _extract_vulnerabilities_from_scripts(self, findings: List[Dict]) -> List[Dict]:
        """Extract vulnerabilities from NSE script output."""
        vulnerabilities = []
        
        for port_data in findings:
            port = port_data.get('port')
            scripts = port_data.get('scripts', {})
            
            # Parse vulnerability scripts
            for script_name, script_output in scripts.items():
                # Check for vuln script output
                if 'vuln' in script_name.lower() or 'cve' in script_name.lower():
                    # Extract CVE information
                    import re
                    cve_pattern = r'CVE[:-](\d{4})[:-](\d+)'
                    cves = re.findall(cve_pattern, script_output)
                    
                    for cve_match in cves:
                        cve_id = f"CVE-{cve_match[0]}-{cve_match[1]}"
                        
                        # Extract vulnerability description
                        description = "Detected by Nmap NSE script"
                        state = "VULNERABLE"
                        
                        # Try to extract state
                        if "State: VULNERABLE" in script_output:
                            state = "VULNERABLE"
                        elif "State: LIKELY VULNERABLE" in script_output:
                            state = "LIKELY VULNERABLE"
                        
                        # Try to extract title/description
                        lines = script_output.split('\n')
                        for i, line in enumerate(lines):
                            if cve_id in line and i > 0:
                                # Get the previous line as potential title
                                potential_title = lines[i-1].strip()
                                if potential_title and not potential_title.startswith('|'):
                                    description = potential_title
                                break
                        
                        vulnerabilities.append({
                            'cve_id': cve_id,
                            'description': description,
                            'port': port,
                            'service': port_data.get('service', 'Unknown'),
                            'state': state,
                            'script': script_name,
                            'severity': 'HIGH',  # Default, can be refined
                            'cvss_score': 7.5,  # Default, can be refined
                        })
                
                # Extract HTTP authentication bypass
                if 'http-method-tamper' in script_name:
                    if 'VULNERABLE' in script_output:
                        vulnerabilities.append({
                            'cve_id': 'HTTP-AUTH-BYPASS',
                            'description': 'Authentication bypass by HTTP verb tampering',
                            'port': port,
                            'service': 'HTTP',
                            'state': 'VULNERABLE',
                            'script': script_name,
                            'severity': 'HIGH',
                            'cvss_score': 8.0,
                        })
                
                # Extract RTSP URLs
                if 'rtsp-url-brute' in script_name or 'rtsp-methods' in script_name:
                    # Store RTSP URLs in port_data for later use
                    if 'rtsp_urls' not in port_data:
                        port_data['rtsp_urls'] = []
                    
                    # Extract URLs from script output
                    import re
                    rtsp_pattern = r'rtsp://[^\s\n]+'
                    urls = re.findall(rtsp_pattern, script_output)
                    port_data['rtsp_urls'].extend(urls)
        
        return vulnerabilities
    
    def _parse_nse_results(self, xml_output: str) -> Dict[str, Any]:
        """Parse NSE script results from XML."""
        try:
            root = ET.fromstring(xml_output)
            host = root.find('host')
            
            if host is None:
                return {}
            
            nse_results = {}
            ports_elem = host.find('ports')
            
            if ports_elem is not None:
                for port_elem in ports_elem.findall('port'):
                    port_id = port_elem.get('portid')
                    port_scripts = {}
                    
                    for script_elem in port_elem.findall('script'):
                        script_id = script_elem.get('id', '')
                        script_output = script_elem.get('output', '')
                        if script_id:
                            port_scripts[script_id] = script_output
                    
                    if port_scripts:
                        nse_results[f"port_{port_id}"] = port_scripts
            
            return nse_results
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse NSE results: {e}")
            return {}
    
    def _parse_firmware_data(self, xml_output: str) -> Dict[str, Any]:
        """Parse firmware fingerprinting data."""
        try:
            root = ET.fromstring(xml_output)
            host = root.find('host')
            
            if host is None:
                return {}
            
            firmware_data = {
                'manufacturer': 'Unknown',
                'model': 'Unknown',
                'firmware_version': 'Unknown',
                'http_title': '',
                'server_header': '',
            }
            
            ports_elem = host.find('ports')
            if ports_elem is not None:
                for port_elem in ports_elem.findall('port'):
                    for script_elem in port_elem.findall('script'):
                        script_id = script_elem.get('id', '')
                        script_output = script_elem.get('output', '')
                        
                        if script_id == 'http-title':
                            firmware_data['http_title'] = script_output.strip()
                        elif script_id == 'http-server-header':
                            firmware_data['server_header'] = script_output.strip()
                        
                        # Try to extract manufacturer/model from output
                        if 'hikvision' in script_output.lower():
                            firmware_data['manufacturer'] = 'Hikvision'
                        elif 'dahua' in script_output.lower():
                            firmware_data['manufacturer'] = 'Dahua'
                        elif 'axis' in script_output.lower():
                            firmware_data['manufacturer'] = 'AXIS'
                        elif 'vivotek' in script_output.lower():
                            firmware_data['manufacturer'] = 'Vivotek'
            
            return firmware_data
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse firmware data: {e}")
            return {}
    
    def _empty_result(self, ip: str) -> Dict[str, Any]:
        """Return empty scan result."""
        return {
            'target': ip,
            'state': 'down',
            'ports': [],
            'open_ports_count': 0,
            'os_guess': 'Unknown',
            'hostnames': [],
        }
    
    async def _fallback_scan(self, ip: str, ports: List[int]) -> Dict[str, Any]:
        """Fallback scan using basic socket connection."""
        import socket
        
        logger.info(f"Using fallback socket scan for {ip}")
        findings = []
        
        for port in ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex((ip, port))
                sock.close()
                
                if result == 0:
                    service = self._guess_service(port)
                    findings.append({
                        'port': port,
                        'protocol': 'tcp',
                        'state': 'open',
                        'service': service,
                        'product': '',
                        'version': '',
                        'banner': '',
                        'scripts': {},
                    })
                    
            except Exception:
                continue
        
        return {
            'target': ip,
            'state': 'up' if findings else 'down',
            'ports': findings,
            'open_ports_count': len(findings),
            'os_guess': 'Unknown',
            'hostnames': [],
        }
    
    def _guess_service(self, port: int) -> str:
        """Guess service name based on port number."""
        service_map = {
            21: 'ftp',
            22: 'ssh',
            23: 'telnet',
            80: 'http',
            443: 'https',
            554: 'rtsp',
            1900: 'upnp',
            8000: 'http-alt',
            8080: 'http-proxy',
            8443: 'https-alt',
            8899: 'proprietary',
            37777: 'dahua-dvr',
            6036: 'hikvision',
            9000: 'camera-mgmt',
        }
        return service_map.get(port, 'unknown')
    
    def _is_single_ip(self, target: str) -> bool:
        """Check if target is a single IP address."""
        try:
            ipaddress.ip_address(target)
            return True
        except ValueError:
            return False


# Singleton instance
_enhanced_nmap_scanner = None


def get_enhanced_nmap_scanner() -> EnhancedNmapScanner:
    """Get or create Enhanced Nmap scanner instance."""
    global _enhanced_nmap_scanner
    if _enhanced_nmap_scanner is None:
        _enhanced_nmap_scanner = EnhancedNmapScanner()
    return _enhanced_nmap_scanner
