import requests
import json

def test_real_scraping():
    # Test the FastAPI endpoint with a real financial news URL
    url = "http://127.0.0.1:8000/scrape"
    
    # Test with a financial news URL
    test_payload = {
        "url": "https://www.reuters.com/business/"
    }
    
    try:
        print("Testing real financial news scraping...")
        print(f"Sending request to: {url}")
        print(f"Payload: {test_payload}")
        
        response = requests.post(url, json=test_payload, timeout=60)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
    except Exception as e:
        print(f"Request failed: {str(e)}")

if __name__ == "__main__":
    test_real_scraping()