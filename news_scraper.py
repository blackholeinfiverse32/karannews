import asyncio
import json
import random
import re
from datetime import datetime
from typing import Dict, List, Optional

from playwright.async_api import async_playwright

# Handle compression libraries
try:
    import brotli
except ImportError:
    brotli = None

try:
    import gzip
except ImportError:
    gzip = None

try:
    import zlib
except ImportError:
    zlib = None

# User agents for bot detection bypass
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:89.0) Gecko/20100101 Firefox/89.0"
]

# Request headers for bot detection bypass
HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Accept-Encoding": "gzip, deflate, br",
}

async def scrape_news(url: str) -> Dict[str, str]:
    """Scrape news from the given URL using Playwright with JS rendering and retry mechanisms."""
    async with async_playwright() as p:
        # Launch browser with random user agent
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            extra_http_headers=HEADERS,
            viewport={"width": 1920, "height": 1080}
        )
        
        # Add cookies to bypass bot detection
        await context.add_cookies([
            {"name": "cookie_consent", "value": "accepted", "domain": ".moneycontrol.com", "path": "/"},
            {"name": "cookie_consent", "value": "accepted", "domain": ".livemint.com", "path": "/"},
            {"name": "cookie_consent", "value": "accepted", "domain": ".cnbc.com", "path": "/"},
            {"name": "cookie_consent", "value": "accepted", "domain": ".economictimes.indiatimes.com", "path": "/"},
            {"name": "cookie_consent", "value": "accepted", "domain": ".business-standard.com", "path": "/"},
            {"name": "cookie_consent", "value": "accepted", "domain": ".firstpost.com", "path": "/"},
            {"name": "cookie_consent", "value": "accepted", "domain": ".bbc.com", "path": "/"},
            {"name": "cookie_consent", "value": "accepted", "domain": ".worldbank.org", "path": "/"},
            {"name": "cookie_consent", "value": "accepted", "domain": ".federalreserve.gov", "path": "/"},
        ])
        
        # Create a new page
        page = await context.new_page()
        
        try:
            # Add some human-like behavior
            await page.evaluate("""() => { 
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
            }""")
            
            # Enable WebGL and GPU fingerprinting
            await page.add_init_script("""
                WebGLRenderingContext.prototype.getParameter = function(parameter) {
                    // Mock WebGL fingerprinting
                    if (parameter === 37445) return 'Intel Inc.';
                    if (parameter === 37446) return 'Intel Iris OpenGL Engine';
                    return WebGLRenderingContext.prototype.getParameter.call(this, parameter);
                };
            """)
            
            # Navigate to the URL with network idle wait
            response = await page.goto(url, wait_until="networkidle", timeout=60000)
            
            # Check if the page loaded successfully
            if response.status != 200:
                print(f"Failed to load {url} with status {response.status}")
                # Try again with a delay
                await asyncio.sleep(random.uniform(3, 6))
                response = await page.goto(url, wait_until="load", timeout=60000)
                if response.status != 200:
                    await browser.close()
                    # Retry with different strategies
                    return await _retry_scraping(url, p)
            
            # Add a random delay to simulate human behavior
            await asyncio.sleep(random.uniform(2, 4))
            
            # Scroll the page to load lazy content
            await _scroll_page_like_human(page)
            
            # Extract content with retry mechanism
            result = await _extract_with_retry(page, url)
            result["url"] = url
            
            # Close browser
            await browser.close()
            
            return result
            
        except Exception as e:
            print(f"Error scraping {url}: {str(e)}")
            await browser.close()
            # Retry with different strategies
            return await _retry_scraping(url, p)

async def _retry_scraping(url: str, p) -> Dict[str, str]:
    """Retry scraping with different strategies."""
    print(f"Retrying {url} with different strategies...")
    
    # Strategy 1: Different wait strategy
    try:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            extra_http_headers=HEADERS,
            viewport={"width": 1920, "height": 1080}
        )
        
        page = await context.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        await asyncio.sleep(random.uniform(3, 5))
        await _scroll_page_like_human(page)
        
        result = await _extract_with_retry(page, url)
        result["url"] = url
        
        await browser.close()
        if any(result.values()):  # If any field has content
            return result
    except:
        pass
    
    # Strategy 2: Longer wait
    try:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            extra_http_headers=HEADERS,
            viewport={"width": 1920, "height": 1080}
        )
        
        page = await context.new_page()
        await page.goto(url, wait_until="load", timeout=90000)
        await asyncio.sleep(random.uniform(5, 8))
        await _scroll_page_like_human(page)
        
        result = await _extract_with_retry(page, url)
        result["url"] = url
        
        await browser.close()
        if any(result.values()):  # If any field has content
            return result
    except:
        pass
    
    # If all strategies fail, return empty result
    return _empty_result(url)

async def _scroll_page_like_human(page):
    """Scroll the page like a human to trigger lazy-loaded content."""
    # Get page height
    page_height = await page.evaluate("document.body.scrollHeight")
    
    # Scroll in increments like a human
    current_position = 0
    while current_position < page_height:
        scroll_increment = random.randint(300, 800)
        current_position += scroll_increment
        if current_position > page_height:
            current_position = page_height
            
        await page.evaluate(f"window.scrollTo(0, {current_position})")
        await asyncio.sleep(random.uniform(0.1, 0.5))
    
    # Scroll back to top
    await page.evaluate("window.scrollTo(0, 0)")
    await asyncio.sleep(random.uniform(0.5, 1.0))

async def _extract_with_retry(page, url: str) -> Dict[str, str]:
    """Extract content with retry mechanism using different strategies."""
    # Strategy 1: Primary extraction
    result = await _extract_content(page, url)
    
    # If any field is empty, try secondary strategies
    if not all([result["headline"], result["content"], result["date"]]):
        # Strategy 2: Secondary CSS selectors
        secondary_result = await _extract_secondary_strategy(page, url)
        result = _merge_results(result, secondary_result)
    
    # If still missing fields, try JSON-LD extraction
    if not all([result["headline"], result["content"], result["date"]]):
        json_ld_result = await _extract_from_json_ld(page)
        result = _merge_results(result, json_ld_result)
    
    # If still missing fields, try meta tags
    if not all([result["headline"], result["content"], result["date"]]):
        meta_result = await _extract_from_meta_tags(page)
        result = _merge_results(result, meta_result)
    
    # Ensure all fields have values (even if empty strings)
    for key in ["headline", "content", "date", "time", "sentiment", "summary", "source"]:
        if key not in result:
            result[key] = ""
    
    # Generate summary if missing but content exists
    if not result["summary"] and result["content"]:
        sentences = result["content"].split('.')[:4]
        result["summary"] = '. '.join(sentences) + '.'
    
    # Perform sentiment analysis if missing but content exists
    if not result["sentiment"] and result["content"]:
        result["sentiment"] = _analyze_sentiment(result["content"])
    
    # Set source if missing
    if not result["source"]:
        result["source"] = _extract_source(url)
    
    return result

def _merge_results(primary: Dict[str, str], secondary: Dict[str, str]) -> Dict[str, str]:
    """Merge two result dictionaries, preferring non-empty values from secondary."""
    merged = primary.copy()
    for key, value in secondary.items():
        if value and not merged.get(key):
            merged[key] = value
    return merged

def _extract_source(url: str) -> str:
    """Extract source from URL."""
    import urllib.parse
    domain = urllib.parse.urlparse(url).netloc
    return domain.replace("www.", "")

def _empty_result(url: str) -> Dict[str, str]:
    """Return an empty result structure."""
    return {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "",
        "url": url
    }

async def _extract_content(page, url: str) -> Dict[str, str]:
    """Extract content based on the website."""
    # Initialize result
    result = _empty_result(url)
    
    # Extract based on website
    if "moneycontrol.com" in url:
        result = await _extract_moneycontrol(page)
    elif "livemint.com" in url:
        result = await _extract_livemint(page)
    elif "cnbc.com" in url:
        result = await _extract_cnbc(page)
    elif "economictimes.indiatimes.com" in url:
        result = await _extract_economic_times(page)
    elif "news.google.com" in url:
        result = await _extract_google_news(page)
    elif "business-standard.com" in url:
        result = await _extract_business_standard(page)
    elif "firstpost.com" in url:
        result = await _extract_firstpost(page)
    elif "bbc.com" in url:
        result = await _extract_bbc(page)
    elif "worldbank.org" in url:
        result = await _extract_world_bank(page)
    elif "federalreserve.gov" in url:
        result = await _extract_federal_reserve(page)
    else:
        # Generic extraction
        result = await _extract_generic(page)
    
    return result

async def _extract_secondary_strategy(page, url: str) -> Dict[str, str]:
    """Secondary extraction strategy using alternative selectors."""
    result = _empty_result(url)
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(3000)
        
        # Extract headline using multiple selectors
        headline_selectors = [
            "h1", "h2", "[class*='headline']", "[class*='title']", 
            "[data-testid='headline']", "[itemprop='headline']"
        ]
        for selector in headline_selectors:
            elem = await page.query_selector(selector)
            if elem:
                result["headline"] = await elem.inner_text()
                if result["headline"]:
                    break
        
        # Extract content using multiple selectors
        content_selectors = [
            "article", "[class*='content']", "[class*='article']", 
            "[itemprop='articleBody']", "[data-testid='article-body']"
        ]
        for selector in content_selectors:
            elem = await page.query_selector(selector)
            if elem:
                # Get all paragraph text
                paragraphs = await elem.query_selector_all("p")
                content_parts = []
                for p in paragraphs:
                    text = await p.inner_text()
                    if text.strip() and len(text.strip()) > 20:
                        # Filter out navigation/footer text
                        if not any(skip in text.lower() for skip in [
                            "©", "all rights reserved", "terms of use", "privacy policy", 
                            "cookie", "sign in", "register", "subscribe", "newsletter",
                            "share", "facebook", "twitter", "linkedin", "related"]):
                            content_parts.append(text.strip())
                if content_parts:
                    result["content"] = "\n".join(content_parts)
                    break
        
        # Extract date using multiple selectors
        date_selectors = [
            "time", "[class*='date']", "[class*='published']", 
            "[itemprop='datePublished']", "[data-testid='publish-date']"
        ]
        for selector in date_selectors:
            elem = await page.query_selector(selector)
            if elem:
                # Try datetime attribute first
                date_text = await elem.get_attribute("datetime")
                if not date_text:
                    date_text = await elem.inner_text()
                if date_text:
                    result["date"] = date_text.strip()
                    break
        
        return result
    except Exception as e:
        print(f"Error in secondary extraction strategy: {str(e)}")
        return result

async def _extract_from_json_ld(page) -> Dict[str, str]:
    """Extract data from JSON-LD structured data."""
    result = _empty_result("")
    
    try:
        # Get all script tags with JSON-LD
        script_elements = await page.query_selector_all('script[type="application/ld+json"]')
        
        for script_elem in script_elements:
            json_text = await script_elem.inner_html()
            if json_text:
                try:
                    import json as json_lib
                    data = json_lib.loads(json_text)
                    
                    # Handle both single objects and arrays
                    if isinstance(data, list):
                        data = data[0] if data else {}
                    
                    # Extract headline
                    if not result["headline"]:
                        result["headline"] = data.get("headline", "")
                    
                    # Extract content
                    if not result["content"]:
                        result["content"] = data.get("articleBody", "")
                    
                    # Extract date
                    if not result["date"]:
                        result["date"] = data.get("datePublished", "")
                    
                    # Extract time
                    if not result["time"]:
                        result["time"] = data.get("dateModified", "")
                    
                    # If we found any data, break
                    if any(result.values()):
                        break
                        
                except:
                    continue
                    
        return result
    except Exception as e:
        print(f"Error extracting from JSON-LD: {str(e)}")
        return result

async def _extract_from_meta_tags(page) -> Dict[str, str]:
    """Extract data from meta tags."""
    result = _empty_result("")
    
    try:
        # Extract headline from title tag
        title_elem = await page.query_selector("title")
        if title_elem and not result["headline"]:
            result["headline"] = await title_elem.inner_text()
        
        # Extract date from meta tags
        date_meta_selectors = [
            'meta[property="article:published_time"]',
            'meta[name="pubdate"]',
            'meta[name="publish-date"]'
        ]
        
        for selector in date_meta_selectors:
            elem = await page.query_selector(selector)
            if elem and not result["date"]:
                result["date"] = await elem.get_attribute("content")
                if result["date"]:
                    break
        
        # Extract description as content fallback
        desc_elem = await page.query_selector('meta[name="description"]')
        if desc_elem and not result["content"]:
            result["content"] = await desc_elem.get_attribute("content")
        
        return result
    except Exception as e:
        print(f"Error extracting from meta tags: {str(e)}")
        return result

async def _extract_livemint(page):
    """Extract content from LiveMint."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1.headline")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content - try multiple approaches
        content_elem = await page.query_selector(".contentSec")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs from the page
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                # Filter out very short paragraphs and common navigation/footer text
                if len(text.strip()) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text.strip())
            if content_parts:
                result["content"] = "\n".join(content_parts)
        else:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = await page.query_selector(".publishOn")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Extract source
        result["source"] = "LiveMint"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting LiveMint content: {str(e)}")
    
    return result

async def _extract_cnbc(page):
    """Extract content from CNBC."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1.ArticleHeader-headline")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content
        content_elem = await page.query_selector(".ArticleBody-articleBody")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs from the page
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                # Filter out very short paragraphs and common navigation/footer text
                if len(text.strip()) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text.strip())
            if content_parts:
                result["content"] = "\n".join(content_parts)
        else:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = await page.query_selector(".ArticleHeader-time")
        if not date_elem:
            date_elem = await page.query_selector("time")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Extract source
        result["source"] = "CNBC"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting CNBC content: {str(e)}")
    
    return result

async def _extract_economic_times(page):
    """Extract content from Economic Times."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1.artTitle")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content
        content_elem = await page.query_selector(".artText")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs from the page
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                # Filter out very short paragraphs and common navigation/footer text
                if len(text.strip()) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text.strip())
            if content_parts:
                result["content"] = "\n".join(content_parts)
        else:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = await page.query_selector(".artDate")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Extract source
        result["source"] = "Economic Times"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting Economic Times content: {str(e)}")
    
    return result

async def _extract_google_news(page):
    """Extract content from Google News."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content - try multiple approaches for Google News
        content_elem = await page.query_selector("article")
        if not content_elem:
            content_elem = await page.query_selector(".xBbh9")
        if not content_elem:
            # Try to get all paragraphs from the page
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                # Filter out very short paragraphs and common navigation/footer text
                if len(text.strip()) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text.strip())
            if content_parts:
                result["content"] = "\n".join(content_parts)
        else:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract source
        result["source"] = "Google News"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting Google News content: {str(e)}")
    
    return result

async def _extract_business_standard(page):
    """Extract content from Business Standard."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1.ArticleHeadertop")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content
        content_elem = await page.query_selector(".MainStory")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs from the page
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                # Filter out very short paragraphs and common navigation/footer text
                if len(text.strip()) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text.strip())
            if content_parts:
                result["content"] = "\n".join(content_parts)
        else:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = await page.query_selector(".storyMeta")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Extract source
        result["source"] = "Business Standard"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting Business Standard content: {str(e)}")
    
    return result

async def _extract_firstpost(page):
    """Extract content from Firstpost."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content
        content_elem = await page.query_selector(".full-cont")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs from the page
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                # Filter out very short paragraphs and common navigation/footer text
                if len(text.strip()) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text.strip())
            if content_parts:
                result["content"] = "\n".join(content_parts)
        else:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = await page.query_selector(".author")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Extract source
        result["source"] = "Firstpost"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting Firstpost content: {str(e)}")
    
    return result

async def _extract_bbc(page):
    """Extract content from BBC."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content - try multiple approaches for BBC
        content_elem = await page.query_selector("[data-component='text-block']")
        if not content_elem:
            content_elem = await page.query_selector(".story-body__inner")
        if not content_elem:
            # Try to get all paragraphs from the page
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                # Filter out very short paragraphs and common navigation/footer text
                if len(text.strip()) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin", "related topics"]):
                    content_parts.append(text.strip())
            if content_parts:
                result["content"] = "\n".join(content_parts)
        else:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = await page.query_selector("time")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            # Try to get datetime attribute first
            date_text = await date_elem.get_attribute("datetime")
            if not date_text:
                date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Extract source
        result["source"] = "BBC"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting BBC content: {str(e)}")
    
    return result

async def _extract_world_bank(page):
    """Extract content from World Bank."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content - try multiple approaches for World Bank
        content_elem = await page.query_selector(".content")
        if not content_elem:
            content_elem = await page.query_selector(".news-content")
        if not content_elem:
            # Try to get all paragraphs from the page
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                # Filter out very short paragraphs and common navigation/footer text
                if len(text.strip()) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text.strip())
            if content_parts:
                result["content"] = "\n".join(content_parts)
        else:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = await page.query_selector(".date-display-single")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Extract source
        result["source"] = "World Bank"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting World Bank content: {str(e)}")
    
    return result

async def _extract_federal_reserve(page):
    """Extract content from Federal Reserve."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content - try multiple approaches for Federal Reserve
        content_elem = await page.query_selector(".content")
        if not content_elem:
            content_elem = await page.query_selector(".news-content")
        if not content_elem:
            # Try to get all paragraphs from the page
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                # Filter out very short paragraphs and common navigation/footer text
                if len(text.strip()) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text.strip())
            if content_parts:
                result["content"] = "\n".join(content_parts)
        else:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = await page.query_selector(".date")
        if not date_elem:
            date_elem = await page.query_selector(".published")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Extract source
        result["source"] = "Federal Reserve"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting Federal Reserve content: {str(e)}")
    
    return result

async def _extract_generic(page):
    """Generic content extraction for unknown websites."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": ""
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline (try common selectors)
        headline_selectors = ["h1", "h2", ".headline", ".title", ".article-title"]
        for selector in headline_selectors:
            headline_elem = await page.query_selector(selector)
            if headline_elem:
                result["headline"] = await headline_elem.inner_text()
                break
        
        # Extract content (try common selectors)
        content_selectors = ["article", ".content", ".article-body", ".post-content", ".story-content"]
        for selector in content_selectors:
            content_elem = await page.query_selector(selector)
            if content_elem:
                # Get all paragraph text
                paragraphs = await content_elem.query_selector_all("p")
                content_parts = []
                for p in paragraphs:
                    text = await p.inner_text()
                    if text.strip():
                        content_parts.append(text.strip())
                result["content"] = "\n".join(content_parts)
                break
        
        # Extract date (try common selectors)
        date_selectors = [".date", ".published", "time", ".timestamp"]
        for selector in date_selectors:
            date_elem = await page.query_selector(selector)
            if date_elem:
                # Try to get datetime attribute first
                date_text = await date_elem.get_attribute("datetime")
                if not date_text:
                    date_text = await date_elem.inner_text()
                result["date"] = date_text.strip()
                break
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting generic content: {str(e)}")
    
    return result

async def _extract_moneycontrol(page):
    """Extract content from MoneyControl."""
    result = _empty_result("")
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Extract headline
        headline_elem = await page.query_selector("h1.article_title")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Extract content
        content_elem = await page.query_selector(".arti-flow")
        if not content_elem:
            content_elem = await page.query_selector(".content_wrapper")
        if content_elem:
            # Get all paragraph text
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text.strip())
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = await page.query_selector(".arttidate")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Extract source
        result["source"] = "MoneyControl"
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Simple sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error extracting MoneyControl content: {str(e)}")
    
    return result

def _analyze_sentiment(text: str) -> str:
    """Simple sentiment analysis."""
    if not text:
        return ""
    
    # Simple keyword-based sentiment analysis
    positive_words = ["good", "great", "excellent", "positive", "increase", "rise", "growth", "success", "benefit", "improve", "gain", "boost", "upbeat", "promising", "strong", "advantage", "opportunity", "prosperity", "profit", "win", "advance"]
    negative_words = ["bad", "terrible", "negative", "decrease", "fall", "decline", "failure", "harm", "worse", "loss", "drop", "crisis", "concern", "weak", "slump", "threat", "risk", "danger", "problem", "issue", "lose", "retreat"]
    
    positive_count = sum(1 for word in positive_words if word in text.lower())
    negative_count = sum(1 for word in negative_words if word in text.lower())
    
    if positive_count > negative_count:
        return "positive"
    elif negative_count > positive_count:
        return "negative"
    else:
        return "neutral"

async def main():
    """Main function to scrape news from all URLs."""
    urls = [
        "https://www.moneycontrol.com",
        "https://www.livemint.com",
        "https://www.cnbc.com",
        "https://economictimes.indiatimes.com/news?from=mdr",
        "https://news.google.com",
        "https://www.business-standard.com",
        "https://www.firstpost.com",
        "https://www.bbc.com/news/world",
        "https://www.worldbank.org",
        "https://www.federalreserve.gov"
    ]
    
    # Scrape all URLs concurrently
    tasks = [scrape_news(url) for url in urls]
    results = await asyncio.gather(*tasks)
    
    # Save results to a JSON file
    output_filename = "scraped_news_advanced.json"
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*50}")
    print("ADVANCED REAL-TIME NEWS SCRAPING RESULTS")
    print(f"{'='*50}")
    print(f"Data has been saved to {output_filename}")
    print(f"{'='*50}")
    
    # Display results in a more readable format
    print("\nSCRAPED NEWS:")
    print("-" * 50)
    for i, result in enumerate(results, 1):
        print(f"{i}. {result['source']} - {result['headline'][:50]}{'...' if len(result['headline']) > 50 else ''}")
        if result['content']:
            print(f"   Content: {len(result['content'])} characters extracted")
        if result['date']:
            print(f"   Date: {result['date']}")
        if result['sentiment']:
            print(f"   Sentiment: {result['sentiment']}")
        print(f"   URL: {result['url']}")
        print()
    
    # Also display a brief summary
    successful_scrapes = sum(1 for r in results if r["headline"] or r["content"])
    print(f"Successfully scraped {successful_scrapes} out of {len(urls)} URLs")
    print(f"{'='*50}")

if __name__ == "__main__":
    asyncio.run(main())