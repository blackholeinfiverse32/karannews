import requests
import json

# Test the scraper with a real financial news article
url = "http://127.0.0.1:8000/scrape"

# Using a specific financial news article
payload = {
    "url": "https://www.investopedia.com/tech/netflix-stock-surges-after-warner-bros-deal/"
}

try:
    response = requests.post(url, json=payload, timeout=60)
    print(f"Status Code: {response.status_code}")
    result = response.json()
    print(json.dumps(result, indent=2))
    
    # Save to file as per user preference
    with open("financial_news_result.json", "w") as f:
        json.dump(result, f, indent=2)
    print("\nResult saved to financial_news_result.json")
    
except Exception as e:
    print(f"Error: {e}")