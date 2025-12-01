# Bulk Device Import Instructions

## Step 1: Create the JSON File

1. Create a new file in this directory called `bulk_devices.json`
2. Paste your JSON array into that file
3. Make sure it's a valid JSON array (starts with `[` and ends with `]`)

## Step 2: Run the Import Script

```bash
cd backend
python scripts/seed_bulk_details.py
```

## What the Script Does

- ✅ Reads devices from `bulk_devices.json`
- ✅ Cleans the data (handles NaN values, converts timestamps)
- ✅ Inserts devices in batches of 100
- ✅ Shows progress and statistics
- ✅ Displays vulnerability breakdown after completion

## Expected JSON Format

Your JSON file should contain an array of device objects:

```json
[
  {
    "ip_address": "192.168.1.1",
    "port": 8080,
    "protocol": "tcp",
    "country": "United States",
    "city": "New York",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "vuln_count": 5,
    "last_update": "2025-11-22T09:44:40.950791",
    ...
  },
  {
    "ip_address": "192.168.1.2",
    ...
  }
]
```

## Notes

- The script will automatically handle `NaN` values
- Timestamps will be converted to proper datetime objects
- The `Unnamed: 21` field will be removed automatically
- You'll be asked to confirm before insertion
