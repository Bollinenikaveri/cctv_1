"""Details API endpoints."""

from fastapi import APIRouter

from core.db import get_database
from utils.serializers import serialize_many

router = APIRouter(prefix="/details", tags=["details"])


@router.get("/")
async def list_details():
    db = await get_database()
    details = await db.Details.find().to_list(1000)
    return {"items": serialize_many(details)}


@router.get("/all")
async def get_all_details():
    db = await get_database()
    data = await db.Details.find().to_list(None)
    return {"success": True, "count": len(data), "data": serialize_many(data)}


@router.get("/stats")
async def get_details_stats():
    db = await get_database()
    records = await db.Details.find().to_list(None)

    total_devices = len(records)
    vulnerable_devices = len([r for r in records if r.get("vuln_count", 0) > 0])
    critical_findings = len([r for r in records if r.get("vuln_count", 0) >= 20])

    return {
        "totalDevices": total_devices,
        "vulnerableDevices": vulnerable_devices,
        "criticalFindings": critical_findings
    }


@router.get("/geodata")
async def get_geodata():
    db = await get_database()
    data = await db.Details.find({}, {"city": 1, "country": 1, "latitude": 1, "longitude": 1}).to_list(None)
    return {"data": serialize_many(data)}


@router.post("/add")
async def add_device(device_data: dict):
    """Add a new device to the Details collection."""
    from datetime import datetime, timezone
    
    db = await get_database()
    
    # Validate required fields
    if not device_data.get("ip_address"):
        return {"success": False, "error": "ip_address is required"}
    if not device_data.get("port"):
        return {"success": False, "error": "port is required"}
    
    # Set default values
    device_data.setdefault("vuln_count", 0)
    device_data.setdefault("protocol", "tcp")
    device_data.setdefault("is_honeypot", "No")
    
    # Add timestamps
    device_data["last_update"] = datetime.now(timezone.utc)
    device_data["scan_date"] = datetime.now(timezone.utc)
    
    try:
        result = await db.Details.insert_one(device_data)
        return {
            "success": True,
            "message": "Device added successfully",
            "id": str(result.inserted_id)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@router.get("/analytics/geographic")
async def get_geographic_analytics():
    """Get geographic distribution of devices."""
    db = await get_database()
    data = await db.Details.find().to_list(None)
    
    # Country distribution
    country_counts = {}
    country_vulns = {}
    for d in data:
        country = d.get("country", "Unknown")
        country_counts[country] = country_counts.get(country, 0) + 1
        if d.get("vuln_count", 0) > 0:
            country_vulns[country] = country_vulns.get(country, 0) + 1
    
    # City distribution
    city_counts = {}
    for d in data:
        city = d.get("city", "Unknown")
        if city and city != "Unknown":
            city_counts[city] = city_counts.get(city, 0) + 1
    
    # Top countries
    top_countries = sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    top_cities = sorted(city_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return {
        "country_distribution": dict(top_countries),
        "city_distribution": dict(top_cities),
        "country_vulnerabilities": country_vulns,
        "total_countries": len(country_counts),
        "total_cities": len(city_counts)
    }


@router.get("/analytics/organizations")
async def get_organization_analytics():
    """Get ISP and organization distribution."""
    db = await get_database()
    data = await db.Details.find().to_list(None)
    
    # ISP distribution
    isp_counts = {}
    org_counts = {}
    
    for d in data:
        isp = d.get("isp", "Unknown")
        org = d.get("organization", "Unknown")
        
        if isp and isp != "Unknown":
            isp_counts[isp] = isp_counts.get(isp, 0) + 1
        if org and org != "Unknown":
            org_counts[org] = org_counts.get(org, 0) + 1
    
    top_isps = sorted(isp_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    top_orgs = sorted(org_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return {
        "isp_distribution": dict(top_isps),
        "organization_distribution": dict(top_orgs),
        "total_isps": len(isp_counts),
        "total_organizations": len(org_counts)
    }


@router.get("/analytics/products")
async def get_product_analytics():
    """Get product and vendor distribution."""
    db = await get_database()
    data = await db.Details.find().to_list(None)
    
    # Product distribution
    product_counts = {}
    product_vulns = {}
    
    for d in data:
        product = d.get("product", "Unknown")
        if product and product != "Unknown":
            product_counts[product] = product_counts.get(product, 0) + 1
            if d.get("vuln_count", 0) > 0:
                product_vulns[product] = product_vulns.get(product, {})
                product_vulns[product]["count"] = product_vulns[product].get("count", 0) + 1
                product_vulns[product]["total_vulns"] = product_vulns[product].get("total_vulns", 0) + d.get("vuln_count", 0)
    
    top_products = sorted(product_counts.items(), key=lambda x: x[1], reverse=True)[:15]
    
    # Calculate vulnerability rate per product
    product_vuln_rates = []
    for product, count in top_products:
        vuln_info = product_vulns.get(product, {"count": 0, "total_vulns": 0})
        product_vuln_rates.append({
            "product": product,
            "total_devices": count,
            "vulnerable_devices": vuln_info["count"],
            "total_vulnerabilities": vuln_info["total_vulns"],
            "vulnerability_rate": round((vuln_info["count"] / count) * 100, 2) if count > 0 else 0
        })
    
    return {
        "product_distribution": dict(top_products),
        "product_vulnerability_analysis": product_vuln_rates,
        "total_products": len(product_counts)
    }

