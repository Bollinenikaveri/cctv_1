"""
Check MongoDB for device data and display summary
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.db import get_database


async def main():
    print("=" * 60)
    print("MongoDB Device Data Check")
    print("=" * 60)
    print()
    
    try:
        db = await get_database()
        
        # Check devices collection
        devices_count = await db.devices.count_documents({})
        print(f"📊 Devices Collection: {devices_count} devices")
        
        if devices_count > 0:
            print("\n✅ Found devices! Showing first 5:")
            print("-" * 60)
            
            cursor = db.devices.find({}).limit(5)
            devices = await cursor.to_list(length=5)
            
            for i, device in enumerate(devices, 1):
                print(f"\n{i}. Device ID: {device.get('_id')}")
                print(f"   IP: {device.get('ip_address', 'N/A')}")
                print(f"   Vendor: {device.get('vendor', 'N/A')}")
                print(f"   Model: {device.get('model', 'N/A')}")
                print(f"   Vulnerabilities: {device.get('vuln_count', 0)}")
                print(f"   Risk Score: {device.get('risk_score', 0)}")
        else:
            print("\n⚠️  No devices found in 'devices' collection")
        
        # Check scan_results collection
        scan_results_count = await db.scan_results.count_documents({})
        print(f"\n📊 Scan Results Collection: {scan_results_count} scans")
        
        if scan_results_count > 0:
            print("\n✅ Found scan results! Showing latest:")
            print("-" * 60)
            
            latest_scan = await db.scan_results.find_one(
                sort=[("timestamp", -1)]
            )
            
            if latest_scan:
                print(f"\nScan ID: {latest_scan.get('_id')}")
                print(f"Timestamp: {latest_scan.get('timestamp')}")
                print(f"Status: {latest_scan.get('status')}")
                
                if 'devices' in latest_scan and latest_scan['devices']:
                    print(f"Devices in scan: {len(latest_scan['devices'])}")
                    print("\nFirst 3 devices from scan:")
                    for i, device in enumerate(latest_scan['devices'][:3], 1):
                        print(f"\n  {i}. {device.get('ip_address', 'N/A')} - {device.get('vendor', 'Unknown')}")
        
        print("\n" + "=" * 60)
        
        if devices_count > 0 or scan_results_count > 0:
            print("\n✅ You have scan data! Ready to build RAG index.")
            print("\nNext step: Run 'python build_rag_index.py'")
        else:
            print("\n⚠️  No scan data found.")
            print("\nNext step: Run a network scan from the dashboard")
            print("  1. Go to http://localhost:5173")
            print("  2. Click 'Run Scan'")
            print("  3. Enter IP range (e.g., 192.168.1.0/24)")
            print("  4. Wait for scan to complete")
            print("  5. Then run 'python build_rag_index.py'")
        
        print("=" * 60)
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
