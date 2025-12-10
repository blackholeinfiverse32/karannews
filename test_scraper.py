import requests
import json

# Test the scraper with a financial news URL
url = "http://127.0.0.1:8000/scrape"

payload = {
    "url": "https://www.reuters.com/business/finance/check-global-markets-2023-07-27/"
}

try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")