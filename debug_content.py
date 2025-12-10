import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(__file__))

from app.scraper import scrape_with_advanced_retry, extract_headline_multistage
from app.utils import clean_content, is_financial_content
from bs4 import BeautifulSoup

def debug_content():
    """Debug the content extraction"""
    url = "https://economictimes.indiatimes.com/tata-motors-passenger-vehicles-ltd/stocks/companyid-12934.cms"
    
    print(f"Debugging content extraction for: {url}")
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
        
        # Extract headline using multistage approach
        headline = extract_headline_multistage(soup, html_content)
        print(f"Extracted headline: '{headline}'")
        print(f"Headline length: {len(headline.strip()) if headline else 0}")
        
        # Extract all text content
        all_text = soup.get_text()
        print(f"All text length: {len(all_text)}")
        
        # Clean content
        cleaned_content = clean_content(all_text)
        print(f"Cleaned content length: {len(cleaned_content)}")
        
        # Show first 500 characters of cleaned content
        print(f"First 500 characters of cleaned content:")
        print("-" * 40)
        print(cleaned_content[:500])
        print("-" * 40)
        
        # Check if it's financial content
        is_financial = is_financial_content(cleaned_content)
        print(f"Is financial content: {is_financial}")
        
        if not is_financial:
            # Check profile indicators
            content_lower = cleaned_content.lower()
            profile_indicators = [
                'company profile', 'stock profile', 'share price', 'market capitalization',
                'financial performance', 'corporate information', 'business overview',
                'company information', 'stock information', 'equity', 'ticker',
                'bse:', 'nse:', 'stock code', 'isin code', 'sector:', 'industry:'
            ]
            profile_matches = [(indicator, indicator in content_lower) for indicator in profile_indicators]
            matched_indicators = [indicator for indicator, matched in profile_matches if matched]
            
            print(f"Profile indicators matched: {matched_indicators}")
            print(f"Number of profile indicators matched: {len(matched_indicators)}")
            
        # Check if this is a profile page
        content_lower = cleaned_content.lower()
        profile_indicators = [
            'company profile', 'stock profile', 'share price', 'market capitalization',
            'financial performance', 'corporate information', 'business overview',
            'company information', 'stock information', 'equity', 'ticker'
        ]
        is_profile_page = sum(1 for indicator in profile_indicators if indicator in content_lower) >= 2
        print(f"Is profile page: {is_profile_page}")
        
        # Check content length requirements
        min_content_length = 100 if is_profile_page else 250
        print(f"Min content length required: {min_content_length}")
        print(f"Actual content length: {len(cleaned_content)}")
        print(f"Content length check passed: {len(cleaned_content) >= min_content_length}")
        
        # Check headline length requirements
        min_headline_length = 3 if is_profile_page else 6
        headline_length = len(headline.strip() if headline else "")
        print(f"Min headline length required: {min_headline_length}")
        print(f"Actual headline length: {headline_length}")
        print(f"Headline length check passed: {headline_length >= min_headline_length}")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_content()