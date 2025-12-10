import requests
import json
import time

def test_financial_urls():
    """Test the scraper with real financial news URLs"""
    url = "http://127.0.0.1:8000/scrape"
    
    # Test URLs - these are real financial news sites
    test_urls = [
        "https://www.reuters.com/business/",
        "https://www.bloomberg.com/",
        "https://www.marketwatch.com/",
    ]
    
    for test_url in test_urls:
        print(f"\nTesting URL: {test_url}")
        
        payload = {
            "url": test_url
        }
        
        try:
            response = requests.post(url, json=payload, timeout=60)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Success: {result['success']}")
                print(f"Blocked: {result['blocked']}")
                print(f"Error: {result['error']}")
                
                if result['success']:
                    print(f"Headline: {result['headline'][:100]}...")
                    print(f"Content length: {len(result['content'])} characters")
                    print(f"Date: {result['date']}")
                    print(f"Sentiment: {result['sentiment']}")
                else:
                    print("Failed to extract financial content")
            else:
                print(f"HTTP Error: {response.text}")
                
        except Exception as e:
            print(f"Request failed: {str(e)}")
        
        # Be respectful - add delay between requests
        time.sleep(2)

if __name__ == "__main__":
    test_financial_urls()