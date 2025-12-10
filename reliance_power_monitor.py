import asyncio
import json
import random
from datetime import datetime
import time
from typing import Dict, List
import urllib.parse

from playwright.async_api import async_playwright

# User agents for bot detection bypass
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

# Request headers for bot detection bypass
HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Accept-Encoding": "gzip, deflate, br",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Cache-Control": "max-age=0"
}

async def scrape_reliance_power_continuously(interval_minutes: int = 5):
    """Continuously scrape Reliance Power stock data at specified intervals."""
    url = "https://www.livemint.com/market/market-stats/stocks-reliance-power-share-price-nse-bse-s0003264"
    
    print(f"Starting continuous monitoring of Reliance Power stock data every {interval_minutes} minutes...")
    print("Press Ctrl+C to stop monitoring")
    
    try:
        while True:
            try:
                # Scrape the data
                stock_data = await scrape_reliance_power_data(url)
                
                # Save to JSON file with timestamp
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"reliance_power_data_{timestamp}.json"
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(stock_data, f, indent=2, ensure_ascii=False)
                
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Data saved to {filename}")
                
                # Also save to a latest file for easy access
                with open("reliance_power_latest.json", 'w', encoding='utf-8') as f:
                    json.dump(stock_data, f, indent=2, ensure_ascii=False)
                
                # Print summary
                print_summary(stock_data)
                
                # Wait for the specified interval
                print(f"Waiting {interval_minutes} minutes for next scrape...")
                time.sleep(interval_minutes * 60)
                
            except KeyboardInterrupt:
                print("\nMonitoring stopped by user.")
                break
            except Exception as e:
                print(f"Error during scraping cycle: {e}")
                print(f"Retrying in {interval_minutes} minutes...")
                time.sleep(interval_minutes * 60)
                
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user.")

async def scrape_reliance_power_data(url: str) -> Dict[str, str]:
    """Scrape real-time Reliance Power stock data."""
    try:
        async with async_playwright() as p:
            # Launch browser
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent=random.choice(USER_AGENTS),
                extra_http_headers=HEADERS,
                viewport={"width": 1920, "height": 1080}
            )
            
            # Add cookies
            domain = urllib.parse.urlparse(url).netloc
            await context.add_cookies([
                {"name": "cookie_consent", "value": "accepted", "domain": f".{domain}", "path": "/"},
            ])
            
            page = await context.new_page()
            
            # Navigate to the page
            await page.goto(url, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(2)
            
            # Extract stock data
            stock_data = await extract_stock_data(page, url)
            
            await browser.close()
            return stock_data
            
    except Exception as e:
        print(f"Error scraping Reliance Power data: {e}")
        return _empty_stock_result(url)

async def extract_stock_data(page, url: str) -> Dict[str, str]:
    """Extract stock data from the page."""
    result = _empty_stock_result(url)
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(3000)
        
        # Extract basic stock information
        result["timestamp"] = datetime.now().isoformat()
        result["scraped_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Try to extract stock name
        try:
            name_elem = await page.query_selector("h1")
            if name_elem:
                result["company_name"] = (await name_elem.inner_text()).strip()
        except:
            pass
        
        # Extract stock price information
        try:
            # Look for current price and percentage change in a more targeted way
            content = await page.evaluate("document.body.innerText")
            
            # Extract current price (looking for ₹ symbol)
            import re
            price_match = re.search(r'[₹Rs]\s*(\d+\.?\d*)', content)
            if price_match:
                result["current_price"] = f"₹{price_match.group(1)}"
            
            # Extract percentage change
            percent_match = re.search(r'([-+]?\d+\.?\d*)%', content)
            if percent_match:
                change_value = float(percent_match.group(1))
                result["percent_change"] = f"{change_value}%"
                result["direction"] = "up" if change_value > 0 else "down" if change_value < 0 else "neutral"
        except:
            pass
        
        # Extract market data
        try:
            # Look for volume and other market data
            content = await page.evaluate("document.body.innerText")
            
            # Extract volume
            vol_match = re.search(r'Vol\s*:?\s*([0-9,.]+\s*[MK]?)', content, re.IGNORECASE)
            if vol_match:
                result["volume"] = vol_match.group(1)
                
            # Extract 52-week high/low
            range_matches = re.findall(r'(\d+\.?\d*)\s*&?\s*(\d+\.?\d*)', content)
            if len(range_matches) > 0:
                # Take the last match which is likely to be 52-week range
                if len(range_matches) > 1:
                    low_high = sorted([float(x) for x in range_matches[-1] if x])
                    if len(low_high) >= 2:
                        result["yearly_range"] = f"₹{low_high[0]} - ₹{low_high[-1]}"
        except:
            pass
        
        # Extract related news headlines
        try:
            news_headlines = await extract_news_headlines(page)
            result["related_news"] = news_headlines
        except:
            pass
            
        return result
    except Exception as e:
        print(f"Error extracting stock data: {e}")
        return result

async def extract_news_headlines(page) -> List[Dict[str, str]]:
    """Extract related news headlines."""
    news_items = []
    
    try:
        # Look for news sections with headlines
        news_elements = await page.query_selector_all("[class*='news'], [class*='News'], [class*='story']")
        
        for container in news_elements:
            try:
                # Look for headlines within container
                headlines = await container.query_selector_all("h3")
                for headline_elem in headlines:
                    try:
                        headline_text = await headline_elem.inner_text()
                        if headline_text and len(headline_text.strip()) > 10:
                            # Look for date/time information
                            parent = await headline_elem.query_selector("xpath=..")
                            date_text = ""
                            if parent:
                                date_elements = await parent.query_selector_all("[class*='date'], [class*='Date'], [class*='time']")
                                for date_elem in date_elements:
                                    date_candidate = await date_elem.inner_text()
                                    if date_candidate and any(char.isdigit() for char in date_candidate):
                                        date_text = date_candidate.strip()
                                        break
                            
                            news_items.append({
                                "headline": headline_text.strip(),
                                "date": date_text
                            })
                            
                            # Limit to reasonable number of news items
                            if len(news_items) >= 5:
                                return news_items
                    except:
                        continue
            except:
                continue
                
        return news_items
    except:
        return []

def _empty_stock_result(url: str) -> Dict[str, str]:
    """Return an empty stock result structure."""
    return {
        "company_name": "Reliance Power",
        "current_price": "",
        "percent_change": "",
        "direction": "",
        "volume": "",
        "yearly_range": "",
        "related_news": [],
        "url": url,
        "timestamp": "",
        "scraped_at": ""
    }

def print_summary(stock_data: Dict[str, str]):
    """Print a summary of the scraped data."""
    print("\n" + "="*50)
    print("RELiance POWER STOCK DATA SUMMARY")
    print("="*50)
    print(f"Company: {stock_data.get('company_name', 'N/A')}")
    print(f"Current Price: {stock_data.get('current_price', 'N/A')}")
    print(f"Percent Change: {stock_data.get('percent_change', 'N/A')}")
    print(f"Trend: {stock_data.get('direction', 'N/A')}")
    print(f"Volume: {stock_data.get('volume', 'N/A')}")
    print(f"52-Week Range: {stock_data.get('yearly_range', 'N/A')}")
    print(f"Scraped At: {stock_data.get('scraped_at', 'N/A')}")
    print(f"Related News Items: {len(stock_data.get('related_news', []))}")
    
    # Print news headlines if available
    news_items = stock_data.get('related_news', [])
    if news_items:
        print("\nRecent News:")
        print("-" * 20)
        for i, news in enumerate(news_items[:3], 1):
            print(f"{i}. {news.get('headline', 'N/A')}")
            if news.get('date'):
                print(f"   Date: {news['date']}")
    print("="*50 + "\n")

async def main():
    """Main function to start continuous monitoring."""
    print("RELiance POWER REAL-TIME STOCK MONITOR")
    print("="*40)
    
    # Ask user for monitoring interval
    try:
        interval = int(input("Enter monitoring interval in minutes (default 5): ") or "5")
        if interval < 1:
            interval = 5
    except:
        interval = 5
    
    # Start continuous monitoring
    await scrape_reliance_power_continuously(interval)

if __name__ == "__main__":
    asyncio.run(main())