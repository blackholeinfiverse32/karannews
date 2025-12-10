import requests
import json

def test_specific_article():
    """Test the scraper with a specific financial article"""
    url = "http://127.0.0.1:8000/scrape"
    
    # Test with a specific article URL (you would replace this with a real article URL)
    test_payload = {
        "url": "https://www.reuters.com/business/finance/"  # This is a general URL, not a specific article
    }
    
    try:
        print("Testing specific financial article scraping...")
        print(f"Sending request to: {url}")
        print(f"Payload: {test_payload}")
        
        response = requests.post(url, json=test_payload, timeout=60)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("Response:")
            print(json.dumps(result, indent=2))
            
            if result['success']:
                print("\n✅ SUCCESS: Extracted real financial content")
                print(f"Headline: {result['headline']}")
                print(f"Content length: {len(result['content'])} characters")
                print(f"Date: {result['date']}")
                print(f"Sentiment: {result['sentiment']}")
            else:
                print(f"\n❌ FAILED: {result['error']}")
                if result['blocked']:
                    print("Reason: Blocked by anti-bot protection")
                else:
                    print("Reason: Content validation failed")
        else:
            print(f"HTTP Error: {response.text}")
            
    except Exception as e:
        print(f"Request failed: {str(e)}")

if __name__ == "__main__":
    test_specific_article()