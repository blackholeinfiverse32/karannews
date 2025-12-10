import requests
from bs4 import BeautifulSoup
import json
from app.scraper import scrape_with_retry
from app.extractor import extract_headline, extract_date, extract_content
from app.utils import clean_content, is_financial_content

# Test with a financial URL
url = "https://www.investopedia.com/tech/netflix-stock-surges-after-warner-bros-deal/"

print(f"Testing URL: {url}")

# Try to get the raw HTML
try:
    html_content = scrape_with_retry(url)
    if html_content:
        print(f"Successfully retrieved HTML content (length: {len(html_content)})")
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract data
        headline = extract_headline(soup, html_content)
        date_time = extract_date(soup, html_content)
        raw_content = extract_content(soup)
        cleaned_content = clean_content(raw_content)
        
        print(f"Headline: '{headline}' (length: {len(headline)})")
        print(f"Date: {date_time}")
        print(f"Raw content length: {len(raw_content)}")
        print(f"Cleaned content length: {len(cleaned_content)}")
        print(f"Is financial content: {is_financial_content(cleaned_content)}")
        
        # Show first 500 characters of cleaned content
        print(f"First 500 chars of cleaned content: {cleaned_content[:500]}")
        
        # Save raw HTML for inspection
        with open("debug_raw_html.html", "w", encoding="utf-8") as f:
            f.write(html_content)
        print("Raw HTML saved to debug_raw_html.html")
        
        # Save cleaned content
        with open("debug_cleaned_content.txt", "w", encoding="utf-8") as f:
            f.write(cleaned_content)
        print("Cleaned content saved to debug_cleaned_content.txt")
    else:
        print("Failed to retrieve HTML content")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()