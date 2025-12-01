import asyncio
import httpx
import json

async def run_discovery():
    url = "http://localhost:8000/api/v1/scan/orchestrated"
    
    # Using the detected network range
    payload = {
        "mode": "local",
        "ip_range": "192.168.29.0/24", 
        "max_devices": 50,
        "scan_type": "full"
    }
    
    print(f"Starting network discovery on {payload['ip_range']}...")
    print("This may take a few minutes...")
    
    try:
        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.post(url, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                print("\n✅ Scan Complete!")
                print(f"Total Devices Found: {result['summary']['total_devices']}")
                
                if result['devices']:
                    print("\nDevice List:")
                    for device in result['devices']:
                        print(f"- IP: {device['ip_address']}")
                        print(f"  MAC: {device.get('mac_address', 'Unknown')}")
                        print(f"  Vendor: {device.get('vendor', 'Unknown')}")
                        print(f"  Hostname: {device.get('hostname', 'Unknown')}")
                        print(f"  Open Ports: {device['scan_results'].get('open_ports', [])}")
                        print("")
                else:
                    print("No devices found.")
            else:
                print(f"❌ Scan failed with status {response.status_code}")
                print(response.text)
                
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(run_discovery())
