import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(__file__))

from app.scraper import scrape_with_advanced_retry, extract_headline_multistage, extract_content_multistage
from app.utils import clean_content, is_financial_content, generate_summary, analyze_sentiment
from app.extractor import extract_date
from bs4 import BeautifulSoup
from urllib.parse import urlparse

def full_debug():
    """Full debug of the scraping process"""
    url = "https://economictimes.indiatimes.com/tata-motors-passenger-vehicles-ltd/stocks/companyid-12934.cms"
    
    print(f"Full debugging of scraping process for: {url}")
    print("=" * 60)
    
    # Get domain for source field
    parsed_url = urlparse(url)
    source = parsed_url.netloc.replace('www.', '')
    print(f"Source: {source}")
    
    try:
        # Scrape content with advanced retry mechanism
        print("Step 1: Scraping content...")
        html_content = scrape_with_advanced_retry(url)
        
        if not html_content:
            print("Failed to retrieve content")
            return
            
        print(f"HTML content length: {len(html_content)}")
        
        # Parse with BeautifulSoup
        print("Step 2: Parsing with BeautifulSoup...")
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract headline using multistage approach
        print("Step 3: Extracting headline...")
        headline = extract_headline_multistage(soup, html_content)
        print(f"Extracted headline: '{headline}'")
        print(f"Headline length: {len(headline.strip()) if headline else 0}")
        
        # Extract content using 9-layer pipeline
        print("Step 4: Extracting content...")
        raw_content = extract_content_multistage(soup, html_content)
        print(f"Raw content length: {len(raw_content)}")
        print(f"Raw content: {raw_content[:500]}... (truncated)")
        
        # Clean content
        print("Step 5: Cleaning content...")
        content = clean_content(raw_content)
        print(f"Cleaned content length: {len(content)}")
        print(f"Cleaned content: {content[:500]}... (truncated)")
        
        # Validate content is financial
        print("Step 6: Validating financial content...")
        is_financial = is_financial_content(content)
        print(f"Is financial content: {is_financial}")
        
        if not is_financial:
            # Check profile indicators
            content_lower = content.lower()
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
        content_lower = content.lower()
        profile_indicators = [
            'company profile', 'stock profile', 'share price', 'market capitalization',
            'financial performance', 'corporate information', 'business overview',
            'company information', 'stock information', 'equity', 'ticker'
        ]
        is_profile_page = sum(1 for indicator in profile_indicators if indicator in content_lower) >= 2
        print(f"Is profile page: {is_profile_page}")
        
        # Validate content length
        min_content_length = 100 if is_profile_page else 250
        content_length_valid = len(content) >= min_content_length
        print(f"Content length check: {content_length_valid} (required: {min_content_length}, actual: {len(content)})")
        
        if not content_length_valid:
            print("ERROR: Content too short")
            return
        
        # Validate headline length
        min_headline_length = 3 if is_profile_page else 6
        headline_length = len(headline.strip() if headline else "")
        headline_length_valid = headline_length >= min_headline_length
        print(f"Headline length check: {headline_length_valid} (required: {min_headline_length}, actual: {headline_length})")
        
        if not headline_length_valid:
            print("ERROR: Headline too short")
            return
            
        # Extract date
        print("Step 7: Extracting date...")
        date_time = extract_date(soup, html_content)
        print(f"Extracted date/time: {date_time}")
        
        # Split date and time
        date = date_time.split('T')[0] if 'T' in date_time else date_time
        time_part = date_time.split('T')[1] if 'T' in date_time else ""
        print(f"Date: {date}")
        print(f"Time: {time_part}")
        
        # Generate summary and sentiment
        print("Step 8: Generating summary and sentiment...")
        summary = generate_summary(content)
        sentiment = analyze_sentiment(content)
        print(f"Summary length: {len(summary)}")
        print(f"Sentiment: {sentiment}")
        
        # Return structured data
        result = {
            "success": True,
            "blocked": False,
            "headline": headline.strip() if headline else "",
            "content": content.strip(),
            "date": date,
            "time": time_part,
            "summary": summary,
            "sentiment": sentiment,
            "source": source,
            "url": url,
            "error": ""
        }
        
        print("\nFINAL RESULT:")
        print("=" * 30)
        for key, value in result.items():
            if key == "content":
                print(f"{key}: {value[:100]}... (truncated)")
            else:
                print(f"{key}: {value}")
                
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    full_debug()