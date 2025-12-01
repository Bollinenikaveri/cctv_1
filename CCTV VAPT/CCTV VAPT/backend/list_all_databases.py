"""
List all MongoDB databases and their collections
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from motor.motor_asyncio import AsyncIOMotorClient
from core.config import get_settings


async def main():
    print("=" * 60)
    print("MongoDB Databases Overview")
    print("=" * 60)
    print()
    
    try:
        settings = get_settings()
        print(f"MongoDB URI: {settings.mongo_uri}")
        print(f"Configured Database: {settings.database_name}")
        print()
        
        # Connect to MongoDB
        client = AsyncIOMotorClient(settings.mongo_uri)
        
        # List all databases
        db_list = await client.list_database_names()
        
        print(f"✅ Found {len(db_list)} databases:")
        print("-" * 60)
        
        for db_name in db_list:
            if db_name in ['admin', 'local', 'config']:
                continue  # Skip system databases
            
            db = client[db_name]
            collections = await db.list_collection_names()
            
            print(f"\n📁 Database: {db_name}")
            print(f"   Collections: {len(collections)}")
            
            total_docs = 0
            for coll_name in collections:
                count = await db[coll_name].count_documents({})
                total_docs += count
                if count > 0:
                    print(f"     - {coll_name}: {count} documents")
            
            print(f"   Total documents: {total_docs}")
        
        print("\n" + "=" * 60)
        print("Recommendation:")
        print("=" * 60)
        
        # Check configured database
        main_db = client[settings.database_name]
        collections = await main_db.list_collection_names()
        
        print(f"\nConfigured database '{settings.database_name}' has:")
        for coll_name in collections:
            count = await main_db[coll_name].count_documents({})
            if count > 0:
                print(f"  ✅ {coll_name}: {count} documents")
        
        client.close()
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
