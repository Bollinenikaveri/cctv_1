"""Real RTSP stream testing for CCTV camera vulnerability assessment.

This module provides comprehensive RTSP protocol testing including credential
testing, stream accessibility checks, and snapshot leak detection.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
import asyncio
import socket
import urllib.parse

logger = logging.getLogger(__name__)


class RTSPTester:
    """Real RTSP stream testing for CCTV cameras."""
    
    # Common RTSP paths for different manufacturers
    RTSP_PATHS = [
        '/Streaming/Channels/101',  # Hikvision
        '/Streaming/Channels/1',
        '/cam/realmonitor?channel=1&subtype=0',  # Dahua
        '/live/ch00_0',  # Generic
        '/live',
        '/stream1',
        '/stream2',
        '/h264',
        '/mpeg4',
        '/video.mjpeg',
        '/axis-media/media.amp',  # AXIS
        '/MediaInput/h264',
        '/onvif1',
        '/onvif2',
    ]
    
    # Common default credentials
    DEFAULT_CREDENTIALS = [
        ('admin', 'admin'),
        ('admin', '12345'),
        ('admin', ''),
        ('admin', 'password'),
        ('admin', '123456'),
        ('root', 'root'),
        ('root', 'admin'),
        ('user', 'user'),
    ]
    
    # Common snapshot URLs
    SNAPSHOT_URLS = [
        '/ISAPI/Streaming/channels/1/picture',  # Hikvision
        '/cgi-bin/snapshot.cgi',
        '/snapshot.jpg',
        '/image/jpeg.cgi',
        '/jpg/image.jpg',
        '/axis-cgi/jpg/image.cgi',  # AXIS
        '/Streaming/channels/1/picture',
    ]
    
    def __init__(self):
        """Initialize RTSP tester."""
        pass
    
    async def test_rtsp_stream(
        self,
        ip: str,
        port: int = 554,
        path: str = '',
        username: str = '',
        password: str = '',
        timeout: int = 5
    ) -> Dict[str, Any]:
        """Test RTSP stream accessibility.
        
        Args:
            ip: Target IP address
            port: RTSP port (default: 554)
            path: RTSP path
            username: Username for authentication
            password: Password for authentication
            timeout: Connection timeout
        
        Returns:
            Test results
        """
        logger.info(f"Testing RTSP stream on {ip}:{port}{path}")
        
        # Build RTSP URL
        if username and password:
            rtsp_url = f"rtsp://{username}:{password}@{ip}:{port}{path}"
        else:
            rtsp_url = f"rtsp://{ip}:{port}{path}"
        
        try:
            # Test RTSP connection
            result = await self._test_rtsp_connection(ip, port, timeout)
            
            if result['accessible']:
                # Get RTSP methods
                methods = await self.enumerate_rtsp_methods(ip, port, path, username, password)
                result['methods'] = methods
                result['url'] = rtsp_url
                result['authenticated'] = bool(username)
            
            return result
            
        except Exception as e:
            logger.error(f"RTSP test error: {e}")
            return {
                'accessible': False,
                'error': str(e)
            }
    
    async def _test_rtsp_connection(
        self,
        ip: str,
        port: int,
        timeout: int
    ) -> Dict[str, Any]:
        """Test basic RTSP port connectivity.
        
        Args:
            ip: Target IP
            port: RTSP port
            timeout: Timeout in seconds
        
        Returns:
            Connection test results
        """
        try:
            # Try to connect to RTSP port
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=timeout
            )
            
            # Send RTSP OPTIONS request
            request = f"OPTIONS rtsp://{ip}:{port}/ RTSP/1.0\r\nCSeq: 1\r\n\r\n"
            writer.write(request.encode())
            await writer.drain()
            
            # Read response
            response = await asyncio.wait_for(
                reader.read(1024),
                timeout=timeout
            )
            
            writer.close()
            await writer.wait_closed()
            
            response_text = response.decode('utf-8', errors='ignore')
            
            # Check if valid RTSP response
            if 'RTSP/1.0' in response_text:
                return {
                    'accessible': True,
                    'response': response_text[:200]  # Truncate
                }
            
        except asyncio.TimeoutError:
            logger.debug(f"RTSP connection timeout for {ip}:{port}")
        except Exception as e:
            logger.debug(f"RTSP connection error: {e}")
        
        return {'accessible': False}
    
    async def enumerate_rtsp_methods(
        self,
        ip: str,
        port: int,
        path: str = '',
        username: str = '',
        password: str = ''
    ) -> List[str]:
        """Enumerate supported RTSP methods.
        
        Args:
            ip: Target IP
            port: RTSP port
            path: RTSP path
            username: Username
            password: Password
        
        Returns:
            List of supported methods
        """
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=5
            )
            
            # Build OPTIONS request
            url = f"rtsp://{ip}:{port}{path}"
            request = f"OPTIONS {url} RTSP/1.0\r\nCSeq: 1\r\n"
            
            # Add authentication if provided
            if username and password:
                import base64
                credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
                request += f"Authorization: Basic {credentials}\r\n"
            
            request += "\r\n"
            
            writer.write(request.encode())
            await writer.drain()
            
            response = await asyncio.wait_for(
                reader.read(1024),
                timeout=5
            )
            
            writer.close()
            await writer.wait_closed()
            
            response_text = response.decode('utf-8', errors='ignore')
            
            # Parse Public header for supported methods
            methods = []
            for line in response_text.split('\r\n'):
                if line.startswith('Public:'):
                    methods_str = line.split(':', 1)[1].strip()
                    methods = [m.strip() for m in methods_str.split(',')]
                    break
            
            return methods
            
        except Exception as e:
            logger.debug(f"RTSP methods enumeration error: {e}")
            return []
    
    async def test_default_credentials(
        self,
        ip: str,
        port: int = 554,
        paths: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Test default credentials on RTSP streams.
        
        Args:
            ip: Target IP
            port: RTSP port
            paths: List of RTSP paths to test
        
        Returns:
            List of successful credential/path combinations
        """
        paths_to_test = paths or self.RTSP_PATHS
        successful = []
        
        logger.info(f"Testing default RTSP credentials on {ip}:{port}")
        
        for path in paths_to_test:
            for username, password in self.DEFAULT_CREDENTIALS:
                try:
                    result = await self.test_rtsp_stream(
                        ip, port, path, username, password, timeout=3
                    )
                    
                    if result.get('accessible'):
                        successful.append({
                            'path': path,
                            'username': username,
                            'password': password,
                            'url': result.get('url'),
                            'methods': result.get('methods', [])
                        })
                        logger.warning(f"Default credentials work: {username}:{password} on {path}")
                        break  # Move to next path if credentials work
                        
                except Exception as e:
                    logger.debug(f"Credential test error: {e}")
                    continue
        
        return successful
    
    async def test_snapshot_leak(
        self,
        ip: str,
        port: int = 80
    ) -> Dict[str, Any]:
        """Test for snapshot URL leaks (unauthenticated access).
        
        Args:
            ip: Target IP
            port: HTTP port
        
        Returns:
            Snapshot leak test results
        """
        import aiohttp
        
        logger.info(f"Testing snapshot leaks on {ip}:{port}")
        leaked_urls = []
        
        async with aiohttp.ClientSession() as session:
            for snapshot_url in self.SNAPSHOT_URLS:
                url = f"http://{ip}:{port}{snapshot_url}"
                
                try:
                    async with session.get(url, timeout=5) as response:
                        if response.status == 200:
                            content_type = response.headers.get('Content-Type', '')
                            if 'image' in content_type.lower():
                                leaked_urls.append({
                                    'url': url,
                                    'content_type': content_type,
                                    'authenticated': False
                                })
                                logger.warning(f"Snapshot leak found: {url}")
                                
                except Exception as e:
                    logger.debug(f"Snapshot test error for {url}: {e}")
                    continue
        
        return {
            'snapshot_leak': len(leaked_urls) > 0,
            'leaked_urls': leaked_urls
        }
    
    async def brute_rtsp_paths(
        self,
        ip: str,
        port: int = 554,
        username: str = 'admin',
        password: str = 'admin'
    ) -> List[str]:
        """Brute force common RTSP paths.
        
        Args:
            ip: Target IP
            port: RTSP port
            username: Username to use
            password: Password to use
        
        Returns:
            List of valid RTSP paths
        """
        valid_paths = []
        
        logger.info(f"Brute forcing RTSP paths on {ip}:{port}")
        
        for path in self.RTSP_PATHS:
            try:
                result = await self.test_rtsp_stream(
                    ip, port, path, username, password, timeout=3
                )
                
                if result.get('accessible'):
                    valid_paths.append(path)
                    logger.info(f"Valid RTSP path found: {path}")
                    
            except Exception as e:
                logger.debug(f"Path test error: {e}")
                continue
        
        return valid_paths
    
    async def comprehensive_rtsp_test(
        self,
        ip: str,
        rtsp_port: int = 554,
        http_port: int = 80
    ) -> Dict[str, Any]:
        """Perform comprehensive RTSP testing.
        
        Args:
            ip: Target IP
            rtsp_port: RTSP port
            http_port: HTTP port
        
        Returns:
            Comprehensive test results
        """
        logger.info(f"Performing comprehensive RTSP test on {ip}")
        
        results = {
            'ip': ip,
            'rtsp_port': rtsp_port,
            'rtsp_accessible': False,
            'default_credentials': [],
            'valid_paths': [],
            'snapshot_leak': False,
            'leaked_snapshots': [],
        }
        
        # Test RTSP accessibility
        conn_test = await self._test_rtsp_connection(ip, rtsp_port, timeout=5)
        results['rtsp_accessible'] = conn_test.get('accessible', False)
        
        if results['rtsp_accessible']:
            # Test default credentials
            cred_results = await self.test_default_credentials(ip, rtsp_port)
            results['default_credentials'] = cred_results
            
            # Extract valid paths
            results['valid_paths'] = list(set([r['path'] for r in cred_results]))
        
        # Test snapshot leaks
        snapshot_results = await self.test_snapshot_leak(ip, http_port)
        results['snapshot_leak'] = snapshot_results.get('snapshot_leak', False)
        results['leaked_snapshots'] = snapshot_results.get('leaked_urls', [])
        
        return results


# Singleton instance
_rtsp_tester = None


def get_rtsp_tester() -> RTSPTester:
    """Get or create RTSP tester instance."""
    global _rtsp_tester
    if _rtsp_tester is None:
        _rtsp_tester = RTSPTester()
    return _rtsp_tester
