import asyncio
import json
import random
from datetime import datetime
import re
from typing import Dict, List
import urllib.parse

from playwright.async_api import async_playwright

async def scrape_reliance_power_data():
    """Scrape Reliance Power stock data and save to JSON."""
    url = "https://www.livemint.com/market/market-stats/stocks-reliance-power-share-price-nse-bse-s0003264"
    
    try:
        async with async_playwright() as p:
            # Launch browser
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080}
            )
            
            # Add cookies
            await context.add_cookies([
                {"name": "cookie_consent", "value": "accepted", "domain": ".livemint.com", "path": "/"},
            ])
            
            page = await context.new_page()
            
            # Navigate to the page
            print("Navigating to Reliance Power stock page...")
            await page.goto(url, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(2)
            
            # Extract stock data
            print("Extracting stock data...")
            stock_data = await extract_clean_stock_data(page, url)
            
            await browser.close()
            return stock_data
            
    except Exception as e:
        print(f"Error scraping Reliance Power data: {e}")
        return {
            "company_name": "Reliance Power",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

async def extract_clean_stock_data(page, url: str) -> Dict[str, str]:
    """Extract clean stock data from the page."""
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
        # Get page content
        content = await page.evaluate("document.body.innerText")
        
        # Extract current price (looking for ₹ symbol followed by numbers)
        price_match = re.search(r'[₹Rs]\s*(\d+\.?\d*)', content)
        if price_match:
            result["current_price"] = f"₹{price_match.group(1)}"
        
        # Extract percentage change
        percent_match = re.search(r'([-+]?\d+\.?\d*)%', content)
        if percent_match:
            change_value = float(percent_match.group(1))
            result["percent_change"] = f"{change_value}%"
            result["direction"] = "up" if change_value > 0 else "down" if change_value < 0 else "neutral"
        
        # Extract volume
        vol_match = re.search(r'Vol\s*:?\s*([0-9,.]+\s*[MK]?)', content, re.IGNORECASE)
        if vol_match:
            result["volume"] = vol_match.group(1)
        
        # Extract market cap
        market_cap_match = re.search(r'Market Cap\s*:?\s*([₹Rs]?\s*[0-9,.]+\s*[CK]?)', content, re.IGNORECASE)
        if market_cap_match:
            result["market_cap"] = market_cap_match.group(1)
        
        # Extract P/E ratio
        pe_match = re.search(r'P/E\s*:?\s*([0-9,.]+)', content, re.IGNORECASE)
        if pe_match:
            result["pe_ratio"] = pe_match.group(1)
        
        # Extract 52-week range
        range_matches = re.findall(r'52\s*week.*?([0-9.]+).*?([0-9.]+)', content, re.IGNORECASE | re.DOTALL)
        if range_matches:
            low, high = range_matches[0]
            result["yearly_range"] = f"₹{low} - ₹{high}"
        
        # Extract some key headlines
        await extract_key_headlines(page, result)
        
        return result
    except Exception as e:
        print(f"Error extracting stock data: {e}")
        result["extraction_error"] = str(e)
        return result

async def extract_key_headlines(page, result: Dict):
    """Extract key headlines from the page."""
    try:
        # Look for news headlines
        headlines = await page.query_selector_all("h3")
        news_items = []
        
        for headline_elem in headlines:
            try:
                headline_text = await headline_elem.inner_text()
                if headline_text and len(headline_text.strip()) > 15:
                    # Check if it looks like a news headline (contains typical keywords)
                    if any(keyword in headline_text.lower() for keyword in 
                          ['power', 'reliance', 'stock', 'share', 'market', 'gain', 'loss', 'ed', 'chargesheet']):
                        # Look for date information near the headline
                        parent = await headline_elem.query_selector("xpath=..")
                        date_text = ""
                        if parent:
                            # Try to find date elements nearby
                            date_elements = await parent.query_selector_all("*")
                            for date_elem in date_elements:
                                date_candidate = await date_elem.inner_text()
                                # Look for date-like text
                                if date_candidate and re.search(r'\d{1,2}\s*(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)', 
                                                              date_candidate.lower()):
                                    date_text = date_candidate.strip()
                                    break
                        
                        news_items.append({
                            "headline": headline_text.strip(),
                            "date": date_text
                        })
                        
                        # Limit to 5 news items
                        if len(news_items) >= 5:
                            break
            except:
                continue
        
        result["related_news"] = news_items
    except:
        pass

async def main():
    """Main function to scrape Reliance Power data and save to clean JSON."""
    print("Scraping real-time Reliance Power stock data...")
    
    # Scrape the data
    stock_data = await scrape_reliance_power_data()
    
    # Save to JSON file with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"reliance_power_clean_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(stock_data, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")
    
    # Also save to a latest file for easy access
    with open("reliance_power_latest_clean.json", 'w', encoding='utf-8') as f:
        json.dump(stock_data, f, indent=2, ensure_ascii=False)
    
    print("Latest data also saved to reliance_power_latest_clean.json")
    
    # Print clean summary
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

if __name__ == "__main__":
    asyncio.run(main())