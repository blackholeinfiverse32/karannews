import requests
import json

def test_api():
    """Test the FastAPI endpoint"""
    url = "http://localhost:8003/scrape"
    
    # Test data - using the URL you provided
    payload = {
        "url": "https://economictimes.indiatimes.com/tata-motors-passenger-vehicles-ltd/stocks/companyid-12934.cms"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(url, data=json.dumps(payload), headers=headers, timeout=120)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api()