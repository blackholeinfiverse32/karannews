import requests
import json
import time

def test_advanced_scraper():
    """Test the advanced financial news scraper"""
    
    url = "http://127.0.0.1:8000/scrape"
    
    # Test with a variety of financial news URLs
    test_cases = [
        {
            "url": "https://www.reuters.com/business/finance/",
            "description": "Reuters Finance Section"
        },
        {
            "url": "https://www.marketwatch.com/",
            "description": "MarketWatch Homepage"
        },
        {
            "url": "https://www.investopedia.com/",
            "description": "Investopedia Homepage"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n{'='*60}")
        print(f"Testing: {test_case['description']}")
        print(f"URL: {test_case['url']}")
        print('='*60)
        
        payload = {
            "url": test_case['url']
        }
        
        try:
            response = requests.post(url, json=payload, timeout=120)
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                
                print(f"Success: {result['success']}")
                print(f"Blocked: {result['blocked']}")
                print(f"Error: {result['error']}")
                
                if result['success']:
                    print(f"\n✅ SUCCESSFUL EXTRACTION")
                    print(f"Headline: {result['headline'][:100]}...")
                    print(f"Content length: {len(result['content'])} characters")
                    print(f"Date: {result['date']}")
                    print(f"Sentiment: {result['sentiment']}")
                    print(f"Summary: {result['summary'][:100]}...")
                else:
                    print(f"\n❌ EXTRACTION FAILED")
                    print(f"Reason: {result['error']}")
                    
                    if result['blocked']:
                        print("🚩 Blocked by anti-bot protection")
                    else:
                        print("📝 Content validation failed")
            else:
                print(f"HTTP Error: {response.text}")
                
        except Exception as e:
            print(f"Request failed: {str(e)}")
        
        # Be respectful - add delay between requests
        time.sleep(5)

if __name__ == "__main__":
    test_advanced_scraper()