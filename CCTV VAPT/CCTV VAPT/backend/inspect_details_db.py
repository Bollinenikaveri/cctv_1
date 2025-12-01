"""
Inspect Details.db database in MongoDB
"""

import asyncio
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from motor.motor_asyncio import AsyncIOMotorClient
from core.config import get_settings


async def main():
    print("=" * 60)
    print("MongoDB Details.db Inspector")
    print("=" * 60)
    print()
    
    try:
        settings = get_settings()
        
        # Connect to MongoDB
        client = AsyncIOMotorClient(settings.mongo_uri)
        
        # Access Details database
        details_db = client['Details']
        
        # List all collections
        collections = await details_db.list_collection_names()
        
        print(f"✅ Connected to 'Details' database")
        print(f"\n📊 Collections found: {len(collections)}")
        print("-" * 60)
        
        for collection_name in collections:
            collection = details_db[collection_name]
            count = await collection.count_documents({})
            print(f"\n📁 {collection_name}: {count} documents")
            
            if count > 0:
                # Show sample document
                sample = await collection.find_one()
                print(f"\n   Sample document structure:")
                for key in sample.keys():
                    value_type = type(sample[key]).__name__
                    print(f"     - {key}: {value_type}")
                
                # Show first document preview
                print(f"\n   First document preview:")
                print(json.dumps(sample, default=str, indent=4)[:500])
                print("   ...")
        
        print("\n" + "=" * 60)
        print("Summary:")
        print("=" * 60)
        
        total_docs = 0
        for collection_name in collections:
            collection = details_db[collection_name]
            count = await collection.count_documents({})
            total_docs += count
            print(f"  {collection_name}: {count} documents")
        
        print(f"\n  Total documents across all collections: {total_docs}")
        print("=" * 60)
        
        client.close()
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
