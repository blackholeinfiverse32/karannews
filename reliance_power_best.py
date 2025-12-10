import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

def scrape_reliance_power_best():
    """Scrape Reliance Power stock data with proper encoding handling."""
    url = "https://www.livemint.com/market/market-stats/stocks-reliance-power-share-price-nse-bse-s0003264"
    
    # Headers to mimic a real browser
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    try:
        print("Sending request to Reliance Power stock page...")
        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = 'utf-8'  # Ensure proper encoding
        
        print("Parsing HTML content...")
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract stock data
        stock_data = extract_stock_data_best(soup, url)
        
        return stock_data
        
    except Exception as e:
        print(f"Error scraping Reliance Power data: {e}")
        return {
            "company_name": "Reliance Power",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

def extract_stock_data_best(soup, url: str) -> dict:
    """Extract stock data with better parsing."""
    result = {
        "company_name": "Reliance Power",
        "current_price": "",
        "percent_change": "",
        "direction": "",
        "volume": "",
        "market_cap": "",
        "pe_ratio": "",
        "yearly_range": "",
        "related_news": [],
        "url": url,
        "timestamp": datetime.now().isoformat(),
        "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    try:
        # Get page text content
        page_text = soup.get_text()
        
        # Extract current price with better regex
        # Look for patterns like ₹35.40 or Rs 35.40
        price_matches = re.findall(r'[₹Rs]\s*(\d+(?:\.\d+)?)', page_text)
        if price_matches:
            # Take the first significant price (usually the main stock price)
            for price in price_matches:
                price_value = float(price)
                if price_value > 1:  # Filter out very small values
                    result["current_price"] = f"₹{price}"
                    break
        
        # Extract percentage change with better filtering
        percent_matches = re.findall(r'([-+]?\d+(?:\.\d+)?)\s*%', page_text)
        if percent_matches:
            # Find the main percentage change (usually appears early in the text)
            for match in percent_matches:
                change_value = float(match)
                # Look for a more complete match with % sign
                full_match = re.search(rf'{re.escape(match)}\s*%', page_text)
                if full_match and abs(change_value) > 0.1:
                    result["percent_change"] = f"{change_value}%"
                    result["direction"] = "up" if change_value > 0 else "down" if change_value < 0 else "neutral"
                    break
        
        # Extract volume with better pattern matching
        vol_patterns = [
            r'Vol\s*:?\s*([0-9,.]+\s*[MK]?)',
            r'Volume\s*:?\s*([0-9,.]+\s*[MK]?)',
            r'Vol\s*:?\s*([^,\n\r]+)'
        ]
        
        for pattern in vol_patterns:
            vol_match = re.search(pattern, page_text, re.IGNORECASE)
            if vol_match:
                result["volume"] = vol_match.group(1).strip()
                break
        
        # Extract market cap
        market_cap_patterns = [
            r'Market\s*Cap\s*:?\s*([₹Rs]?\s*[0-9,.]+\s*[CLKMB]?)',
            r'Market\s*Capitalization\s*:?\s*([₹Rs]?\s*[0-9,.]+\s*[CLKMB]?)'
        ]
        
        for pattern in market_cap_patterns:
            market_cap_match = re.search(pattern, page_text, re.IGNORECASE)
            if market_cap_match:
                result["market_cap"] = market_cap_match.group(1).strip()
                break
        
        # Extract P/E ratio
        pe_match = re.search(r'[Pp]/[Ee]\s*(?:ratio)?\s*:?\s*([0-9,.]+)', page_text)
        if pe_match:
            result["pe_ratio"] = pe_match.group(1)
        
        # Extract 52-week range
        range_match = re.search(r'52\s*week.*?([0-9.]+).*?([0-9.]+)', page_text, re.IGNORECASE | re.DOTALL)
        if range_match:
            low, high = sorted([float(range_match.group(1)), float(range_match.group(2))])
            result["yearly_range"] = f"₹{low} - ₹{high}"
        
        # Extract related news headlines
        extract_news_headlines_best(soup, result)
        
        return result
    except Exception as e:
        print(f"Error extracting stock data: {e}")
        result["extraction_error"] = str(e)
        return result

def extract_news_headlines_best(soup, result: dict):
    """Extract news headlines with better selection."""
    try:
        news_items = []
        
        # Look for headlines in various elements
        headline_elements = soup.find_all(['h3', 'h2'])
        
        for element in headline_elements:
            headline_text = element.get_text().strip()
            
            # Check if it's a relevant news headline
            if (len(headline_text) > 20 and 
                any(keyword in headline_text.lower() for keyword in 
                    ['reliance', 'power', 'stock', 'share', 'market', 'gain', 'loss', 'ed', 'chargesheet', 'falls', 'jumps', 'trading'])):
                
                # Try to find date information
                date_text = ""
                
                # Look in nearby elements for dates
                parent = element.parent
                if parent:
                    # Get all text in parent and look for dates
                    parent_text = parent.get_text()
                    date_match = re.search(r'(\d{1,2}\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s*\d{2,4})', 
                                         parent_text, re.IGNORECASE)
                    if date_match:
                        date_text = date_match.group(1)
                
                news_items.append({
                    "headline": headline_text,
                    "date": date_text
                })
                
                # Limit to 5 news items
                if len(news_items) >= 5:
                    break
        
        result["related_news"] = news_items
    except Exception as e:
        print(f"Error extracting news headlines: {e}")

def save_stock_data_best(stock_data: dict):
    """Save stock data to JSON files."""
    # Save to JSON file with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"reliance_power_best_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(stock_data, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")
    
    # Also save to a latest file for easy access
    with open("reliance_power_best.json", 'w', encoding='utf-8') as f:
        json.dump(stock_data, f, indent=2, ensure_ascii=False)
    
    print("Latest data also saved to reliance_power_best.json")

def print_best_summary(stock_data: dict):
    """Print the best summary of scraped data."""
    print("\n" + "="*60)
    print("RELiance POWER STOCK DATA - REAL TIME")
    print("="*60)
    print(f"Company Name     : {stock_data.get('company_name', 'N/A')}")
    print(f"Current Price    : {stock_data.get('current_price', 'N/A')}")
    print(f"Percent Change   : {stock_data.get('percent_change', 'N/A')}")
    print(f"Trend Direction  : {stock_data.get('direction', 'N/A')}")
    print(f"Trading Volume   : {stock_data.get('volume', 'N/A')}")
    print(f"Market Cap       : {stock_data.get('market_cap', 'N/A')}")
    print(f"P/E Ratio        : {stock_data.get('pe_ratio', 'N/A')}")
    print(f"52-Week Range    : {stock_data.get('yearly_range', 'N/A')}")
    print(f"Data Scraped At  : {stock_data.get('scraped_at', 'N/A')}")
    print(f"Source URL       : {stock_data.get('url', 'N/A')}")
    
    # Print news headlines if available
    news_items = stock_data.get('related_news', [])
    if news_items:
        print(f"\nRELATED NEWS ({len(news_items)} items):")
        print("-" * 40)
        for i, news in enumerate(news_items, 1):
            print(f"{i}. {news.get('headline', 'N/A')}")
            if news.get('date'):
                print(f"   Date: {news['date']}")
    
    print("="*60)

def main():
    """Main function to scrape Reliance Power data with best practices."""
    print("Scraping real-time Reliance Power stock data (Best Version)...")
    
    # Scrape the data
    stock_data = scrape_reliance_power_best()
    
    # Save to JSON
    save_stock_data_best(stock_data)
    
    # Print clean summary
    print_best_summary(stock_data)

if __name__ == "__main__":
    main()