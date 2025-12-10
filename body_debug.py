import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(__file__))

from app.scraper import scrape_with_advanced_retry
from bs4 import BeautifulSoup

def body_debug():
    """Debug the body content extraction"""
    url = "https://economictimes.indiatimes.com/tata-motors-passenger-vehicles-ltd/stocks/companyid-12934.cms"
    
    print(f"Debugging body content extraction for: {url}")
    print("=" * 60)
    
    try:
        # Scrape content with advanced retry mechanism
        html_content = scrape_with_advanced_retry(url)
        
        if not html_content:
            print("Failed to retrieve content")
            return
            
        print(f"HTML content length: {len(html_content)}")
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Check body
        body = soup.find('body')
        if body:
            print(f"Body found")
            body_text = body.get_text()
            print(f"Body text length: {len(body_text)}")
            print(f"Body text (first 500 chars): {body_text[:500]}")
            
            # Clean up the text
            cleaned_text = ' '.join(body_text.split())
            print(f"Cleaned text length: {len(cleaned_text)}")
            print(f"Cleaned text (first 500 chars): {cleaned_text[:500]}")
        else:
            print("No body found")
            
        # Check for common content divs
        common_selectors = [
            '.content', '.main-content', '.article-content', '.post-content',
            '.news-content', '.story-content', '.container', '.wrapper',
            '.main', '#main', '.page-content', '.entry-content'
        ]
        
        for selector in common_selectors:
            element = soup.select_one(selector)
            if element:
                text = element.get_text()
                if len(text) > 50:  # Only show if there's significant content
                    print(f"Found content in '{selector}': {len(text)} chars")
                    print(f"  First 200 chars: {text[:200]}")
                    
        # Check for divs with financial-related classes
        financial_selectors = [
            '.stock', '.share-price', '.market-data', '.financial-data',
            '.company-profile', '.profile', '.quote', '.price'
        ]
        
        for selector in financial_selectors:
            elements = soup.select(selector)
            if elements:
                print(f"Found {len(elements)} elements with selector '{selector}'")
                for i, element in enumerate(elements[:3]):  # Show first 3
                    text = element.get_text().strip()
                    if text:
                        print(f"  Element {i+1}: {text[:100]}")
                        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    body_debug()