import requests
import json
import time

def test_upgraded_scraper():
    """Test the upgraded financial news scraper"""
    
    url = "http://127.0.0.1:8000/scrape"
    
    # Test with specific article URLs
    test_cases = [
        {
            "url": "https://www.marketwatch.com/story/heres-how-much-you-need-to-save-each-month-to-retire-with-1-million-11652968757",
            "description": "MarketWatch Article"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n{'='*60}")
        print(f"Testing: {test_case['description']}")
        print(f"URL: {test_case['url']}")
        print('='*60)
        
        payload = {
            "url": test_case['url'],
            "debug": True  # Enable debug mode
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
                    print(f"\n✅ SUCCESSFUL EXTRACTION")
                    print(f"Headline: {result['headline'][:100]}...")
                    print(f"Content length: {len(result['content'])} characters")
                    print(f"Date: {result['date']}")
                    print(f"Sentiment: {result['sentiment']}")
                    print(f"Summary: {result['summary'][:100]}...")
                    
                    if 'debug' in result:
                        debug_info = result['debug']
                        print(f"\n🔍 DEBUG INFO:")
                        print(f"  Headline extraction method: {debug_info.get('headline_extraction_method', 'N/A')}")
                        print(f"  Content extraction method: {debug_info.get('content_extraction_method', 'N/A')}")
                        print(f"  Financial score: {debug_info.get('financial_score', 'N/A')}")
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
        time.sleep(3)

if __name__ == "__main__":
    test_upgraded_scraper()