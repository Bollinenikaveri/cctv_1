"""Country name to code conversion utilities for Shodan API."""

# Comprehensive country code mapping
COUNTRY_CODES = {
    # North America
    'united states': 'US', 'usa': 'US', 'us': 'US', 'america': 'US',
    'canada': 'CA', 'mexico': 'MX',
    
    # Europe
    'united kingdom': 'GB', 'uk': 'GB', 'britain': 'GB', 'england': 'GB',
    'germany': 'DE', 'france': 'FR', 'italy': 'IT', 'spain': 'ES',
    'netherlands': 'NL', 'belgium': 'BE', 'switzerland': 'CH',
    'austria': 'AT', 'sweden': 'SE', 'norway': 'NO', 'denmark': 'DK',
    'poland': 'PL', 'czech republic': 'CZ', 'hungary': 'HU',
    'portugal': 'PT', 'greece': 'GR', 'ireland': 'IE', 'finland': 'FI',
    'romania': 'RO', 'russia': 'RU', 'ukraine': 'UA',
    
    # Asia
    'india': 'IN', 'china': 'CN', 'japan': 'JP', 'south korea': 'KR', 'korea': 'KR',
    'singapore': 'SG', 'malaysia': 'MY', 'thailand': 'TH', 'indonesia': 'ID',
    'philippines': 'PH', 'vietnam': 'VN', 'taiwan': 'TW', 'hong kong': 'HK',
    'pakistan': 'PK', 'bangladesh': 'BD', 'sri lanka': 'LK', 'nepal': 'NP',
    'myanmar': 'MM', 'cambodia': 'KH', 'laos': 'LA',
    
    # Middle East
    'saudi arabia': 'SA', 'united arab emirates': 'AE', 'uae': 'AE', 'dubai': 'AE',
    'israel': 'IL', 'turkey': 'TR', 'iran': 'IR', 'iraq': 'IQ',
    'qatar': 'QA', 'kuwait': 'KW', 'bahrain': 'BH', 'oman': 'OM',
    'jordan': 'JO', 'lebanon': 'LB', 'syria': 'SY', 'yemen': 'YE',
    
    # Africa
    'south africa': 'ZA', 'egypt': 'EG', 'nigeria': 'NG', 'kenya': 'KE',
    'morocco': 'MA', 'algeria': 'DZ', 'tunisia': 'TN', 'libya': 'LY',
    'ethiopia': 'ET', 'ghana': 'GH', 'tanzania': 'TZ', 'uganda': 'UG',
    
    # Oceania
    'australia': 'AU', 'new zealand': 'NZ', 'fiji': 'FJ',
    
    # South America
    'brazil': 'BR', 'argentina': 'AR', 'chile': 'CL', 'colombia': 'CO',
    'peru': 'PE', 'venezuela': 'VE', 'ecuador': 'EC', 'uruguay': 'UY',
    'paraguay': 'PY', 'bolivia': 'BO',
    
    # Central America & Caribbean
    'costa rica': 'CR', 'panama': 'PA', 'guatemala': 'GT', 'honduras': 'HN',
    'nicaragua': 'NI', 'el salvador': 'SV', 'cuba': 'CU', 'jamaica': 'JM',
    'dominican republic': 'DO', 'puerto rico': 'PR', 'trinidad and tobago': 'TT',
}


def normalize_country(country: str) -> str:
    """Convert country name to ISO 3166-1 alpha-2 code.
    
    Args:
        country: Country name, code, or common alias
    
    Returns:
        Two-letter country code (uppercase)
    
    Examples:
        >>> normalize_country("United States")
        'US'
        >>> normalize_country("india")
        'IN'
        >>> normalize_country("UK")
        'GB'
    """
    if not country:
        return ''
    
    # Normalize input
    country_lower = country.strip().lower()
    
    # Check if already a valid 2-letter code
    if len(country_lower) == 2 and country_lower.upper().isalpha():
        return country_lower.upper()
    
    # Look up in mapping
    if country_lower in COUNTRY_CODES:
        return COUNTRY_CODES[country_lower]
    
    # Partial match (e.g., "korea" -> "KR")
    for name, code in COUNTRY_CODES.items():
        if country_lower in name or name in country_lower:
            return code
    
    # If not found, return original (Shodan will handle invalid codes)
    return country.upper()[:2] if len(country) >= 2 else 'XX'


def get_all_countries():
    """Get list of all supported countries."""
    unique_codes = {}
    for name, code in COUNTRY_CODES.items():
        if code not in unique_codes:
            unique_codes[code] = name.title()
    return sorted(unique_codes.items(), key=lambda x: x[1])
