import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(__file__))

from app.scraper import scrape_financial_news

def test_debug():
    # Test with a specific financial news article
    test_url = "https://www.reuters.com/business/"
    
    try:
        print(f"Scraping URL: {test_url}")
        result = scrape_financial_news(test_url)
        print("Scraping successful!")
        print(f"Headline: {result.get('headline', 'N/A')}")
        print(f"Content length: {len(result.get('content', ''))}")
        print(f"Is financial: {result.get('is_financial', 'N/A')}")
    except Exception as e:
        print(f"Scraping failed: {str(e)}")

if __name__ == "__main__":
    test_debug()