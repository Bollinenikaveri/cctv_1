import json
from pathlib import Path

json_file = Path(r'c:\Users\Abel\OneDrive\Desktop\CCTV VAPT\backend\scripts\webcams_clean.json')
data = json.load(open(json_file, encoding='utf-8'))

critical_devices = [d for d in data if d.get('vuln_count', 0) >= 20]
coords = [f"{d.get('latitude')},{d.get('longitude')}" for d in critical_devices]

print(f"Total Critical Devices: {len(critical_devices)}")
print(f"Unique Locations: {len(set(coords))}")

# Show top duplicate locations
from collections import Counter
counts = Counter(coords)
print("\nTop 5 Locations:")
for loc, count in counts.most_common(5):
    print(f"  {loc}: {count} devices")
