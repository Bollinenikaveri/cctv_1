"""Seed the Details collection with sample CCTV device data."""

import asyncio
from datetime import datetime, timezone
from core.db import get_database


async def seed_details():
    """Seed the details collection with sample data."""
    db = await get_database()

    # Check if collection already has data
    count = await db.Details.count_documents({})
    if count > 0:
        print(f"Details collection already has {count} documents. Skipping seeding.")
        return

    sample_details = [
        {
            "ip_address": "192.168.1.100",
            "port": 554,
            "protocol": "rtsp",
            "asn": "AS12345",
            "isp": "Sample ISP",
            "organization": "Sample Corp",
            "country": "US",
            "country_code": "USA",
            "city": "New York",
            "region": "NY",
            "postal_code": "10001",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "product": "Dahua IPC-HDW4431C-A",
            "version": "2.800.0000000.0.R",
            "os": "Embedded Linux",
            "vulnerabilities": "CVE-2021-3300, CVE-2021-3301",
            "vuln_count": 15,
            "tags": ["camera", "rtsp", "vulnerable"],
            "is_honeypot": False,
            "last_update": datetime.now(timezone.utc),
            "scan_date": datetime.now(timezone.utc)
        },
        {
            "ip_address": "192.168.1.101",
            "port": 80,
            "protocol": "http",
            "asn": "AS67890",
            "isp": "Another ISP",
            "organization": "Tech Solutions Inc",
            "country": "CA",
            "country_code": "CAN",
            "city": "Toronto",
            "region": "ON",
            "postal_code": "M5V 1A1",
            "latitude": 43.6532,
            "longitude": -79.3832,
            "product": "Hikvision DS-2CD2042WD-I",
            "version": "5.5.82",
            "os": "Embedded Linux",
            "vulnerabilities": "CVE-2021-36260",
            "vuln_count": 8,
            "tags": ["camera", "hikvision", "web"],
            "is_honeypot": False,
            "last_update": datetime.now(timezone.utc),
            "scan_date": datetime.now(timezone.utc)
        },
        {
            "ip_address": "192.168.1.102",
            "port": 554,
            "protocol": "rtsp",
            "asn": "AS11111",
            "isp": "Global ISP",
            "organization": "Security Systems Ltd",
            "country": "GB",
            "country_code": "GBR",
            "city": "London",
            "region": "ENG",
            "postal_code": "SW1A 1AA",
            "latitude": 51.5074,
            "longitude": -0.1278,
            "product": "Axis M3045-V",
            "version": "9.80.3.1",
            "os": "Embedded Linux",
            "vulnerabilities": "CVE-2022-1234",
            "vuln_count": 25,
            "tags": ["camera", "axis", "critical"],
            "is_honeypot": False,
            "last_update": datetime.now(timezone.utc),
            "scan_date": datetime.now(timezone.utc)
        },
        {
            "ip_address": "192.168.1.103",
            "port": 8080,
            "protocol": "http",
            "asn": "AS22222",
            "isp": "Network Provider",
            "organization": "Digital Surveillance",
            "country": "AU",
            "country_code": "AUS",
            "city": "Sydney",
            "region": "NSW",
            "postal_code": "2000",
            "latitude": -33.8688,
            "longitude": 151.2093,
            "product": "Samsung SNP-6200",
            "version": "1.00.00",
            "os": "Embedded Linux",
            "vulnerabilities": "CVE-2018-7868",
            "vuln_count": 3,
            "tags": ["camera", "samsung", "low-risk"],
            "is_honeypot": True,
            "last_update": datetime.now(timezone.utc),
            "scan_date": datetime.now(timezone.utc)
        },
        {
            "ip_address": "192.168.1.104",
            "port": 554,
            "protocol": "rtsp",
            "asn": "AS33333",
            "isp": "Broadband Corp",
            "organization": "Home Security Pro",
            "country": "DE",
            "country_code": "DEU",
            "city": "Berlin",
            "region": "BE",
            "postal_code": "10117",
            "latitude": 52.5200,
            "longitude": 13.4050,
            "product": "Bosch NDE-5503-AL",
            "version": "6.32.0054",
            "os": "Embedded Linux",
            "vulnerabilities": "CVE-2020-12345",
            "vuln_count": 12,
            "tags": ["camera", "bosch", "medium-risk"],
            "is_honeypot": False,
            "last_update": datetime.now(timezone.utc),
            "scan_date": datetime.now(timezone.utc)
        }
    ]

    result = await db.Details.insert_many(sample_details)
    print(f"Inserted {len(result.inserted_ids)} documents into details collection")


if __name__ == "__main__":
    asyncio.run(seed_details())
