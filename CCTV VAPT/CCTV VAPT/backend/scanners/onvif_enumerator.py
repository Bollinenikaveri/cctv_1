"""Real ONVIF enumeration for CCTV camera discovery and information gathering.

This module provides comprehensive ONVIF protocol testing and enumeration
capabilities for CCTV vulnerability assessment.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
import asyncio
from datetime import datetime

logger = logging.getLogger(__name__)

# Try to import ONVIF library
try:
    from onvif import ONVIFCamera
    ONVIF_AVAILABLE = True
except ImportError:
    logger.warning("onvif-zeep not installed. ONVIF enumeration will be limited.")
    ONVIF_AVAILABLE = False


class ONVIFEnumerator:
    """Real ONVIF enumeration for CCTV cameras."""
    
    # Common default credentials for CCTV cameras
    DEFAULT_CREDENTIALS = [
        ('admin', 'admin'),
        ('admin', '12345'),
        ('admin', ''),
        ('admin', 'password'),
        ('admin', '123456'),
        ('root', 'root'),
        ('root', 'admin'),
        ('root', '12345'),
        ('user', 'user'),
        ('service', 'service'),
    ]
    
    # Common ONVIF ports
    ONVIF_PORTS = [80, 8080, 8000, 8899]
    
    def __init__(self):
        """Initialize ONVIF enumerator."""
        self.onvif_available = ONVIF_AVAILABLE
        if not self.onvif_available:
            logger.warning("ONVIF library not available. Install onvif-zeep for full functionality.")
    
    async def test_onvif_access(
        self,
        ip: str,
        port: int = 80,
        timeout: int = 5
    ) -> Dict[str, Any]:
        """Test ONVIF access on target device.
        
        Args:
            ip: Target IP address
            port: ONVIF port (default: 80)
            timeout: Connection timeout in seconds
        
        Returns:
            Dictionary with ONVIF test results
        """
        if not self.onvif_available:
            return {
                'onvif_enabled': False,
                'error': 'ONVIF library not available'
            }
        
        logger.info(f"Testing ONVIF access on {ip}:{port}")
        
        # Try each credential pair
        for username, password in self.DEFAULT_CREDENTIALS:
            try:
                result = await self._test_credentials(ip, port, username, password, timeout)
                if result['success']:
                    logger.info(f"ONVIF access successful on {ip}:{port} with {username}:{password}")
                    return result
            except Exception as e:
                logger.debug(f"ONVIF test failed for {username}:{password} - {e}")
                continue
        
        logger.info(f"No valid ONVIF credentials found for {ip}:{port}")
        return {
            'onvif_enabled': True,
            'authenticated': False,
            'error': 'No valid credentials found'
        }
    
    async def _test_credentials(
        self,
        ip: str,
        port: int,
        username: str,
        password: str,
        timeout: int
    ) -> Dict[str, Any]:
        """Test specific ONVIF credentials.
        
        Args:
            ip: Target IP
            port: ONVIF port
            username: Username to test
            password: Password to test
            timeout: Timeout in seconds
        
        Returns:
            Test results
        """
        try:
            # Create ONVIF camera instance
            camera = ONVIFCamera(
                ip,
                port,
                username,
                password,
                f'/etc/onvif/wsdl/'  # WSDL directory
            )
            
            # Try to get device information
            device_info = await asyncio.wait_for(
                asyncio.to_thread(self._get_device_info, camera),
                timeout=timeout
            )
            
            if device_info:
                return {
                    'success': True,
                    'onvif_enabled': True,
                    'authenticated': True,
                    'credentials': {'username': username, 'password': password},
                    'device_info': device_info,
                }
            
        except asyncio.TimeoutError:
            logger.debug(f"ONVIF connection timeout for {ip}:{port}")
        except Exception as e:
            logger.debug(f"ONVIF test error: {e}")
        
        return {'success': False}
    
    def _get_device_info(self, camera: 'ONVIFCamera') -> Dict[str, Any]:
        """Get device information from ONVIF camera.
        
        Args:
            camera: ONVIF camera instance
        
        Returns:
            Device information
        """
        try:
            # Get device management service
            device_mgmt = camera.create_devicemgmt_service()
            
            # Get device information
            device_info = device_mgmt.GetDeviceInformation()
            
            # Get system date and time
            try:
                system_date = device_mgmt.GetSystemDateAndTime()
                system_time = str(system_date)
            except:
                system_time = 'Unknown'
            
            # Get network interfaces
            try:
                network_interfaces = device_mgmt.GetNetworkInterfaces()
                network_info = str(network_interfaces)[:200]  # Truncate
            except:
                network_info = 'Unknown'
            
            return {
                'manufacturer': device_info.Manufacturer,
                'model': device_info.Model,
                'firmware_version': device_info.FirmwareVersion,
                'serial_number': device_info.SerialNumber,
                'hardware_id': device_info.HardwareId,
                'system_time': system_time,
                'network_info': network_info,
            }
            
        except Exception as e:
            logger.error(f"Failed to get device info: {e}")
            return {}
    
    async def enumerate_device_info(
        self,
        ip: str,
        port: int,
        username: str,
        password: str
    ) -> Dict[str, Any]:
        """Enumerate comprehensive device information via ONVIF.
        
        Args:
            ip: Target IP
            port: ONVIF port
            username: Valid username
            password: Valid password
        
        Returns:
            Comprehensive device information
        """
        if not self.onvif_available:
            return {}
        
        logger.info(f"Enumerating ONVIF device info for {ip}:{port}")
        
        try:
            camera = ONVIFCamera(ip, port, username, password, '/etc/onvif/wsdl/')
            
            # Get device info
            device_info = await asyncio.to_thread(self._get_device_info, camera)
            
            # Get profiles
            profiles = await asyncio.to_thread(self._get_profiles, camera)
            
            # Get capabilities
            capabilities = await asyncio.to_thread(self._get_capabilities, camera)
            
            return {
                'device_info': device_info,
                'profiles': profiles,
                'capabilities': capabilities,
            }
            
        except Exception as e:
            logger.error(f"ONVIF enumeration error: {e}")
            return {}
    
    def _get_profiles(self, camera: 'ONVIFCamera') -> List[Dict[str, Any]]:
        """Get media profiles from camera.
        
        Args:
            camera: ONVIF camera instance
        
        Returns:
            List of profiles
        """
        try:
            media_service = camera.create_media_service()
            profiles = media_service.GetProfiles()
            
            profile_list = []
            for profile in profiles:
                profile_info = {
                    'name': profile.Name,
                    'token': profile.token,
                }
                
                # Get video encoder configuration
                if hasattr(profile, 'VideoEncoderConfiguration'):
                    vec = profile.VideoEncoderConfiguration
                    profile_info['video_encoding'] = vec.Encoding if hasattr(vec, 'Encoding') else 'Unknown'
                    profile_info['resolution'] = f"{vec.Resolution.Width}x{vec.Resolution.Height}" if hasattr(vec, 'Resolution') else 'Unknown'
                
                profile_list.append(profile_info)
            
            return profile_list
            
        except Exception as e:
            logger.error(f"Failed to get profiles: {e}")
            return []
    
    def _get_capabilities(self, camera: 'ONVIFCamera') -> Dict[str, Any]:
        """Get device capabilities.
        
        Args:
            camera: ONVIF camera instance
        
        Returns:
            Capabilities information
        """
        try:
            device_mgmt = camera.create_devicemgmt_service()
            capabilities = device_mgmt.GetCapabilities()
            
            caps = {
                'analytics': hasattr(capabilities, 'Analytics'),
                'device': hasattr(capabilities, 'Device'),
                'events': hasattr(capabilities, 'Events'),
                'imaging': hasattr(capabilities, 'Imaging'),
                'media': hasattr(capabilities, 'Media'),
                'ptz': hasattr(capabilities, 'PTZ'),
            }
            
            return caps
            
        except Exception as e:
            logger.error(f"Failed to get capabilities: {e}")
            return {}
    
    async def discover_onvif_devices(
        self,
        ip_list: List[str],
        ports: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """Discover ONVIF-enabled devices from IP list.
        
        Args:
            ip_list: List of IP addresses to test
            ports: List of ports to test (default: ONVIF_PORTS)
        
        Returns:
            List of discovered ONVIF devices
        """
        ports_to_test = ports or self.ONVIF_PORTS
        discovered_devices = []
        
        logger.info(f"Discovering ONVIF devices on {len(ip_list)} IPs")
        
        # Test each IP/port combination
        tasks = []
        for ip in ip_list:
            for port in ports_to_test:
                tasks.append(self.test_onvif_access(ip, port))
        
        # Run tests concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Collect successful discoveries
        for i, result in enumerate(results):
            if isinstance(result, dict) and result.get('authenticated'):
                ip_index = i // len(ports_to_test)
                port_index = i % len(ports_to_test)
                
                device = {
                    'ip': ip_list[ip_index],
                    'port': ports_to_test[port_index],
                    'onvif_enabled': True,
                    **result
                }
                discovered_devices.append(device)
        
        logger.info(f"Discovered {len(discovered_devices)} ONVIF devices")
        return discovered_devices


# Singleton instance
_onvif_enumerator = None


def get_onvif_enumerator() -> ONVIFEnumerator:
    """Get or create ONVIF enumerator instance."""
    global _onvif_enumerator
    if _onvif_enumerator is None:
        _onvif_enumerator = ONVIFEnumerator()
    return _onvif_enumerator
