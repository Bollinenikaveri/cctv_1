import asyncio
import logging
import sys
import os
import json

# Add backend directory to path
backend_path = os.path.join(os.getcwd(), 'backend')
sys.path.append(backend_path)
sys.path.append(os.getcwd())

from backend.modules.real_network_scanner import get_real_network_scanner

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

async def main():
    scanner = get_real_network_scanner()
    target = "10.177.249.159"
    scan_id = "test-comprehensive-scan"
    
    print(f"\n{'='*80}")
    print(f"Testing Comprehensive Scan on {target}")
    print(f"{'='*80}\n")
    
    # Mock websocket callback
    async def mock_callback(data):
        print(f"[{data.get('progress', 0):3d}%] {data.get('stage')}: {data.get('message')}")
    
    results = await scanner.run_real_scan(target, scan_id, mock_callback)
    
    print(f"\n{'='*80}")
    print("SCAN RESULTS SUMMARY")
    print(f"{'='*80}\n")
    
    # Check for devices
    devices = results.get('devices', [])
    print(f"Devices Found: {len(devices)}")
    
    if devices:
        device = devices[0]
        print(f"\n--- DEVICE IDENTITY ---")
        print(f"IP Address: {device.get('ip_address')}")
        print(f"MAC Address: {device.get('mac_address')}")
        print(f"Hostname: {device.get('hostname')}")
        print(f"Manufacturer: {device.get('manufacturer')}")
        print(f"Model: {device.get('model')}")
        print(f"Serial Number: {device.get('serial_number')}")
        print(f"Firmware Version: {device.get('firmware_version')}")
        
        print(f"\n--- NETWORK & SERVICES ---")
        print(f"Open Ports: {device.get('open_ports_count')}")
        print(f"OS Guess: {device.get('os_guess')}")
        print(f"Device Type: {device.get('device_type')}")
        
        print(f"\n--- SECURITY ANALYSIS ---")
        print(f"Risk Score: {device.get('risk_score')}/100")
        print(f"Vulnerabilities: {device.get('vuln_count')}")
        
        attack_path = device.get('attack_path', [])
        print(f"\n--- ATTACK PATH ({len(attack_path)} steps) ---")
        for step in attack_path[:3]:  # Show first 3 steps
            print(f"  Step {step.get('step')}: {step.get('phase')} - {step.get('action')}")
        
        mitigations = device.get('mitigations', [])
        print(f"\n--- MITIGATIONS ({len(mitigations)} recommendations) ---")
        for mit in mitigations[:3]:  # Show first 3
            print(f"  [{mit.get('severity')}] {mit.get('issue')}")
            print(f"    → {mit.get('recommendation')}")
        
        print(f"\n{'='*80}")
        print("Full device data saved to: test_scan_output.json")
        print(f"{'='*80}\n")
        
        # Save full output
        with open('test_scan_output.json', 'w') as f:
            json.dump(device, f, indent=2, default=str)
    else:
        print("No devices found!")
        print(f"\nFull results:\n{json.dumps(results, indent=2, default=str)}")

if __name__ == "__main__":
    asyncio.run(main())
