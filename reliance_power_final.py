import asyncio
import json
import random
from datetime import datetime
import re
import requests
from bs4 import BeautifulSoup

def scrape_reliance_power_with_requests():
    """Scrape Reliance Power stock data using requests and BeautifulSoup."""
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
        response.raise_for_status()
        
        print("Parsing HTML content...")
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract stock data
        stock_data = extract_stock_data_from_soup(soup, url)
        
        return stock_data
        
    except Exception as e:
        print(f"Error scraping Reliance Power data: {e}")
        return {
            "company_name": "Reliance Power",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

def extract_stock_data_from_soup(soup, url: str) -> dict:
    """Extract stock data from BeautifulSoup object."""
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
        
        # Extract current price (looking for ₹ symbol followed by numbers)
        price_match = re.search(r'[₹Rs]\s*(\d+\.?\d*)', page_text)
        if price_match:
            result["current_price"] = f"₹{price_match.group(1)}"
        
        # Extract percentage change
        percent_matches = re.findall(r'([-+]?\d+\.?\d*)%', page_text)
        if percent_matches:
            # Take the first significant percentage (likely the main stock change)
            for match in percent_matches:
                change_value = float(match)
                if abs(change_value) > 0.1:  # Filter out very small percentages
                    result["percent_change"] = f"{change_value}%"
                    result["direction"] = "up" if change_value > 0 else "down" if change_value < 0 else "neutral"
                    break
        
        # Extract volume
        vol_match = re.search(r'Vol(?:ume)?\s*:?\s*([0-9,.]+\s*[MK]?)', page_text, re.IGNORECASE)
        if vol_match:
            result["volume"] = vol_match.group(1)
        
        # Extract market cap
        market_cap_match = re.search(r'Market\s*Cap(?:italization)?\s*:?\s*([₹Rs]?\s*[0-9,.]+\s*[CLKMB]?)', page_text, re.IGNORECASE)
        if market_cap_match:
            result["market_cap"] = market_cap_match.group(1)
        
        # Extract P/E ratio
        pe_match = re.search(r'P/E\s*(?:ratio)?\s*:?\s*([0-9,.]+)', page_text, re.IGNORECASE)
        if pe_match:
            result["pe_ratio"] = pe_match.group(1)
        
        # Extract 52-week range
        range_match = re.search(r'52\s*[-]?week.*?range.*?([0-9.]+).*?[0-9.]+', page_text, re.IGNORECASE)
        if range_match:
            # Find both low and high values
            range_values = re.findall(r'\d+\.\d+', page_text[page_text.find('52'):page_text.find('52')+200])
            if len(range_values) >= 2:
                low, high = sorted([float(v) for v in range_values[:2]])
                result["yearly_range"] = f"₹{low} - ₹{high}"
        
        # Extract related news headlines
        extract_news_headlines(soup, result)
        
        return result
    except Exception as e:
        print(f"Error extracting stock data: {e}")
        result["extraction_error"] = str(e)
        return result

def extract_news_headlines(soup, result: dict):
    """Extract news headlines from the page."""
    try:
        news_items = []
        
        # Look for elements that might contain news headlines
        # Try different approaches to find news
        potential_news_containers = soup.find_all(['h3', 'h2', 'h4'])
        
        for element in potential_news_containers:
            headline_text = element.get_text().strip()
            
            # Check if it looks like a financial news headline
            if (len(headline_text) > 15 and 
                any(keyword in headline_text.lower() for keyword in 
                    ['reliance', 'power', 'stock', 'share', 'market', 'gain', 'loss', 'ed', 'chargesheet', 'falls', 'jumps'])):
                
                # Try to find a date associated with this headline
                date_text = ""
                
                # Look for sibling elements that might contain dates
                parent = element.parent
                if parent:
                    siblings = parent.find_all(text=True)
                    for sibling_text in siblings:
                        if re.search(r'\d{1,2}\s*(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)', 
                                   sibling_text.lower()):
                            date_text = sibling_text.strip()
                            break
                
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

def save_stock_data(stock_data: dict):
    """Save stock data to JSON files."""
    # Save to JSON file with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"reliance_power_final_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(stock_data, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")
    
    # Also save to a latest file for easy access
    with open("reliance_power_latest_final.json", 'w', encoding='utf-8') as f:
        json.dump(stock_data, f, indent=2, ensure_ascii=False)
    
    print("Latest data also saved to reliance_power_latest_final.json")

def print_clean_summary(stock_data: dict):
    """Print a clean summary of the scraped data."""
    print("\n" + "="*50)
    print("RELiance POWER STOCK DATA")
    print("="*50)
    print(f"Company: {stock_data.get('company_name', 'N/A')}")
    print(f"Current Price: {stock_data.get('current_price', 'N/A')}")
    print(f"Percent Change: {stock_data.get('percent_change', 'N/A')}")
    print(f"Trend: {stock_data.get('direction', 'N/A')}")
    print(f"Volume: {stock_data.get('volume', 'N/A')}")
    print(f"Market Cap: {stock_data.get('market_cap', 'N/A')}")
    print(f"P/E Ratio: {stock_data.get('pe_ratio', 'N/A')}")
    print(f"52-Week Range: {stock_data.get('yearly_range', 'N/A')}")
    print(f"Scraped At: {stock_data.get('scraped_at', 'N/A')}")
    
    # Print news headlines if available
    news_items = stock_data.get('related_news', [])
    if news_items:
        print(f"\nRelated News ({len(news_items)} items):")
        print("-" * 30)
        for i, news in enumerate(news_items, 1):
            print(f"{i}. {news.get('headline', 'N/A')}")
            if news.get('date'):
                print(f"   Date: {news['date']}")
    
    print("="*50)

def main():
    """Main function to scrape Reliance Power data and save to JSON."""
    print("Scraping real-time Reliance Power stock data using requests...")
    
    # Scrape the data
    stock_data = scrape_reliance_power_with_requests()
    
    # Save to JSON
    save_stock_data(stock_data)
    
    # Print clean summary
    print_clean_summary(stock_data)

if __name__ == "__main__":
    main()