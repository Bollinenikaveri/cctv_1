"""Real ONVIF probing utilities for CCTV camera discovery."""

import logging
import asyncio
import socket
from typing import Dict, Any, Optional, List
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)


class ONVIFScanner:
    """ONVIF device scanner using WS-Discovery."""
    
    # WS-Discovery probe message
    PROBE_MESSAGE = """<?xml version="1.0" encoding="UTF-8"?>
<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope" xmlns:a="http://schemas.xmlsoap.org/ws/2004/08/addressing">
  <s:Header>
    <a:Action s:mustUnderstand="1">http://schemas.xmlsoap.org/ws/2005/04/discovery/Probe</a:Action>
    <a:MessageID>uuid:probe-message-id</a:MessageID>
    <a:ReplyTo>
      <a:Address>http://schemas.xmlsoap.org/ws/2004/08/addressing/role/anonymous</a:Address>
    </a:ReplyTo>
    <a:To s:mustUnderstand="1">urn:schemas-xmlsoap-org:ws:2005:04:discovery</a:To>
  </s:Header>
  <s:Body>
    <Probe xmlns="http://schemas.xmlsoap.org/ws/2005/04/discovery">
      <d:Types xmlns:d="http://schemas.xmlsoap.org/ws/2005/04/discovery" xmlns:dp0="http://www.onvif.org/ver10/network/wsdl">dp0:NetworkVideoTransmitter</d:Types>
    </Probe>
  </s:Body>
</s:Envelope>"""
    
    MULTICAST_ADDR = '239.255.255.250'
    MULTICAST_PORT = 3702
    
    def __init__(self):
        """Initialize ONVIF scanner."""
        logger.info("ONVIF scanner initialized")
    
    async def discover_devices(self, timeout: float = 3.0) -> List[Dict[str, Any]]:
        """Discover ONVIF devices on local network using WS-Discovery.
        
        Args:
            timeout: Discovery timeout in seconds
        
        Returns:
            List of discovered ONVIF devices
        """
        devices = []
        
        try:
            # Create UDP socket for multicast
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.settimeout(timeout)
            
            # Send probe message
            sock.sendto(self.PROBE_MESSAGE.encode('utf-8'), (self.MULTICAST_ADDR, self.MULTICAST_PORT))
            logger.info(f"Sent WS-Discovery probe to {self.MULTICAST_ADDR}:{self.MULTICAST_PORT}")
            
            # Receive responses
            start_time = asyncio.get_event_loop().time()
            while (asyncio.get_event_loop().time() - start_time) < timeout:
                try:
                    data, addr = sock.recvfrom(65535)
                    device_info = self._parse_probe_response(data.decode('utf-8', errors='ignore'), addr[0])
                    if device_info:
                        devices.append(device_info)
                        logger.info(f"Discovered ONVIF device at {addr[0]}")
                except socket.timeout:
                    break
                except Exception as e:
                    logger.debug(f"Error receiving probe response: {e}")
                    continue
            
            sock.close()
            logger.info(f"WS-Discovery complete: found {len(devices)} ONVIF devices")
            
        except Exception as e:
            logger.error(f"ONVIF discovery failed: {e}")
        
        return devices
    
    def _parse_probe_response(self, xml_data: str, ip: str) -> Optional[Dict[str, Any]]:
        """Parse WS-Discovery probe response.
        
        Args:
            xml_data: XML response data
            ip: Device IP address
        
        Returns:
            Device information dictionary
        """
        try:
            root = ET.fromstring(xml_data)
            
            # Extract XAddrs (device service URLs)
            xaddrs = []
            for elem in root.iter():
                if 'XAddrs' in elem.tag:
                    xaddrs_text = elem.text
                    if xaddrs_text:
                        xaddrs = xaddrs_text.split()
            
            if not xaddrs:
                return None
            
            # Extract device type
            device_types = []
            for elem in root.iter():
                if 'Types' in elem.tag:
                    types_text = elem.text
                    if types_text:
                        device_types = types_text.split()
            
            # Extract scopes (manufacturer, model, etc.)
            scopes = []
            for elem in root.iter():
                if 'Scopes' in elem.tag:
                    scopes_text = elem.text
                    if scopes_text:
                        scopes = scopes_text.split()
            
            # Parse manufacturer and model from scopes
            manufacturer = 'Unknown'
            model = 'Unknown'
            for scope in scopes:
                if 'onvif://www.onvif.org/name/' in scope:
                    manufacturer = scope.split('/')[-1]
                elif 'onvif://www.onvif.org/hardware/' in scope:
                    model = scope.split('/')[-1]
            
            return {
                'ip': ip,
                'xaddrs': xaddrs,
                'device_types': device_types,
                'scopes': scopes,
                'manufacturer': manufacturer,
                'model': model,
                'onvif_url': xaddrs[0] if xaddrs else None,
            }
            
        except ET.ParseError as e:
            logger.debug(f"Failed to parse probe response: {e}")
            return None
        except Exception as e:
            logger.debug(f"Error parsing probe response: {e}")
            return None
    
    async def probe_onvif(self, ip: str, port: int = 80) -> Dict[str, Any]:
        """Probe specific IP for ONVIF services.
        
        Args:
            ip: Target IP address
            port: ONVIF service port (default: 80)
        
        Returns:
            ONVIF probe results
        """
        # Try common ONVIF service paths
        onvif_paths = [
            f'http://{ip}:{port}/onvif/device_service',
            f'http://{ip}:{port}/onvif/services',
            f'http://{ip}:8080/onvif/device_service',
        ]
        
        result = {
            'ip': ip,
            'port': port,
            'onvif_detected': False,
            'auth_required': False,
            'auth_strength': 'unknown',
            'profile_count': 0,
            'misconfiguration': False,
            'details': 'No ONVIF service detected',
            'manufacturer': 'Unknown',
            'model': 'Unknown',
            'rtsp_urls': [],
        }
        
        # Try to connect to ONVIF service
        for path in onvif_paths:
            try:
                # Simple HTTP check (in production, use proper ONVIF client library)
                import httpx
                
                async with httpx.AsyncClient(timeout=5.0) as client:
                    # Try without auth first
                    try:
                        response = await client.get(path)
                        if response.status_code == 200:
                            result['onvif_detected'] = True
                            result['auth_required'] = False
                            result['auth_strength'] = 'none'
                            result['misconfiguration'] = True
                            result['details'] = 'ONVIF service accessible without authentication'
                            logger.info(f"ONVIF service found at {path} (no auth)")
                            break
                        elif response.status_code == 401:
                            result['onvif_detected'] = True
                            result['auth_required'] = True
                            
                            # Check auth type from headers
                            www_auth = response.headers.get('WWW-Authenticate', '').lower()
                            if 'digest' in www_auth:
                                result['auth_strength'] = 'digest'
                            elif 'basic' in www_auth:
                                result['auth_strength'] = 'basic'
                            else:
                                result['auth_strength'] = 'unknown'
                            
                            result['details'] = f'ONVIF service requires {result["auth_strength"]} authentication'
                            logger.info(f"ONVIF service found at {path} (auth required)")
                            break
                    except httpx.HTTPError:
                        continue
                        
            except Exception as e:
                logger.debug(f"ONVIF probe failed for {path}: {e}")
                continue
        
        return result


# Singleton instance
_onvif_scanner = None


def get_onvif_scanner() -> ONVIFScanner:
    """Get or create ONVIF scanner instance."""
    global _onvif_scanner
    if _onvif_scanner is None:
        _onvif_scanner = ONVIFScanner()
    return _onvif_scanner


# Legacy async function for backward compatibility
async def probe_onvif(ip: str, port: int = 80) -> dict:
    """Probe ONVIF service (legacy interface).
    
    Args:
        ip: Target IP address
        port: ONVIF service port
    
    Returns:
        ONVIF probe results
    """
    scanner = get_onvif_scanner()
    return await scanner.probe_onvif(ip, port)



