"""Shodan search API endpoint."""

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging

from core.auth_middleware import get_current_user
from models.user_mongo import UserDocument

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/shodan", tags=["shodan"])


class ShodanDevice(BaseModel):
    """Model for Shodan device result."""
    ip: str
    port: int
    model: Optional[str] = None
    location: Optional[str] = None
    isp: Optional[str] = None
    asn: Optional[str] = None
    protocols: List[str] = []
    cves: List[str] = []


class ShodanSearchResponse(BaseModel):
    """Response model for Shodan search."""
    count: int
    devices: List[Dict[str, Any]]


@router.get("/search", response_model=ShodanSearchResponse)
async def search_shodan(
    model: str = Query(..., description="CCTV model to search for"),
    location: str = Query(..., description="Location (city/country)"),
    current_user: UserDocument = Depends(get_current_user)
):
    """
    Search Shodan for CCTV devices.
    
    Args:
        model: CCTV model (e.g., "Hikvision", "Dahua")
        location: City or country
        current_user: Authenticated user
    
    Returns:
        Shodan search results
    """
    logger.info(f"Shodan search: model={model}, location={location}, user={current_user.email}")
    
    try:
        import os
        shodan_key = os.getenv("SHODAN_API_KEY")
        
        logger.info(f"SHODAN_API_KEY found: {bool(shodan_key)}")
        if shodan_key:
            logger.info(f"SHODAN_API_KEY length: {len(shodan_key)}")
        
        if not shodan_key:
            logger.warning("SHODAN_API_KEY not configured")
            return ShodanSearchResponse(count=0, devices=[])
        
        # Import Shodan library
        try:
            import shodan
        except ImportError:
            logger.error("Shodan library not installed. Run: pip install shodan")
            raise HTTPException(
                status_code=500,
                detail="Shodan library not installed"
            )
        
        # Initialize Shodan API
        api = shodan.Shodan(shodan_key)
        
        # Build search query
        # Try to determine if location is a city or country
        # Common countries vs cities - if it's a well-known city, use city:
        cities = ['mumbai', 'delhi', 'bangalore', 'new york', 'london', 'tokyo', 'beijing', 'moscow', 'paris', 'los angeles', 'chicago', 'shanghai', 'sydney', 'dubai']
        location_lower = location.lower()
        
        # Build the query intelligently
        if location_lower in cities:
            # It's a city
            query = f"product:{model} city:{location}"
        elif len(location.split()) == 1 and location_lower not in ['us', 'uk', 'uae']:
            # Single word that's not a common abbreviation - likely a country
            query = f"product:{model} country:{location}"
        else:
            # Try city first, this works for most cases
            query = f"product:{model} city:{location}"
        
        logger.info(f"Shodan query: {query}")
        
        # Execute search with limit
        max_results = int(os.getenv("SHODAN_MAX_RESULTS", "100"))
        results = api.search(query, limit=max_results)
        
        # Process results
        devices = []
        for result in results.get('matches', []):
            location = result.get('location', {})
            device = {
                "ip": result.get("ip_str", ""),
                "port": result.get("port", 0),
                "model": result.get("product", model),
                "location": f"{location.get('city', '')}, {location.get('country_name', location)}",
                "lat": location.get('latitude'),
                "lon": location.get('longitude'),
                "isp": result.get("isp", ""),
                "asn": result.get("asn", ""),
                "protocols": [result.get("transport", "tcp")],
                "cves": result.get("vulns", []) if result.get("vulns") else [],
                "org": result.get("org", ""),
                "os": result.get("os", ""),
                "data": result.get("data", "")[:200]  # First 200 chars of banner
            }
            devices.append(device)
        
        logger.info(f"Found {len(devices)} devices")
        
        return ShodanSearchResponse(
            count=len(devices),
            devices=devices
        )
        
    except shodan.APIError as e:
        logger.error(f"Shodan API error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Shodan API error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Shodan search failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Shodan search failed: {str(e)}"
        )
