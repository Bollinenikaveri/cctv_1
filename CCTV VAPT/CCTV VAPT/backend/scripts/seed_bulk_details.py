"""Seed bulk device data from JSON file into the Details collection."""

import asyncio
import sys
from pathlib import Path
from datetime import datetime, timezone
import json
import math

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.db import get_database


def clean_device_data(device):
    """Clean and prepare device data for insertion."""
    # Handle NaN values - convert to None
    for key, value in list(device.items()):
        if value == "NaN" or value == "null":
            device[key] = None
        elif isinstance(value, float) and math.isnan(value):
            device[key] = None
    
    # Convert timestamp strings to datetime objects
    if device.get("last_update"):
        try:
            # Handle ISO format timestamps
            timestamp_str = device["last_update"].replace('Z', '+00:00')
            device["last_update"] = datetime.fromisoformat(timestamp_str)
        except:
            device["last_update"] = datetime.now(timezone.utc)
    else:
        device["last_update"] = datetime.now(timezone.utc)
    
    # Add scan_date if not present
    if not device.get("scan_date"):
        device["scan_date"] = datetime.now(timezone.utc)
    
    # Remove unwanted fields
    device.pop("Unnamed: 21", None)
    
    return device


async def seed_bulk_details():
    """Seed bulk device data from JSON file into the Details collection."""
    db = await get_database()
    
    # Check current collection status
    count = await db.Details.count_documents({})
    print(f"\n📊 Current Details collection has {count} documents.")
    
    # Look for JSON file
    json_file = Path(__file__).parent / "webcams_clean.json"
    
    if not json_file.exists():
        print(f"\n❌ Error: JSON file not found at {json_file}")
        print("\n📝 Instructions:")
        print("1. Make sure 'webcams_clean.json' exists in the 'backend/scripts/' directory")
        print("2. Run this script again")
        return
    
    # Read JSON file
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            devices_data = json.load(f)
        
        if not isinstance(devices_data, list):
            print("❌ Error: JSON file must contain an array of devices")
            return
        
        print(f"✅ Loaded {len(devices_data)} devices from JSON file")
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing JSON file: {e}")
        return
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return
    
    # Confirm before proceeding
    print(f"\n⚠️  This will add {len(devices_data)} new devices to the collection.")
    response = input("Do you want to proceed? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("❌ Seeding cancelled.")
        return
    
    # Clean and prepare data
    print("\n🧹 Cleaning and preparing data...")
    cleaned_devices = []
    for i, device in enumerate(devices_data):
        try:
            cleaned_device = clean_device_data(device.copy())
            cleaned_devices.append(cleaned_device)
        except Exception as e:
            print(f"⚠️  Warning: Error cleaning device {i+1}: {e}")
            continue
    
    print(f"✅ Prepared {len(cleaned_devices)} devices for insertion")
    
    # Insert devices in batches
    batch_size = 100
    total_inserted = 0
    
    try:
        print(f"\n📤 Inserting devices in batches of {batch_size}...")
        
        for i in range(0, len(cleaned_devices), batch_size):
            batch = cleaned_devices[i:i+batch_size]
            result = await db.Details.insert_many(batch)
            total_inserted += len(result.inserted_ids)
            print(f"   Inserted batch {i//batch_size + 1}: {len(result.inserted_ids)} devices")
        
        print(f"\n✅ Successfully inserted {total_inserted} devices!")
        
        # Show final stats
        final_count = await db.Details.count_documents({})
        print(f"📊 Total devices in collection: {final_count}")
        
        # Show breakdown by vulnerability count
        critical = await db.Details.count_documents({"vuln_count": {"$gte": 20}})
        high = await db.Details.count_documents({"vuln_count": {"$gte": 10, "$lt": 20}})
        medium = await db.Details.count_documents({"vuln_count": {"$gte": 5, "$lt": 10}})
        low = await db.Details.count_documents({"vuln_count": {"$gte": 1, "$lt": 5}})
        safe = await db.Details.count_documents({"vuln_count": 0})
        
        print(f"\n🔒 Vulnerability Breakdown:")
        print(f"   🔴 Critical (≥20): {critical}")
        print(f"   🟠 High (10-19): {high}")
        print(f"   🟡 Medium (5-9): {medium}")
        print(f"   🔵 Low (1-4): {low}")
        print(f"   🟢 Safe (0): {safe}")
        
    except Exception as e:
        print(f"\n❌ Error inserting devices: {e}")
        print(f"   Inserted {total_inserted} devices before error occurred")


if __name__ == "__main__":
    asyncio.run(seed_bulk_details())
