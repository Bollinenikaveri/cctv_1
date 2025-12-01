"""Attack path generator for CCTV/DVR vulnerability assessment.

This module simulates step-by-step attack chains based on discovered
vulnerabilities and misconfigurations.
"""

import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


class AttackPathGenerator:
    """Generate attack paths based on device vulnerabilities."""
    
    def generate_attack_path(self, device_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate step-by-step attack chain for device.
        
        Args:
            device_data: Device scan data
            
        Returns:
            List of attack steps
        """
        attack_steps = []
        
        # Step 1: Reconnaissance
        attack_steps.append({
            'step': 1,
            'phase': 'Reconnaissance',
            'action': 'Port scanning and service enumeration',
            'details': f"Discovered {device_data.get('open_ports_count', 0)} open ports",
            'tools': ['nmap', 'masscan'],
            'difficulty': 'Easy',
            'detected': device_data.get('open_ports_count', 0) > 0
        })
        
        # Step 2: Service Enumeration
        open_ports = device_data.get('ports', [])
        services = [p.get('service', 'unknown') for p in open_ports if p.get('state') == 'open']
        
        attack_steps.append({
            'step': 2,
            'phase': 'Service Enumeration',
            'action': 'Identify exposed services and versions',
            'details': f"Services: {', '.join(services[:5])}",
            'tools': ['nmap -sV', 'banner grabbing'],
            'difficulty': 'Easy',
            'detected': len(services) > 0
        })
        
        # Step 3: Vulnerability Discovery
        vuln_count = device_data.get('vuln_count', 0)
        attack_steps.append({
            'step': 3,
            'phase': 'Vulnerability Discovery',
            'action': 'Identify CVEs and misconfigurations',
            'details': f"Found {vuln_count} vulnerabilities",
            'tools': ['CVE databases', 'exploit-db'],
            'difficulty': 'Medium',
            'detected': vuln_count > 0
        })
        
        # Step 4: Authentication Bypass
        onvif_auth = device_data.get('onvif', {}).get('authenticated', False)
        rtsp = device_data.get('rtsp', {})
        
        if onvif_auth or rtsp.get('default_credentials'):
            attack_steps.append({
                'step': 4,
                'phase': 'Authentication Bypass',
                'action': 'Exploit default or weak credentials',
                'details': 'ONVIF or RTSP accessible with default credentials',
                'tools': ['Hydra', 'Medusa', 'credential lists'],
                'difficulty': 'Easy',
                'detected': True,
                'impact': 'High'
            })
        else:
            attack_steps.append({
                'step': 4,
                'phase': 'Authentication Bypass',
                'action': 'Brute force or exploit authentication vulnerabilities',
                'details': 'May require brute force or CVE exploitation',
                'tools': ['Hydra', 'Metasploit'],
                'difficulty': 'Medium',
                'detected': False
            })
        
        # Step 5: Exploitation
        if vuln_count > 0:
            attack_steps.append({
                'step': 5,
                'phase': 'Exploitation',
                'action': 'Execute CVE exploits or firmware vulnerabilities',
                'details': f"Exploit one of {vuln_count} vulnerabilities",
                'tools': ['Metasploit', 'public exploits'],
                'difficulty': 'Medium' if vuln_count > 3 else 'Hard',
                'detected': True,
                'impact': 'Critical'
            })
        
        # Step 6: Stream Access
        if rtsp.get('rtsp_accessible') or rtsp.get('snapshot_leak'):
            attack_steps.append({
                'step': 6,
                'phase': 'Stream Access',
                'action': 'Access live RTSP streams or snapshots',
                'details': 'Unauthorized access to camera feeds',
                'tools': ['VLC', 'FFmpeg', 'curl'],
                'difficulty': 'Easy',
                'detected': True,
                'impact': 'Critical',
                'cia_impact': {
                    'confidentiality': 'High',
                    'integrity': 'Low',
                    'availability': 'Low'
                }
            })
        
        # Step 7: Persistence
        if 23 in [p.get('port') for p in open_ports]:  # Telnet
            attack_steps.append({
                'step': 7,
                'phase': 'Persistence',
                'action': 'Establish backdoor via Telnet',
                'details': 'Telnet service allows persistent access',
                'tools': ['netcat', 'custom backdoor'],
                'difficulty': 'Medium',
                'detected': True,
                'impact': 'Critical'
            })
        
        # Step 8: Lateral Movement
        attack_steps.append({
            'step': 8,
            'phase': 'Lateral Movement',
            'action': 'Pivot to internal network',
            'details': 'Use compromised camera as pivot point',
            'tools': ['SSH tunneling', 'proxychains'],
            'difficulty': 'Hard',
            'detected': False
        })
        
        return attack_steps


# Singleton instance
_attack_path_generator = None


def get_attack_path_generator() -> AttackPathGenerator:
    """Get or create attack path generator instance."""
    global _attack_path_generator
    if _attack_path_generator is None:
        _attack_path_generator = AttackPathGenerator()
    return _attack_path_generator
