"""Mitigation recommendation engine for CCTV/DVR security.

This module generates prioritized, actionable mitigation recommendations
based on discovered vulnerabilities and security weaknesses.
"""

import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


class MitigationRecommender:
    """Generate prioritized mitigation recommendations."""
    
    def generate_recommendations(self, device_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate comprehensive mitigation recommendations.
        
        Args:
            device_data: Device scan data
            
        Returns:
            List of prioritized recommendations
        """
        recommendations = []
        priority_counter = 1
        
        # 1. Critical: Default Credentials
        if device_data.get('onvif', {}).get('authenticated'):
            recommendations.append({
                'priority': priority_counter,
                'severity': 'Critical',
                'issue': 'Default ONVIF Credentials Detected',
                'description': 'Device is accessible using default credentials',
                'recommendation': 'Change default username and password immediately',
                'steps': [
                    'Access device web interface',
                    'Navigate to user management/security settings',
                    'Change admin password to strong, unique password (min 16 chars)',
                    'Disable unused accounts',
                    'Enable two-factor authentication if available'
                ],
                'compliance': ['NIST 800-53 IA-5', 'CIS Controls 4.1'],
                'effort': 'Low',
                'impact': 'High'
            })
            priority_counter += 1
        
        rtsp_default = device_data.get('rtsp', {}).get('default_credentials', [])
        if rtsp_default:
            recommendations.append({
                'priority': priority_counter,
                'severity': 'Critical',
                'issue': 'Default RTSP Credentials',
                'description': f"RTSP accessible with: {', '.join(rtsp_default[:2])}",
                'recommendation': 'Change RTSP stream credentials',
                'steps': [
                    'Access camera RTSP settings',
                    'Enable authentication for RTSP streams',
                    'Set strong password',
                    'Restrict RTSP access to authorized IPs only'
                ],
                'compliance': ['OWASP Top 10 A07:2021'],
                'effort': 'Low',
                'impact': 'High'
            })
            priority_counter += 1
        
        # 2. Critical: Telnet Exposure
        ports = device_data.get('ports', [])
        if 23 in [p.get('port') for p in ports if p.get('state') == 'open']:
            recommendations.append({
                'priority': priority_counter,
                'severity': 'Critical',
                'issue': 'Telnet Service Enabled',
                'description': 'Unencrypted telnet service exposes credentials',
                'recommendation': 'Disable Telnet and use SSH instead',
                'steps': [
                    'Access device configuration',
                    'Disable Telnet service',
                    'Enable SSH with key-based authentication',
                    'Block port 23 at firewall level'
                ],
                'compliance': ['NIST 800-53 SC-8', 'CIS Controls 3.10'],
                'effort': 'Medium',
                'impact': 'High'
            })
            priority_counter += 1
        
        # 3. High: Firmware Outdated
        risk_score = device_data.get('risk_score', 0)
        if risk_score >= 30:
            recommendations.append({
                'priority': priority_counter,
                'severity': 'High',
                'issue': 'Outdated Firmware Detected',
                'description': 'Running potentially vulnerable firmware version',
                'recommendation': 'Update to latest firmware version',
                'steps': [
                    'Check manufacturer website for latest firmware',
                    'Download official firmware package',
                    'Backup device configuration',
                    'Apply firmware update',
                    'Verify update successful',
                    'Test camera functionality'
                ],
                'compliance': ['NIST 800-53 SI-2'],
                'effort': 'Medium',
                'impact': 'High'
            })
            priority_counter += 1
        
        # 4. High: No HTTPS
        http_open = 80 in [p.get('port') for p in ports if p.get('state') == 'open']
        https_open = 443 in [p.get('port') for p in ports if p.get('state') == 'open']
        
        if http_open and not https_open:
            recommendations.append({
                'priority': priority_counter,
                'severity': 'High',
                'issue': 'HTTP Only (No HTTPS)',
                'description': 'Web interface uses unencrypted HTTP',
                'recommendation': 'Enable HTTPS and disable HTTP',
                'steps': [
                    'Generate or import SSL/TLS certificate',
                    'Enable HTTPS in camera settings',
                    'Redirect HTTP to HTTPS',
                    'Disable HTTP access',
                    'Use strong TLS ciphers only (TLS 1.2+)'
                ],
                'compliance': ['OWASP A02:2021', 'PCI DSS 4.1'],
                'effort': 'Medium',
                'impact': 'Medium'
            })
            priority_counter += 1
        
        # 5. High: Snapshot Leak
        if device_data.get('rtsp',{}).get('snapshot_leak'):
            recommendations.append({
                'priority': priority_counter,
                'severity': 'High',
                'issue': 'Unauthenticated Snapshot Access',
                'description': 'Snapshots accessible without authentication',
                'recommendation': 'Enable authentication for snapshot URLs',
                'steps': [
                    'Access camera web interface',
                    'Navigate to snapshot/image settings',
                    'Enable authentication requirement',
                    'Restrict snapshot access to authorized users',
                    'Change snapshot URL paths if possible'
                ],
                'compliance': ['OWASP A01:2021'],
                'effort': 'Low',
                'impact': 'High'
            })
            priority_counter += 1
        
        # 6. Medium: Network Segmentation
        recommendations.append({
            'priority': priority_counter,
            'severity': 'Medium',
            'issue': 'Lack of Network Segmentation',
            'description': 'Camera accessible from general network',
            'recommendation': 'Isolate cameras in dedicated VLAN',
            'steps': [
                'Create dedicated camera VLAN',
                'Move all cameras to camera VLAN',
                'Implement firewall rules',
                'Allow only necessary traffic (NVR, management)',
                'Block internet access for cameras',
                'Monitor camera network traffic'
            ],
            'compliance': ['NIST 800-53 SC-7', 'CIS Controls 12.2'],
            'effort': 'High',
            'impact': 'Medium'
        })
        priority_counter += 1
        
        # 7. Medium: UPnP
        if any(p.get('port') == 1900 and p.get('state') == 'open' for p in ports):
            recommendations.append({
                'priority': priority_counter,
                'severity': 'Medium',
                'issue': 'UPnP Enabled',
                'description': 'Universal Plug and Play exposes device',
                'recommendation': 'Disable UPnP if not required',
                'steps': [
                    'Access camera settings',
                    'Disable UPnP/Auto-discovery features',
                    'Block port 1900 at firewall',
                    'Use static IP addressing'
                ],
                'compliance': ['CIS Controls 4.8'],
                'effort': 'Low',
                'impact': 'Medium'
            })
            priority_counter += 1
        
        # 8. Security Hardening General
        recommendations.append({
            'priority': priority_counter,
            'severity': 'Low',
            'issue': 'General Security Hardening',
            'description': 'Additional security measures recommended',
            'recommendation': 'Implement comprehensive hardening checklist',
            'steps': [
                'Enable audit logging',
                'Configure NTP for time synchronization',
                'Disable unused services and protocols',
                'Set strong SNMP community strings or disable SNMP',
                'Implement rate limiting for login attempts',
                'Regular security audit schedule',
                'Document camera locations and configurations'
            ],
            'compliance': ['NIST 800-53 AU-2', 'CIS Benchmark'],
            'effort': 'High',
            'impact': 'Low'
        })
        
        return recommendations


# Singleton instance
_mitigation_recommender = None


def get_mitigation_recommender() -> MitigationRecommender:
    """Get or create mitigation recommender instance."""
    global _mitigation_recommender
    if _mitigation_recommender is None:
        _mitigation_recommender = MitigationRecommender()
    return _mitigation_recommender
