"""Debug Shodan query construction."""

import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from scanners.shodan_scanner import get_shodan_scanner

# Test query building
scanner = get_shodan_scanner()

print("Testing query construction...")
print()

# Test 1: No filters
query1 = scanner.build_cctv_query()
print(f"1. No filters: {query1}")

# Test 2: Country only
query2 = scanner.build_cctv_query(country="India")
print(f"2. Country='India': {query2}")

# Test 3: Country code
query3 = scanner.build_cctv_query(country="IN")
print(f"3. Country='IN': {query3}")

# Test 4: Vendor
query4 = scanner.build_cctv_query(vendor="Hikvision")
print(f"4. Vendor='Hikvision': {query4}")

# Test 5: Vendor + Country
query5 = scanner.build_cctv_query(vendor="Hikvision", country="India")
print(f"5. Vendor='Hikvision', Country='India': {query5}")
