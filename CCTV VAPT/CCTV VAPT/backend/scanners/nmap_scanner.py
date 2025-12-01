"""Real Nmap scanning implementation for network device discovery."""

import logging
import subprocess
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
import asyncio
import platform

logger = logging.getLogger(__name__)


class NmapScanner:
    """Real Nmap scanner for network device discovery."""
    
    # Common CCTV/DVR ports
    CCTV_PORTS = [
        22,      # SSH
        23,      # Telnet
        80,      # HTTP
        443,     # HTTPS
        554,     # RTSP
        8000,    # Common camera web interface
        8080,    # Alternative HTTP
        8443,    # Alternative HTTPS
        8899,    # Proprietary DVR
        37777,   # Dahua DVR
        6036,    # Hikvision
        9000,    # Camera management
    ]
    
    def __init__(self):
        """Initialize Nmap scanner."""
        self.nmap_available = self._check_nmap_installed()
        if not self.nmap_available:
            logger.warning("Nmap not found in system PATH. Install nmap for full functionality.")
    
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
                logger.info(f"Nmap found: {result.stdout.split()[2] if len(result.stdout.split()) > 2 else 'unknown version'}")
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            logger.warning(f"Nmap check failed: {e}")
        return False
    
    async def run_port_scan(
        self,
        ip: str,
        ports: Optional[List[int]] = None,
        service_detection: bool = True,
        os_detection: bool = False
    ) -> Dict[str, Any]:
        """Run real Nmap port scan on target IP.
        
        Args:
            ip: Target IP address
            ports: List of ports to scan (default: CCTV_PORTS)
            service_detection: Enable service/version detection (-sV)
            os_detection: Enable OS detection (-O, requires root/admin)
        
        Returns:
            Dictionary with scan results
        """
        if not self.nmap_available:
            logger.warning("Nmap not available, using fallback scan")
            return await self._fallback_scan(ip, ports or self.CCTV_PORTS)
        
        ports_to_scan = ports or self.CCTV_PORTS
        port_string = ','.join(map(str, ports_to_scan))
        
        # Build nmap command
        cmd = ['nmap', '-p', port_string]
        
        # Add service detection
        if service_detection:
            cmd.append('-sV')
        
        # Add OS detection (may require elevated privileges)
        if os_detection:
            cmd.append('-O')
        
        # Output format
        cmd.extend(['-oX', '-'])  # XML output to stdout
        
        # Add scripts for CCTV detection
        cmd.extend(['--script', 'rtsp-url-brute,http-title,banner'])
        
        # Timing (aggressive for faster scans)
        cmd.extend(['-T4'])
        
        # Target
        cmd.append(ip)
        
        logger.info(f"Running nmap: {' '.join(cmd)}")
        
        try:
            # Run nmap asynchronously
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=120  # 2 minute timeout
            )
            
            if process.returncode != 0:
                logger.error(f"Nmap failed: {stderr.decode()}")
                return await self._fallback_scan(ip, ports_to_scan)
            
            # Parse XML output
            return self._parse_nmap_xml(stdout.decode(), ip)
            
        except asyncio.TimeoutError:
            logger.error(f"Nmap scan timeout for {ip}")
            return await self._fallback_scan(ip, ports_to_scan)
        except Exception as e:
            logger.error(f"Nmap scan error: {e}")
            return await self._fallback_scan(ip, ports_to_scan)
    
    def _parse_nmap_xml(self, xml_output: str, ip: str) -> Dict[str, Any]:
        """Parse Nmap XML output.
        
        Args:
            xml_output: XML string from nmap
            ip: Target IP
        
        Returns:
            Parsed scan results
        """
        try:
            root = ET.fromstring(xml_output)
            
            # Find host element
            host = root.find('host')
            if host is None:
                return self._empty_result(ip)
            
            # Check if host is up
            status = host.find('status')
            if status is None or status.get('state') != 'up':
                logger.info(f"Host {ip} is down or filtered")
                return self._empty_result(ip)
            
            # Parse ports
            ports_elem = host.find('ports')
            findings = []
            
            if ports_elem is not None:
                for port_elem in ports_elem.findall('port'):
                    port_info = self._parse_port(port_elem)
                    if port_info:
                        findings.append(port_info)
            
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
            
            result = {
                'target': ip,
                'state': 'up',
                'ports': findings,
                'open_ports_count': len([p for p in findings if p['state'] == 'open']),
                'os_guess': os_guess,
                'hostnames': hostnames,
            }
            
            logger.info(f"Scan complete for {ip}: {result['open_ports_count']} open ports")
            return result
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse Nmap XML: {e}")
            return self._empty_result(ip)
    
    def _parse_port(self, port_elem: ET.Element) -> Optional[Dict[str, Any]]:
        """Parse individual port element from XML.
        
        Args:
            port_elem: XML element for port
        
        Returns:
            Port information dictionary
        """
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
            
            # Get script output (for RTSP URLs, etc.)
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
        """Fallback scan using basic socket connection (when nmap unavailable).
        
        Args:
            ip: Target IP
            ports: Ports to check
        
        Returns:
            Basic scan results
        """
        import socket
        
        logger.info(f"Using fallback socket scan for {ip}")
        findings = []
        
        for port in ports:
            try:
                # Try to connect with timeout
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex((ip, port))
                sock.close()
                
                if result == 0:
                    # Port is open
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
                    logger.debug(f"Port {port} open on {ip}")
                    
            except Exception as e:
                logger.debug(f"Port {port} check failed: {e}")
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
            22: 'ssh',
            23: 'telnet',
            80: 'http',
            443: 'https',
            554: 'rtsp',
            8000: 'http-alt',
            8080: 'http-proxy',
            8443: 'https-alt',
            8899: 'proprietary',
            37777: 'dahua-dvr',
            6036: 'hikvision',
            9000: 'camera-mgmt',
        }
        return service_map.get(port, 'unknown')


# Singleton instance
_nmap_scanner = None


def get_nmap_scanner() -> NmapScanner:
    """Get or create Nmap scanner instance."""
    global _nmap_scanner
    if _nmap_scanner is None:
        _nmap_scanner = NmapScanner()
    return _nmap_scanner


# Legacy async function for backward compatibility
async def run_port_scan(ip: str, ports: List[int]) -> dict:
    """Run port scan (legacy interface).
    
    Args:
        ip: Target IP address
        ports: List of ports to scan
    
    Returns:
        Scan results dictionary
    """
    scanner = get_nmap_scanner()
    return await scanner.run_port_scan(ip, ports)



