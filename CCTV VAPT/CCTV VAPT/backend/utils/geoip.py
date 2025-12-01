"""Geolocation helper."""

async def lookup(ip: str) -> dict:
    # Static response for demo
    return {
        "country": "IN",
        "city": "New Delhi",
        "isp": "ISP-One",
        "lat": 28.61,
        "lon": 77.20,
        "external": True,
    }



