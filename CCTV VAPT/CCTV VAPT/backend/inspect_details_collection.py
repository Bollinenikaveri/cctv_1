"""
Inspect Details collection structure
"""

import asyncio
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.db import get_database


async def main():
    print("=" * 60)
    print("Details Collection Inspector")
    print("=" * 60)
    print()
    
    try:
        db = await get_database()
        
        # Get Details collection
        details_collection = db['Details']
        count = await details_collection.count_documents({})
        
        print(f"✅ Details collection: {count} documents")
        print()
        
        # Get sample documents
        cursor = details_collection.find({}).limit(3)
        samples = await cursor.to_list(length=3)
        
        print("Sample device structures:")
        print("-" * 60)
        
        for i, device in enumerate(samples, 1):
            print(f"\nDevice {i}:")
            print(f"  Keys: {list(device.keys())}")
            print(f"\n  Sample data:")
            print(json.dumps(device, default=str, indent=4)[:600])
            print("  ...")
        
        print("\n" + "=" * 60)
        print(f"✅ Ready to index {count} devices from Details collection!")
        print("=" * 60)
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
