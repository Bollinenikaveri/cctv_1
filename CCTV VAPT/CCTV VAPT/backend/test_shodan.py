"""Test Shodan API directly."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("SHODAN_API_KEY")
print(f"API Key found: {bool(api_key)}")
if api_key:
    print(f"API Key length: {len(api_key)}")
    print(f"API Key (first 10 chars): {api_key[:10]}...")

# Test Shodan
try:
    import shodan
    api = shodan.Shodan(api_key)
    
    # Simple search
    query = "webcam country:US"
    print(f"\nSearching Shodan: {query}")
    
    results = api.search(query, limit=5)
    
    print(f"Total results: {results['total']}")
    print(f"Returned: {len(results['matches'])} devices")
    
    if results['matches']:
        print("\nFirst result:")
        first = results['matches'][0]
        print(f"  IP: {first.get('ip_str')}")
        print(f"  Port: {first.get('port')}")
        print(f"  Product: {first.get('product', 'N/A')}")
        print(f"  Location: {first.get('location', {}).get('country_name', 'N/A')}")
        print("\n✅ Shodan API is working!")
    else:
        print("No devices found in results")
        
except shodan.APIError as e:
    print(f"❌ Shodan API Error: {e}")
except Exception as e:
    print(f"❌ Error: {e}")
