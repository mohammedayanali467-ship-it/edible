"""
Test script for Edible Arrangements API integration
Run this to verify the API connection works before starting the main app
"""
import requests
import json
import sys

def test_edible_api(keyword="fruit"):
    """Test the Edible Arrangements search API"""
    url = "https://www.ediblearrangements.com/api/search/"
    payload = {"keyword": keyword}
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    print(f"--- Testing Edible Arrangements API ---")
    print(f"Keyword: {keyword}")
    print(f"URL: {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print()
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            try:
                response_json = response.json()
                print("✅ API Response received successfully!")
                print(f"\nResponse structure:")
                print(json.dumps(response_json, indent=2)[:1000] + "..." if len(json.dumps(response_json)) > 1000 else json.dumps(response_json, indent=2))
                
                # Try to extract product count
                if isinstance(response_json, dict):
                    products = response_json.get("products", response_json.get("data", []))
                    if isinstance(products, list):
                        print(f"\n✅ Found {len(products)} products")
                        if products:
                            print(f"\nSample product:")
                            print(json.dumps(products[0], indent=2)[:500])
                elif isinstance(response_json, list):
                    print(f"\n✅ Found {len(response_json)} products")
                    
            except json.JSONDecodeError:
                print("❌ Response is not valid JSON:")
                print(response.text[:500])
        else:
            print(f"❌ Error: Status code {response.status_code}")
            print(response.text[:500])
            
    except Exception as e:
        print(f"❌ An error occurred: {e}")
        return False
    
    return True

if __name__ == "__main__":
    keyword = sys.argv[1] if len(sys.argv) > 1 else "fruit"
    test_edible_api(keyword)

