import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(__file__))

from app.scraper import scrape_financial_news

def test_scraper():
    """Test the scraper with a simple URL"""
    # Test with a simple URL
    url = "https://www.reuters.com/business/finance/"
    
    print(f"Testing scraper with URL: {url}")
    print("=" * 50)
    
    try:
        result = scrape_financial_news(url)
        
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
                
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_scraper()