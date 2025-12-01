"""Real network scan orchestration service.

This module coordinates the complete real network scanning pipeline including
Nmap, ONVIF, RTSP, CVE mapping, and ML predictions with WebSocket updates.
"""

import logging
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

from scanners.enhanced_nmap_scanner import get_enhanced_nmap_scanner
from scanners.onvif_enumerator import get_onvif_enumerator
from scanners.rtsp_tester import get_rtsp_tester
from utils.cve_matcher import get_cve_matcher
from ml.ml_orchestrator import get_ml_orchestrator
from utils.mitigation_engine import get_mitigation_engine
from utils.attack_path_generator import get_attack_path_generator
from utils.mitigation_recommender import get_mitigation_recommender

logger = logging.getLogger(__name__)


class RealNetworkScanner:
    """Orchestrates real network CCTV scanning."""
    
    def __init__(self):
        """Initialize real network scanner."""
        self.nmap_scanner = get_enhanced_nmap_scanner()
        self.onvif_enum = get_onvif_enumerator()
        self.rtsp_tester = get_rtsp_tester()
        self.cve_matcher = get_cve_matcher()
        self.ml_orchestrator = get_ml_orchestrator()
        self.mitigation_engine = get_mitigation_engine()
        self.attack_path_gen = get_attack_path_generator()
        self.mitigation_rec = get_mitigation_recommender()
    
    async def run_real_scan(
        self,
        target: str,
        scan_id: str,
        websocket_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """Run comprehensive real network scan.
        
        Args:
            target: IP address or CIDR range
            scan_id: Unique scan identifier
            websocket_callback: Optional callback for WebSocket updates
        
        Returns:
            Complete scan results
        """
        logger.info(f"Starting real network scan on {target}")
        
        # Send initial status
        await self._send_update(websocket_callback, {
            'stage': 'scan_started',
            'message': f'Initiating scan on {target}',
            'progress': 0
        })
        
        results = {
            'scan_id': scan_id,
            'target': target,
            'start_time': datetime.utcnow().isoformat(),
            'discovered_hosts': [],
            'devices': [],
            'vulnerabilities': [],
            'ml_predictions': {},
            'exposure_metrics': {},
        }
        
        try:
            # Step 1: Host Discovery
            await self._send_update(websocket_callback, {
                'stage': 'host_discovery',
                'message': f'Discovering live hosts on {target}',
                'progress': 10
            })
            
            discovered_hosts = await self.nmap_scanner.discover_hosts(target)
            results['discovered_hosts'] = discovered_hosts
            
            logger.info(f"Discovered {len(discovered_hosts)} live hosts")
            await self._send_update(websocket_callback, {
                'stage': 'host_discovery',
                'message': f'Found {len(discovered_hosts)} live hosts',
                'progress': 20,
                'data': {'host_count': len(discovered_hosts)}
            })
            
            if not discovered_hosts:
                logger.warning("No live hosts found")
                results['status'] = 'completed'
                results['end_time'] = datetime.utcnow().isoformat()
                return results
            
            # Step 2: Scan each discovered host
            total_hosts = len(discovered_hosts)
            for idx, host_ip in enumerate(discovered_hosts):
                progress = 20 + int((idx / total_hosts) * 60)  # 20-80%
                
                await self._send_update(websocket_callback, {
                    'stage': 'port_scanning',
                    'message': f'Scanning {host_ip} ({idx+1}/{total_hosts})',
                    'progress': progress
                })
                
                device_data = await self._scan_single_device(
                    host_ip,
                    websocket_callback
                )
                
                if device_data:
                    results['devices'].append(device_data)
            
            # Step 3: CVE Mapping
            await self._send_update(websocket_callback, {
                'stage': 'cve_mapping',
                'message': 'Mapping vulnerabilities to CVE database',
                'progress': 85
            })
            
            vulnerabilities = await self._map_vulnerabilities(results['devices'])
            results['vulnerabilities'] = vulnerabilities
            
            # Step 4: ML Predictions
            await self._send_update(websocket_callback, {
                'stage': 'ml_analysis',
                'message': 'Running ML risk analysis',
                'progress': 90
            })
            
            ml_predictions = await self._run_ml_predictions(results['devices'])
            results['ml_predictions'] = ml_predictions
            
            # Step 5: Calculate Exposure Metrics
            exposure_metrics = self._calculate_exposure_metrics(results['devices'])
            results['exposure_metrics'] = exposure_metrics
            
            # Complete
            results['status'] = 'completed'
            results['end_time'] = datetime.utcnow().isoformat()
            
            await self._send_update(websocket_callback, {
                'stage': 'scan_complete',
                'message': f'Scan complete: {len(results["devices"])} devices, {len(vulnerabilities)} vulnerabilities',
                'progress': 100,
                'data': {
                    'device_count': len(results['devices']),
                    'vulnerability_count': len(vulnerabilities)
                }
            })
            
            return results
            
        except Exception as e:
            logger.error(f"Scan error: {e}", exc_info=True)
            results['status'] = 'failed'
            results['error'] = str(e)
            results['end_time'] = datetime.utcnow().isoformat()
            
            await self._send_update(websocket_callback, {
                'stage': 'scan_failed',
                'message': f'Scan failed: {str(e)}',
                'progress': 0
            })
            
            return results
    
    async def _scan_single_device(
        self,
        ip: str,
        websocket_callback: Optional[callable] = None
    ) -> Optional[Dict[str, Any]]:
        """Scan a single device comprehensively.
        
        Args:
            ip: Device IP address
            websocket_callback: WebSocket callback
        
        Returns:
            Device data or None
        """
        device_data = {
            'ip_address': ip,  # Frontend expects ip_address
            'timestamp': datetime.utcnow().isoformat(),
            'ports': [],
            'services': [],
            'onvif': {},
            'rtsp': {},
            'firmware': {},
            'vulnerabilities': [],
            'vuln_count': 0,
            'country': 'Unknown',
            'city': 'Unknown',
            'latitude': None,
            'longitude': None,
        }
        
        try:
            # Port Scan with service detection and NSE scripts
            port_scan_result = await self.nmap_scanner.scan_cctv_ports(ip, service_detection=True)
            
            if port_scan_result['state'] != 'up':
                logger.debug(f"Host {ip} is down")
                return None
            
            device_data['ports'] = port_scan_result['ports']
            device_data['open_ports_count'] = port_scan_result['open_ports_count']
            device_data['os_guess'] = port_scan_result.get('os_guess', 'Unknown')
            device_data['mac_address'] = port_scan_result.get('mac_address')
            device_data['mac_vendor'] = port_scan_result.get('mac_vendor')
            device_data['hostnames'] = port_scan_result.get('hostnames', [])
            device_data['hostname'] = port_scan_result.get('hostnames', ['Unknown'])[0] if port_scan_result.get('hostnames') else 'Unknown'
            
            # Extract vulnerabilities from NSE scripts
            nse_vulnerabilities = port_scan_result.get('vulnerabilities', [])
            device_data['vulnerabilities'].extend(nse_vulnerabilities)
            
            if port_scan_result['open_ports_count'] == 0:
                logger.debug(f"No open ports on {ip}")
                return None
            
            # Get open port numbers
            open_ports = [p['port'] for p in port_scan_result['ports'] if p['state'] == 'open']
            
            # Service Enumeration
            await self._send_update(websocket_callback, {
                'stage': 'service_enumeration',
                'message': f'Enumerating services on {ip}',
            })
            
            nse_results = await self.nmap_scanner.enumerate_services(ip, open_ports)
            device_data['nse_results'] = nse_results
            
            # Firmware Fingerprinting
            http_ports = [p for p in open_ports if p in [80, 443, 8000, 8080, 8443]]
            if http_ports:
                firmware_data = await self.nmap_scanner.fingerprint_firmware(ip, http_ports)
                device_data['firmware'] = firmware_data
            
            # ONVIF Testing
            if 80 in open_ports or 8080 in open_ports:
                await self._send_update(websocket_callback, {
                    'stage': 'onvif_check',
                    'message': f'Testing ONVIF on {ip}',
                })
                
                onvif_port = 80 if 80 in open_ports else 8080
                onvif_result = await self.onvif_enum.test_onvif_access(ip, onvif_port)
                device_data['onvif'] = onvif_result
                
                # Extract manufacturer/model from ONVIF if available
                if onvif_result.get('authenticated'):
                    device_info = onvif_result.get('device_info', {})
                    device_data['manufacturer'] = device_info.get('manufacturer', 'Unknown')
                    device_data['model'] = device_info.get('model', 'Unknown')
                    device_data['firmware_version'] = device_info.get('firmware_version', 'Unknown')
                    device_data['serial_number'] = device_info.get('serial_number', 'Unknown')
                    device_data['hardware_id'] = device_info.get('hardware_id', 'Unknown')
                    
                    # ONVIF-specific fields
                    device_data['device_type'] = 'IP Camera'  # ONVIF confirms it's a camera
                    device_data['onvif_profiles'] = onvif_result.get('profiles', [])
                    device_data['onvif_capabilities'] = onvif_result.get('capabilities', {})
            
            # RTSP Testing
            if 554 in open_ports:
                await self._send_update(websocket_callback, {
                    'stage': 'rtsp_check',
                    'message': f'Testing RTSP streams on {ip}',
                })
                
                rtsp_result = await self.rtsp_tester.comprehensive_rtsp_test(ip)
                device_data['rtsp'] = rtsp_result
            
            # Determine device type
            device_data['device_type'] = self._determine_device_type(device_data)
            
            # STRICT FILTER: Ignore non-CCTV devices
            if device_data['device_type'] == 'Unknown Device':
                logger.info(f"Ignoring non-CCTV device: {ip} (Vendor: {device_data.get('manufacturer')}, Ports: {open_ports})")
                return None
            
            # Calculate risk score
            device_data['risk_score'] = self._calculate_risk_score(device_data)

            # Generate attack path
            device_data['attack_path'] = self.attack_path_gen.generate_attack_path(device_data)
            
            # Generate mitigation recommendations
            device_data['mitigations'] = self.mitigation_rec.generate_recommendations(device_data)

            # Normalize fields for frontend
            open_ports_list = [p['port'] for p in device_data['ports'] if p['state'] == 'open']
            device_data['port'] = open_ports_list[0] if open_ports_list else 80
            device_data['vendor'] = device_data.get('manufacturer', 'Unknown')
            device_data['version'] = device_data.get('firmware_version', 'Unknown')
            device_data['product'] = f"{device_data['vendor']} {device_data.get('model', 'Device')}"
            
            return device_data
            
        except Exception as e:
            logger.error(f"Error scanning device {ip}: {e}")
            return None
    
    def _is_cctv_device(self, device_data: Dict[str, Any]) -> bool:
        """Strictly determine if device is a CCTV/DVR/NVR."""
        
        # 1. Check for ONVIF (Strongest Proof)
        if device_data.get('onvif', {}).get('onvif_enabled'):
            return True
            
        # 2. Check for RTSP (Strong Proof)
        if device_data.get('rtsp', {}).get('rtsp_accessible'):
            return True
        
        # 3. Check Vendors (Banner/MAC)
        cctv_vendors = [
            'hikvision', 'dahua', 'cp plus', 'axis', 'bosch', 'uniview', 
            'honeywell', 'samsung', 'wisenet', 'imou', 'tp-link', 'reolink', 
            'milesight', 'amcrest', 'vivotek', 'ezviz', 'aditya', 'cloud network'
        ]
        
        mac_vendor = device_data.get('mac_vendor', '').lower()
        manufacturer = device_data.get('manufacturer', '').lower()
        firmware_vendor = device_data.get('firmware', {}).get('manufacturer', '').lower()
        
        for vendor in cctv_vendors:
            if vendor in mac_vendor or vendor in manufacturer or vendor in firmware_vendor:
                return True
        
        # 4. Check CCTV Specific Ports
        # If specific CCTV ports are open, it's likely a camera
        cctv_ports = [554, 37777, 8000, 8899, 9000, 6036]
        open_ports = [p['port'] for p in device_data.get('ports', [])]
        
        for port in cctv_ports:
            if port in open_ports:
                return True
                
        # 5. Check for Web UI on standard ports (Weak check, needs corroboration)
        # If only 80/443/8080 are open, we can't be sure it's a camera without banner.
        # But if we have a "Server: Hikvision-Webs" or similar, we are good.
        server_header = device_data.get('firmware', {}).get('server_header', '').lower()
        http_title = device_data.get('firmware', {}).get('http_title', '').lower()
        
        if 'hikvision' in server_header or 'dahua' in server_header or 'camera' in http_title or 'nvr' in http_title or 'dvr' in http_title:
            return True

        return False

    def _determine_device_type(self, device_data: Dict[str, Any]) -> str:
        """Determine device type from scan data."""
        if not self._is_cctv_device(device_data):
            return 'Unknown Device'

        # Check ONVIF
        if device_data.get('onvif', {}).get('onvif_enabled'):
            return 'IP Camera'
        
        # Check RTSP
        if device_data.get('rtsp', {}).get('rtsp_accessible'):
            return 'IP Camera'
        
        # Check firmware data
        firmware = device_data.get('firmware', {})
        manufacturer = firmware.get('manufacturer', '').lower()
        
        if any(vendor in manufacturer for vendor in ['hikvision', 'dahua', 'axis', 'vivotek']):
            return 'IP Camera'
        
        # Check open ports
        ports = [p['port'] for p in device_data.get('ports', [])]
        if 554 in ports or 37777 in ports:
            return 'DVR/NVR'
        
        return 'IP Camera' # Default to IP Camera if it passed the CCTV check
    
    def _calculate_risk_score(self, device_data: Dict[str, Any]) -> int:
        """Calculate risk score for device (0-100)."""
        risk = 0
        
        # Default credentials
        if device_data.get('onvif', {}).get('authenticated'):
            risk += 30
        if device_data.get('rtsp', {}).get('default_credentials'):
            risk += 30
        
        # Snapshot leaks
        if device_data.get('rtsp', {}).get('snapshot_leak'):
            risk += 20
        
        # Open telnet
        ports = [p['port'] for p in device_data.get('ports', [])]
        if 23 in ports:
            risk += 15
        
        # HTTP only (no HTTPS)
        if 80 in ports and 443 not in ports:
            risk += 10
        
        return min(risk, 100)
    
    async def _map_vulnerabilities(
        self,
        devices: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Map devices to CVE vulnerabilities."""
        vulnerabilities = []
        
        for device in devices:
            # Extract device info
            vendor = device.get('manufacturer', device.get('firmware', {}).get('manufacturer', 'Unknown'))
            model = device.get('model', device.get('firmware', {}).get('model', 'Unknown'))
            firmware_version = device.get('firmware_version', device.get('firmware', {}).get('firmware_version', 'Unknown'))
            
            # Get CVEs
            device_cves = await self.cve_matcher.match_device_cves(
                vendor=vendor,
                model=model,
                firmware_version=firmware_version,
                services=device.get('ports', [])
            )
            
            for cve in device_cves:
                cve['device_ip'] = device['ip_address']
                vulnerabilities.append(cve)
            
            # Update device vuln count
            device['vuln_count'] = len(device_cves)
            device['vulnerabilities'] = device_cves
        
        return vulnerabilities
    
    async def _run_ml_predictions(
        self,
        devices: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Run ML predictions on scan results."""
        if not devices:
            return {}
        
        predictions = {
            'breach_probability': [],
            'attack_types': [],
            'severity_levels': [],
            'future_vulnerabilities': [],
        }
        
        for device in devices:
            try:
                # Prepare features
                features = {
                    'open_ports_count': device.get('open_ports_count', 0),
                    'has_default_creds': device.get('onvif', {}).get('authenticated', False) or 
                                        len(device.get('rtsp', {}).get('default_credentials', [])) > 0,
                    'has_telnet': 23 in [p['port'] for p in device.get('ports', [])],
                    'has_http_only': 80 in [p['port'] for p in device.get('ports', [])] and 
                                    443 not in [p['port'] for p in device.get('ports', [])],
                    'risk_score': device.get('risk_score', 0),
                }
                
                # Run predictions
                breach_prob = await self.ml_orchestrator.predict_breach_probability(features)
                attack_type = await self.ml_orchestrator.predict_attack_type(features)
                severity = await self.ml_orchestrator.predict_severity(features)
                
                predictions['breach_probability'].append({
                    'ip': device['ip_address'],
                    'probability': breach_prob
                })
                predictions['attack_types'].append({
                    'ip': device['ip_address'],
                    'type': attack_type
                })
                predictions['severity_levels'].append({
                    'ip': device['ip_address'],
                    'severity': severity
                })
                
            except Exception as e:
                logger.error(f"ML prediction error for {device['ip_address']}: {e}")
                continue
        
        return predictions
    
    def _calculate_exposure_metrics(
        self,
        devices: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate exposure surface metrics."""
        metrics = {
            'total_devices': len(devices),
            'onvif_enabled': 0,
            'rtsp_accessible': 0,
            'default_credentials': 0,
            'snapshot_leaks': 0,
            'telnet_enabled': 0,
            'http_only': 0,
            'high_risk_devices': 0,
        }
        
        for device in devices:
            if device.get('onvif', {}).get('onvif_enabled'):
                metrics['onvif_enabled'] += 1
            
            if device.get('rtsp', {}).get('rtsp_accessible'):
                metrics['rtsp_accessible'] += 1
            
            if (device.get('onvif', {}).get('authenticated') or 
                len(device.get('rtsp', {}).get('default_credentials', [])) > 0):
                metrics['default_credentials'] += 1
            
            if device.get('rtsp', {}).get('snapshot_leak'):
                metrics['snapshot_leaks'] += 1
            
            ports = [p['port'] for p in device.get('ports', [])]
            if 23 in ports:
                metrics['telnet_enabled'] += 1
            
            if 80 in ports and 443 not in ports:
                metrics['http_only'] += 1
            
            if device.get('risk_score', 0) >= 70:
                metrics['high_risk_devices'] += 1
        
        return metrics
    
    async def _send_update(
        self,
        callback: Optional[callable],
        data: Dict[str, Any]
    ):
        """Send WebSocket update."""
        if callback:
            try:
                await callback(data)
            except Exception as e:
                logger.error(f"WebSocket update error: {e}")


# Singleton instance
_real_network_scanner = None


def get_real_network_scanner() -> RealNetworkScanner:
    """Get or create real network scanner instance."""
    global _real_network_scanner
    if _real_network_scanner is None:
        _real_network_scanner = RealNetworkScanner()
    return _real_network_scanner
