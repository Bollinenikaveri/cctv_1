"""
Get specific device data from Details collection
"""

import asyncio
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.db import get_database


async def main():
    print("=" * 60)
    print("Device Data for IP: 192.155.91.216")
    print("=" * 60)
    print()
    
    try:
        db = await get_database()
        
        # Find device by IP
        device = await db.Details.find_one({"ip_address": "192.155.91.216"})
        
        if device:
            print("✅ Device found!")
            print("\nFull device data:")
            print(json.dumps(device, default=str, indent=2))
        else:
            print("❌ Device not found with that IP")
            
            # Try partial match
            cursor = db.Details.find({"ip_address": {"$regex": "192.155"}})
            similar = await cursor.to_list(length=5)
            
            if similar:
                print(f"\nFound {len(similar)} devices with similar IPs:")
                for dev in similar:
                    print(f"  - {dev.get('ip_address')}")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
