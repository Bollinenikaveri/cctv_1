"""
Debug script to inspect scan_results structure
"""

import asyncio
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.db import get_database


async def main():
    print("=" * 60)
    print("Scan Results Structure Inspector")
    print("=" * 60)
    print()
    
    try:
        db = await get_database()
        
        # Get latest scan result
        scan_result = await db.scan_results.find_one(sort=[("_id", -1)])
        
        if not scan_result:
            print("❌ No scan results found")
            return
        
        print(f"✅ Found scan result: {scan_result.get('_id')}")
        print(f"Status: {scan_result.get('status')}")
        print()
        print("Keys in scan_result:")
        for key in scan_result.keys():
            print(f"  - {key}: {type(scan_result[key]).__name__}")
        
        print("\n" + "=" * 60)
        print("Full structure (first 500 chars):")
        print("=" * 60)
        print(json.dumps(scan_result, default=str, indent=2)[:500])
        print("...")
        
        # Check if devices key exists
        if 'devices' in scan_result:
            devices = scan_result['devices']
            print(f"\n✅ 'devices' key exists!")
            print(f"Type: {type(devices)}")
            print(f"Length: {len(devices) if isinstance(devices, (list, dict)) else 'N/A'}")
            
            if isinstance(devices, list) and devices:
                print(f"\nFirst device structure:")
                print(json.dumps(devices[0], default=str, indent=2)[:300])
        else:
            print("\n❌ 'devices' key NOT found in scan_result")
            print("\nAvailable keys:")
            for key in scan_result.keys():
                print(f"  - {key}")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
