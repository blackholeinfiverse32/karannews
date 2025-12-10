import requests
import json

# Demo script to test the FastAPI financial news scraper

def test_scraping():
    # URL of the FastAPI endpoint
    url = "http://localhost:8000/scrape"
    
    # Sample financial news URLs to test
    test_urls = [
        "https://www.reuters.com/business/fed-holds-rates-steady-signals-one-hike-left-2023-12-13/",
        "https://www.bloomberg.com/news/articles/2023-12-13/apple-unveils-new-macbook-air-with-m3-chip-ahead-of-holiday-season",
        "https://www.wsj.com/articles/global-stocks-rise-after-fed-decision-asset-purchases-2023-12-13"
    ]
    
    # Test each URL
    for test_url in test_urls:
        print(f"\nTesting URL: {test_url}")
        
        # Prepare the request payload
        payload = {
            "url": test_url
        }
        
        try:
            # Send POST request to the FastAPI endpoint
            response = requests.post(url, json=payload)
            
            # Check if request was successful
            if response.status_code == 200:
                # Parse JSON response
                data = response.json()
                print("Scraping successful!")
                print(json.dumps(data, indent=2))
            else:
                print(f"Error: {response.status_code}")
                print(response.text)
                
        except Exception as e:
            print(f"Request failed: {str(e)}")

if __name__ == "__main__":
    test_scraping()