"""
Synthetic Data Generator for CCTV Security System
Generates realistic test data with worldwide CCTV devices, vulnerabilities, and locations
"""

import json
import random
import csv
from datetime import datetime, timedelta
from typing import List, Dict
import os

# CCTV Manufacturers and their popular models
MANUFACTURERS = {
    'Hikvision': {
        'models': ['DS-2CD2032-I', 'DS-2CD2142FWD-I', 'DS-7608NI-E2', 'DS-2CD2385G1', 
                   'DS-2CD2T85G1', 'DS-7616NI-K2', 'DS-2DE4425IW-DE', 'DS-2CD2383G0'],
        'firmware_versions': ['V5.5.0', 'V5.6.3', 'V5.7.1', 'V5.4.5', 'V5.3.9', 'V5.2.0'],
        'device_types': ['IP Camera', 'NVR', 'PTZ Camera', 'Dome Camera']
    },
    'Dahua': {
        'models': ['IPC-HFW4431S', 'DH-SD59230U-HNI', 'DHI-NVR4216-16P', 'IPC-HDW5231R-Z',
                   'DH-IPC-HFW2831S', 'DHI-NVR5432-4KS2', 'SD22204UE-GN', 'IPC-HDBW4433R-ZS'],
        'firmware_versions': ['V2.800.0000000.24.R', 'V2.622.0000000.23.R', 'V3.216.0001.0', 
                             'V2.820.0000000.18.R', 'V2.640.0000000.25.R'],
        'device_types': ['IP Camera', 'NVR', 'PTZ Camera', 'Bullet Camera']
    },
    'Axis': {
        'models': ['M3045-V', 'P3367-VE', 'Q6045-E', 'M1065-LW', 'P1435-LE', 'Q1615-E', 
                   'M3046-V', 'P3245-LVE'],
        'firmware_versions': ['9.80.1', '10.2.0', '10.4.2', '9.70.3', '10.1.0', '9.60.2'],
        'device_types': ['IP Camera', 'PTZ Camera', 'Dome Camera', 'Network Camera']
    },
    'Vivotek': {
        'models': ['IB8369', 'FD8367-V', 'ND8322P', 'IP8332-C', 'FD9181-HT', 'SD9362-EHL',
                   'IB9387-HT', 'FD8382-TV'],
        'firmware_versions': ['0106a', '0200a', '0107d', '0105c', '0108a'],
        'device_types': ['IP Camera', 'Dome Camera', 'Bullet Camera', 'PTZ Camera']
    },
    'Foscam': {
        'models': ['FI9821W', 'FI9805W', 'FI9900P', 'R2', 'C1', 'FI9803P', 'FI9961EP'],
        'firmware_versions': ['2.x.2.6', '2.x.1.8', '1.11.1.18', '2.x.2.9', '1.9.3.18'],
        'device_types': ['IP Camera', 'PTZ Camera', 'Indoor Camera', 'Outdoor Camera']
    },
    'Panasonic': {
        'models': ['WV-S1531LN', 'WV-SFV631L', 'WV-X6531N', 'WV-S2531LN', 'WV-SFN631L'],
        'firmware_versions': ['2.65', '2.70', '2.53', '2.62', '2.80'],
        'device_types': ['IP Camera', 'Dome Camera', 'PTZ Camera', 'Network Camera']
    },
    'Sony': {
        'models': ['SNC-EB630', 'SNC-DH240', 'SNC-ER580', 'SNC-VB600', 'SNC-CH140'],
        'firmware_versions': ['1.82.00', '1.90.00', '1.75.00', '1.88.00'],
        'device_types': ['IP Camera', 'Dome Camera', 'PTZ Camera']
    },
    'Bosch': {
        'models': ['AUTODOME IP 5000', 'FLEXIDOME IP 7000', 'DINION IP 6000', 'MIC IP 7000'],
        'firmware_versions': ['7.30', '7.40', '7.20', '7.50'],
        'device_types': ['IP Camera', 'Dome Camera', 'PTZ Camera']
    },
    'CP Plus': {
        'models': ['CP-UNC-TA21L3-V3', 'CP-UVR-0801E1-CS', 'CP-UNC-DA13L2-DS', 'CP-UVR-1601K1'],
        'firmware_versions': ['V5.0.1', 'V5.1.2', 'V4.9.8', 'V5.2.0'],
        'device_types': ['IP Camera', 'NVR', 'Dome Camera', 'Bullet Camera']
    }
}

# Real CVE vulnerabilities for CCTV devices
CCTV_VULNERABILITIES = {
    'Hikvision': [
        {
            'cve_id': 'CVE-2021-36260',
            'name': 'Command Injection Vulnerability',
            'description': 'Command injection vulnerability in web server allows remote attackers to execute arbitrary code',
            'cvss_score': 9.8,
            'severity': 'CRITICAL',
            'affected_versions': ['V5.5.0', 'V5.4.5', 'V5.3.9'],
            'attack_vector': 'Network',
            'exploit_available': True
        },
        {
            'cve_id': 'CVE-2017-7921',
            'name': 'Unauthorized Access to Video Streams',
            'description': 'Backdoor account allows unauthenticated access to video streams',
            'cvss_score': 9.1,
            'severity': 'CRITICAL',
            'affected_versions': ['V5.2.0', 'V5.3.9'],
            'attack_vector': 'Network',
            'exploit_available': True
        },
        {
            'cve_id': 'CVE-2021-33044',
            'name': 'Authentication Bypass',
            'description': 'Authentication bypass in web interface allows unauthorized configuration changes',
            'cvss_score': 7.8,
            'severity': 'HIGH',
            'affected_versions': ['V5.4.5', 'V5.5.0'],
            'attack_vector': 'Network',
            'exploit_available': False
        },
        {
            'cve_id': 'CVE-2020-25078',
            'name': 'RTSP Stream Exposure',
            'description': 'RTSP streams accessible without authentication',
            'cvss_score': 7.5,
            'severity': 'HIGH',
            'affected_versions': ['V5.3.9', 'V5.2.0'],
            'attack_vector': 'Network',
            'exploit_available': True
        }
    ],
    'Dahua': [
        {
            'cve_id': 'CVE-2017-7995',
            'name': 'Remote Code Execution',
            'description': 'Buffer overflow in web server allows remote code execution',
            'cvss_score': 9.8,
            'severity': 'CRITICAL',
            'affected_versions': ['V2.622.0000000.23.R', 'V2.640.0000000.25.R'],
            'attack_vector': 'Network',
            'exploit_available': True
        },
        {
            'cve_id': 'CVE-2020-9497',
            'name': 'Directory Traversal',
            'description': 'Path traversal vulnerability allows access to sensitive files',
            'cvss_score': 7.5,
            'severity': 'HIGH',
            'affected_versions': ['V2.800.0000000.24.R'],
            'attack_vector': 'Network',
            'exploit_available': True
        },
        {
            'cve_id': 'CVE-2019-3948',
            'name': 'Credential Disclosure',
            'description': 'Credentials stored in plaintext accessible via HTTP',
            'cvss_score': 9.1,
            'severity': 'CRITICAL',
            'affected_versions': ['V2.622.0000000.23.R'],
            'attack_vector': 'Network',
            'exploit_available': True
        }
    ],
    'Axis': [
        {
            'cve_id': 'CVE-2018-10658',
            'name': 'CSRF Vulnerability',
            'description': 'Cross-site request forgery allows unauthorized actions',
            'cvss_score': 6.5,
            'severity': 'MEDIUM',
            'affected_versions': ['9.60.2', '9.70.3'],
            'attack_vector': 'Network',
            'exploit_available': False
        },
        {
            'cve_id': 'CVE-2019-5966',
            'name': 'Privilege Escalation',
            'description': 'Local privilege escalation via configuration file manipulation',
            'cvss_score': 7.8,
            'severity': 'HIGH',
            'affected_versions': ['9.80.1'],
            'attack_vector': 'Local',
            'exploit_available': False
        }
    ],
    'Vivotek': [
        {
            'cve_id': 'CVE-2018-11526',
            'name': 'Authentication Bypass',
            'description': 'Authentication can be bypassed via crafted HTTP requests',
            'cvss_score': 9.8,
            'severity': 'CRITICAL',
            'affected_versions': ['0106a', '0105c'],
            'attack_vector': 'Network',
            'exploit_available': True
        },
        {
            'cve_id': 'CVE-2019-3929',
            'name': 'Stack Overflow',
            'description': 'Stack-based buffer overflow in RTSP handler',
            'cvss_score': 8.1,
            'severity': 'HIGH',
            'affected_versions': ['0107d'],
            'attack_vector': 'Network',
            'exploit_available': False
        }
    ],
    'Foscam': [
        {
            'cve_id': 'CVE-2017-2849',
            'name': 'Hardcoded Credentials',
            'description': 'Hardcoded credentials in firmware allow backdoor access',
            'cvss_score': 9.8,
            'severity': 'CRITICAL',
            'affected_versions': ['1.11.1.18', '2.x.1.8'],
            'attack_vector': 'Network',
            'exploit_available': True
        },
        {
            'cve_id': 'CVE-2018-6830',
            'name': 'Command Injection',
            'description': 'OS command injection via CGI scripts',
            'cvss_score': 9.0,
            'severity': 'CRITICAL',
            'affected_versions': ['2.x.2.6'],
            'attack_vector': 'Network',
            'exploit_available': True
        }
    ],
    'Generic': [
        {
            'cve_id': 'CVE-2014-3566',
            'name': 'SSLv3 POODLE',
            'description': 'Weak encryption protocols (SSLv3) vulnerable to POODLE attack',
            'cvss_score': 5.3,
            'severity': 'MEDIUM',
            'affected_versions': ['All'],
            'attack_vector': 'Network',
            'exploit_available': True
        },
        {
            'cve_id': 'CVE-2020-12695',
            'name': 'UPnP Vulnerability',
            'description': 'UPnP implementation allows unauthorized network access',
            'cvss_score': 6.5,
            'severity': 'MEDIUM',
            'affected_versions': ['All'],
            'attack_vector': 'Network',
            'exploit_available': True
        }
    ]
}

# Global locations (countries with major cities)
GLOBAL_LOCATIONS = {
    'United States': {
        'country_code': 'US',
        'cities': ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 
                   'San Antonio', 'San Diego', 'Dallas', 'San Jose'],
        'ip_ranges': ['192.168.1.0/24', '10.0.0.0/24', '172.16.0.0/24']
    },
    'United Kingdom': {
        'country_code': 'GB',
        'cities': ['London', 'Manchester', 'Birmingham', 'Leeds', 'Glasgow', 'Liverpool'],
        'ip_ranges': ['192.168.2.0/24', '10.1.0.0/24']
    },
    'India': {
        'country_code': 'IN',
        'cities': ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata', 'Pune'],
        'ip_ranges': ['192.168.3.0/24', '10.2.0.0/24']
    },
    'China': {
        'country_code': 'CN',
        'cities': ['Beijing', 'Shanghai', 'Guangzhou', 'Shenzhen', 'Chengdu', 'Hangzhou'],
        'ip_ranges': ['192.168.4.0/24', '10.3.0.0/24']
    },
    'Germany': {
        'country_code': 'DE',
        'cities': ['Berlin', 'Munich', 'Frankfurt', 'Hamburg', 'Cologne', 'Stuttgart'],
        'ip_ranges': ['192.168.5.0/24', '10.4.0.0/24']
    },
    'France': {
        'country_code': 'FR',
        'cities': ['Paris', 'Marseille', 'Lyon', 'Toulouse', 'Nice', 'Nantes'],
        'ip_ranges': ['192.168.6.0/24', '10.5.0.0/24']
    },
    'Japan': {
        'country_code': 'JP',
        'cities': ['Tokyo', 'Osaka', 'Nagoya', 'Sapporo', 'Fukuoka', 'Kobe'],
        'ip_ranges': ['192.168.7.0/24', '10.6.0.0/24']
    },
    'Brazil': {
        'country_code': 'BR',
        'cities': ['São Paulo', 'Rio de Janeiro', 'Brasília', 'Salvador', 'Fortaleza'],
        'ip_ranges': ['192.168.8.0/24', '10.7.0.0/24']
    },
    'Australia': {
        'country_code': 'AU',
        'cities': ['Sydney', 'Melbourne', 'Brisbane', 'Perth', 'Adelaide'],
        'ip_ranges': ['192.168.9.0/24', '10.8.0.0/24']
    },
    'Canada': {
        'country_code': 'CA',
        'cities': ['Toronto', 'Montreal', 'Vancouver', 'Calgary', 'Ottawa'],
        'ip_ranges': ['192.168.10.0/24', '10.9.0.0/24']
    }
}

# Network configurations
NETWORK_CONFIGS = [
    {'port_80': True, 'port_443': False, 'port_554': True, 'port_8000': True},
    {'port_80': True, 'port_443': True, 'port_554': True, 'port_8000': False},
    {'port_80': True, 'port_443': False, 'port_554': True, 'port_8000': False},
    {'port_80': False, 'port_443': True, 'port_554': True, 'port_8000': True},
]


def generate_ip_address(country_name: str) -> str:
    """Generate IP address based on country"""
    base_range = random.choice(GLOBAL_LOCATIONS[country_name]['ip_ranges'])
    base = base_range.split('/')[0].rsplit('.', 1)[0]
    last_octet = random.randint(1, 254)
    return f"{base}.{last_octet}"


def generate_coordinates(city: str, country: str) -> tuple:
    """Generate realistic GPS coordinates for cities"""
    coords_map = {
        'New York': (40.7128, -74.0060),
        'London': (51.5074, -0.1278),
        'Mumbai': (19.0760, 72.8777),
        'Beijing': (39.9042, 116.4074),
        'Berlin': (52.5200, 13.4050),
        'Paris': (48.8566, 2.3522),
        'Tokyo': (35.6762, 139.6503),
        'São Paulo': (-23.5505, -46.6333),
        'Sydney': (-33.8688, 151.2093),
        'Toronto': (43.6532, -79.3832),
    }
    
    base_coords = coords_map.get(city, (0.0, 0.0))
    # Add small random offset
    lat = base_coords[0] + random.uniform(-0.5, 0.5)
    lon = base_coords[1] + random.uniform(-0.5, 0.5)
    return round(lat, 6), round(lon, 6)


def select_vulnerabilities(manufacturer: str, firmware: str) -> List[Dict]:
    """Select vulnerabilities for a device based on manufacturer and firmware"""
    vulns = []
    
    # Add manufacturer-specific vulnerabilities
    if manufacturer in CCTV_VULNERABILITIES:
        for vuln in CCTV_VULNERABILITIES[manufacturer]:
            if firmware in vuln['affected_versions'] or random.random() < 0.3:
                vulns.append(vuln.copy())
    
    # Add generic vulnerabilities
    for vuln in CCTV_VULNERABILITIES['Generic']:
        if random.random() < 0.4:
            vulns.append(vuln.copy())
    
    return vulns


def calculate_risk_score(vulnerabilities: List[Dict], network_config: Dict) -> float:
    """Calculate risk score based on vulnerabilities and configuration"""
    if not vulnerabilities:
        return random.uniform(10, 25)
    
    # Base score from vulnerabilities
    cvss_scores = [v['cvss_score'] for v in vulnerabilities]
    avg_cvss = sum(cvss_scores) / len(cvss_scores)
    
    # Adjust for network exposure
    exposure_multiplier = 1.0
    if network_config.get('port_80') and not network_config.get('port_443'):
        exposure_multiplier += 0.2  # HTTP only, no HTTPS
    if network_config.get('port_554'):
        exposure_multiplier += 0.1  # RTSP exposed
    
    risk_score = (avg_cvss / 10.0) * 100 * exposure_multiplier
    return min(round(risk_score, 2), 100.0)


def generate_synthetic_devices(num_devices: int = 500) -> List[Dict]:
    """Generate synthetic CCTV device data"""
    devices = []
    
    for i in range(num_devices):
        # Select random manufacturer and model
        manufacturer = random.choice(list(MANUFACTURERS.keys()))
        manufacturer_data = MANUFACTURERS[manufacturer]
        
        model = random.choice(manufacturer_data['models'])
        firmware = random.choice(manufacturer_data['firmware_versions'])
        device_type = random.choice(manufacturer_data['device_types'])
        
        # Select location
        country = random.choice(list(GLOBAL_LOCATIONS.keys()))
        country_data = GLOBAL_LOCATIONS[country]
        city = random.choice(country_data['cities'])
        
        # Generate network details
        ip_address = generate_ip_address(country)
        mac_address = ':'.join(['{:02x}'.format(random.randint(0, 255)) for _ in range(6)])
        network_config = random.choice(NETWORK_CONFIGS)
        
        # Get coordinates
        latitude, longitude = generate_coordinates(city, country)
        
        # Select vulnerabilities
        vulnerabilities = select_vulnerabilities(manufacturer, firmware)
        
        # Calculate risk
        risk_score = calculate_risk_score(vulnerabilities, network_config)
        
        # Determine risk level
        if risk_score >= 80:
            risk_level = 'CRITICAL'
        elif risk_score >= 60:
            risk_level = 'HIGH'
        elif risk_score >= 40:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'LOW'
        
        # Open ports
        open_ports = []
        if network_config.get('port_80'):
            open_ports.append({'port': 80, 'service': 'HTTP', 'protocol': 'tcp'})
        if network_config.get('port_443'):
            open_ports.append({'port': 443, 'service': 'HTTPS', 'protocol': 'tcp'})
        if network_config.get('port_554'):
            open_ports.append({'port': 554, 'service': 'RTSP', 'protocol': 'tcp'})
        if network_config.get('port_8000'):
            open_ports.append({'port': 8000, 'service': 'HTTP-Alt', 'protocol': 'tcp'})
        
        # Add manufacturer-specific ports
        if manufacturer == 'Dahua':
            open_ports.append({'port': 37777, 'service': 'Dahua DVR', 'protocol': 'tcp'})
        elif manufacturer == 'Hikvision':
            open_ports.append({'port': 34567, 'service': 'Hikvision SADP', 'protocol': 'tcp'})
        
        # Generate device
        device = {
            'device_id': f'CCTV-{i+1:05d}',
            'ip_address': ip_address,
            'mac_address': mac_address,
            'manufacturer': manufacturer,
            'model': model,
            'firmware_version': firmware,
            'device_type': device_type,
            'country': country,
            'country_code': country_data['country_code'],
            'city': city,
            'latitude': latitude,
            'longitude': longitude,
            'open_ports': open_ports,
            'network_config': network_config,
            'vulnerabilities': vulnerabilities,
            'vulnerability_count': len(vulnerabilities),
            'risk_score': risk_score,
            'risk_level': risk_level,
            'rtsp_exposed': network_config.get('port_554', False),
            'http_only': network_config.get('port_80', False) and not network_config.get('port_443', False),
            'default_creds_risk': any('credential' in v['name'].lower() or 'authentication' in v['name'].lower() 
                                     for v in vulnerabilities),
            'outdated_firmware': random.random() < 0.3,
            'last_scan_date': (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat(),
            'discovery_date': (datetime.now() - timedelta(days=random.randint(1, 365))).isoformat(),
            'online_status': random.choice(['online', 'online', 'online', 'offline']),
            'uptime_days': random.randint(1, 365) if random.random() > 0.2 else 0
        }
        
        devices.append(device)
    
    return devices


def save_as_json(devices: List[Dict], filename: str = 'synthetic_cctv_dataset.json'):
    """Save dataset as JSON"""
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    os.makedirs(output_dir, exist_ok=True)
    
    filepath = os.path.join(output_dir, filename)
    
    with open(filepath, 'w') as f:
        json.dump(devices, f, indent=2)
    
    print(f"[+] JSON dataset saved to: {filepath}")
    return filepath


def save_as_csv(devices: List[Dict], filename: str = 'synthetic_cctv_dataset.csv'):
    """Save dataset as CSV"""
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    os.makedirs(output_dir, exist_ok=True)
    
    filepath = os.path.join(output_dir, filename)
    
    # Flatten data for CSV
    csv_data = []
    for device in devices:
        row = {
            'device_id': device['device_id'],
            'ip_address': device['ip_address'],
            'mac_address': device['mac_address'],
            'manufacturer': device['manufacturer'],
            'model': device['model'],
            'firmware_version': device['firmware_version'],
            'device_type': device['device_type'],
            'country': device['country'],
            'country_code': device['country_code'],
            'city': device['city'],
            'latitude': device['latitude'],
            'longitude': device['longitude'],
            'open_ports': ','.join([f"{p['port']}/{p['service']}" for p in device['open_ports']]),
            'vulnerability_count': device['vulnerability_count'],
            'vulnerabilities': '; '.join([f"{v['cve_id']}: {v['name']}" for v in device['vulnerabilities']]),
            'risk_score': device['risk_score'],
            'risk_level': device['risk_level'],
            'rtsp_exposed': device['rtsp_exposed'],
            'http_only': device['http_only'],
            'default_creds_risk': device['default_creds_risk'],
            'outdated_firmware': device['outdated_firmware'],
            'last_scan_date': device['last_scan_date'],
            'online_status': device['online_status']
        }
        csv_data.append(row)
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        if csv_data:
            writer = csv.DictWriter(f, fieldnames=csv_data[0].keys())
            writer.writeheader()
            writer.writerows(csv_data)
    
    print(f"[+] CSV dataset saved to: {filepath}")
    return filepath


def generate_statistics(devices: List[Dict]) -> Dict:
    """Generate statistics from the dataset"""
    stats = {
        'total_devices': len(devices),
        'by_manufacturer': {},
        'by_country': {},
        'by_risk_level': {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0},
        'total_vulnerabilities': 0,
        'devices_with_vulnerabilities': 0,
        'most_common_vulnerabilities': {},
        'avg_risk_score': 0,
        'devices_online': 0,
        'devices_offline': 0,
        'rtsp_exposed_count': 0,
        'http_only_count': 0,
        'default_creds_risk_count': 0
    }
    
    for device in devices:
        # By manufacturer
        mfg = device['manufacturer']
        stats['by_manufacturer'][mfg] = stats['by_manufacturer'].get(mfg, 0) + 1
        
        # By country
        country = device['country']
        stats['by_country'][country] = stats['by_country'].get(country, 0) + 1
        
        # By risk level
        stats['by_risk_level'][device['risk_level']] += 1
        
        # Vulnerabilities
        stats['total_vulnerabilities'] += device['vulnerability_count']
        if device['vulnerability_count'] > 0:
            stats['devices_with_vulnerabilities'] += 1
        
        # Count specific vulnerabilities
        for vuln in device['vulnerabilities']:
            cve_id = vuln['cve_id']
            stats['most_common_vulnerabilities'][cve_id] = \
                stats['most_common_vulnerabilities'].get(cve_id, 0) + 1
        
        # Online status
        if device['online_status'] == 'online':
            stats['devices_online'] += 1
        else:
            stats['devices_offline'] += 1
        
        # Security flags
        if device['rtsp_exposed']:
            stats['rtsp_exposed_count'] += 1
        if device['http_only']:
            stats['http_only_count'] += 1
        if device['default_creds_risk']:
            stats['default_creds_risk_count'] += 1
    
    # Calculate average risk score
    stats['avg_risk_score'] = round(sum(d['risk_score'] for d in devices) / len(devices), 2)
    
    return stats


def main():
    """Main function to generate synthetic dataset"""
    print("=" * 60)
    print("CCTV Security System - Synthetic Data Generator")
    print("=" * 60)
    print()
    
    # Generate devices
    num_devices = 500
    print(f"[*] Generating {num_devices} synthetic CCTV devices...")
    devices = generate_synthetic_devices(num_devices)
    print(f"[+] Generated {len(devices)} devices")
    print()
    
    # Save datasets
    print("[*] Saving datasets...")
    json_file = save_as_json(devices)
    csv_file = save_as_csv(devices)
    print()
    
    # Generate statistics
    print("[*] Generating statistics...")
    stats = generate_statistics(devices)
    
    stats_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'dataset_statistics.json')
    with open(stats_file, 'w') as f:
        json.dump(stats, f, indent=2)
    print(f"[+] Statistics saved to: {stats_file}")
    print()
    
    # Display summary
    print("=" * 60)
    print("DATASET SUMMARY")
    print("=" * 60)
    print(f"Total Devices: {stats['total_devices']}")
    print(f"Devices Online: {stats['devices_online']}")
    print(f"Devices Offline: {stats['devices_offline']}")
    print()
    print("Risk Distribution:")
    for level, count in stats['by_risk_level'].items():
        percentage = (count / stats['total_devices']) * 100
        print(f"  {level:10s}: {count:3d} ({percentage:5.1f}%)")
    print()
    print(f"Total Vulnerabilities: {stats['total_vulnerabilities']}")
    print(f"Devices with Vulnerabilities: {stats['devices_with_vulnerabilities']}")
    print(f"Average Risk Score: {stats['avg_risk_score']}")
    print()
    print("Top 5 Manufacturers:")
    sorted_mfg = sorted(stats['by_manufacturer'].items(), key=lambda x: x[1], reverse=True)[:5]
    for mfg, count in sorted_mfg:
        print(f"  {mfg:15s}: {count:3d}")
    print()
    print("Top 5 Countries:")
    sorted_countries = sorted(stats['by_country'].items(), key=lambda x: x[1], reverse=True)[:5]
    for country, count in sorted_countries:
        print(f"  {country:20s}: {count:3d}")
    print()
    print("Security Issues:")
    print(f"  RTSP Exposed: {stats['rtsp_exposed_count']}")
    print(f"  HTTP Only (No HTTPS): {stats['http_only_count']}")
    print(f"  Default Credentials Risk: {stats['default_creds_risk_count']}")
    print()
    print("=" * 60)
    print("Dataset generation complete!")
    print("=" * 60)


if __name__ == '__main__':
    main()
