import asyncio
import json
import random
from datetime import datetime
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

async def scrape_reliance_power_data() -> Dict[str, str]:
    """Scrape real-time Reliance Power stock data."""
    url = "https://www.livemint.com/market/market-stats/stocks-reliance-power-share-price-nse-bse-s0003264"
    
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
            # Look for current price
            price_elements = await page.query_selector_all("[class*='price'], [class*='Price'], [class*='stock']")
            for elem in price_elements:
                text = await elem.inner_text()
                if "₹" in text or "Rs" in text:
                    result["current_price"] = text.strip()
                    break
        except:
            pass
        
        # Extract additional stock metrics
        try:
            # Look for percentage change
            change_elements = await page.query_selector_all("[class*='change'], [class*='Change']")
            for elem in change_elements:
                text = await elem.inner_text()
                if "%" in text:
                    if "+" in text:
                        result["percent_change"] = text.strip()
                        result["direction"] = "up"
                    elif "-" in text:
                        result["percent_change"] = text.strip()
                        result["direction"] = "down"
                    else:
                        result["percent_change"] = text.strip()
                    break
        except:
            pass
        
        # Extract market data
        try:
            # Look for market cap, volume, etc.
            data_elements = await page.query_selector_all("div, span, p")
            for elem in data_elements:
                text = await elem.inner_text()
                if "Market Cap" in text or "Volume" in text or "Turnover" in text:
                    result["market_data"] = result.get("market_data", "") + text.strip() + "; "
        except:
            pass
        
        # Extract related news
        try:
            news_items = await extract_related_news(page)
            result["related_news"] = news_items
        except:
            pass
            
        return result
    except Exception as e:
        print(f"Error extracting stock data: {e}")
        return result

async def extract_related_news(page) -> List[Dict[str, str]]:
    """Extract related news articles."""
    news_items = []
    
    try:
        # Look for news sections
        news_containers = await page.query_selector_all("[class*='news'], [class*='News'], [class*='story']")
        
        for container in news_containers:
            try:
                # Look for news links within container
                news_links = await container.query_selector_all("a[href*='news']")
                for link_elem in news_links:
                    try:
                        href = await link_elem.get_attribute("href")
                        if href:
                            full_url = urllib.parse.urljoin("https://www.livemint.com", href)
                            
                            # Get headline
                            headline_elem = await link_elem.query_selector("h3")
                            if not headline_elem:
                                headline_elem = await link_elem
                            
                            headline = ""
                            if headline_elem:
                                headline = (await headline_elem.inner_text()).strip()
                            
                            # Look for date
                            date_elem = await link_elem.query_selector("[class*='date'], [class*='Date']")
                            date = ""
                            if date_elem:
                                date = (await date_elem.inner_text()).strip()
                            
                            if headline:
                                news_items.append({
                                    "headline": headline,
                                    "url": full_url,
                                    "date": date
                                })
                    except:
                        continue
                        
                # Limit to reasonable number of news items
                if len(news_items) >= 10:
                    break
                    
            except:
                continue
                
        return news_items[:10]  # Return max 10 news items
    except:
        return []

def _empty_stock_result(url: str) -> Dict[str, str]:
    """Return an empty stock result structure."""
    return {
        "company_name": "Reliance Power",
        "current_price": "",
        "percent_change": "",
        "direction": "",
        "market_data": "",
        "related_news": [],
        "url": url,
        "timestamp": "",
        "scraped_at": ""
    }

async def main():
    """Main function to scrape Reliance Power data and save to JSON."""
    print("Scraping real-time Reliance Power stock data...")
    
    # Scrape the data
    stock_data = await scrape_reliance_power_data()
    
    # Save to JSON file
    filename = f"reliance_power_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(stock_data, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")
    
    # Also save to a latest file for easy access
    with open("reliance_power_latest.json", 'w', encoding='utf-8') as f:
        json.dump(stock_data, f, indent=2, ensure_ascii=False)
    
    print("Latest data also saved to reliance_power_latest.json")
    
    # Print summary
    print("\nScraped Data Summary:")
    print("-" * 30)
    print(f"Company: {stock_data.get('company_name', 'N/A')}")
    print(f"Current Price: {stock_data.get('current_price', 'N/A')}")
    print(f"Percent Change: {stock_data.get('percent_change', 'N/A')}")
    print(f"Direction: {stock_data.get('direction', 'N/A')}")
    print(f"Scraped At: {stock_data.get('scraped_at', 'N/A')}")
    print(f"Related News Items: {len(stock_data.get('related_news', []))}")

if __name__ == "__main__":
    asyncio.run(main())