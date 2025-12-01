"""Country name to ISO code mapping for Shodan API."""

# Common country name to ISO 3166-1 alpha-2 code mapping
COUNTRY_NAME_TO_CODE = {
    # Popular countries for CCTV deployments
    "india": "IN",
    "united states": "US",
    "usa": "US",
    "china": "CN",
    "japan": "JP",
    "south korea": "KR",
    "korea": "KR",
    "taiwan": "TW",
    "singapore": "SG",
    "thailand": "TH",
    "vietnam": "VN",
    "indonesia": "ID",
    "malaysia": "MY",
    "philippines": "PH",
    "australia": "AU",
    "new zealand": "NZ",
    
    # Europe
    "united kingdom": "GB",
    "uk": "GB",
    "germany": "DE",
    "france": "FR",
    "italy": "IT",
    "spain": "ES",
    "netherlands": "NL",
    "belgium": "BE",
    "poland": "PL",
    "russia": "RU",
    "ukraine": "UA",
    "turkey": "TR",
    
    # Middle East
    "saudi arabia": "SA",
    "uae": "AE",
    "united arab emirates": "AE",
    "israel": "IL",
    "iran": "IR",
    "iraq": "IQ",
    
    # Americas
    "canada": "CA",
    "mexico": "MX",
    "brazil": "BR",
    "argentina": "AR",
    "chile": "CL",
    "colombia": "CO",
    
    # Africa
    "south africa": "ZA",
    "egypt": "EG",
    "nigeria": "NG",
    "kenya": "KE",
}


def normalize_country(country: str) -> str:
    """Convert country name to ISO code for Shodan API.
    
    Args:
        country: Country name or code
    
    Returns:
        ISO 3166-1 alpha-2 country code (uppercase)
    """
    if not country:
        return ""
    
    country_lower = country.strip().lower()
    
    # If already a 2-letter code, return uppercase
    if len(country_lower) == 2 and country_lower.isalpha():
        return country_lower.upper()
    
    # Look up in mapping
    if country_lower in COUNTRY_NAME_TO_CODE:
        return COUNTRY_NAME_TO_CODE[country_lower]
    
    # If not found, return original (Shodan will handle it)
    return country.upper()
