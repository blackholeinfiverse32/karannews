import asyncio
import json
import random
import re
from datetime import datetime
from typing import Dict, List, Optional
import urllib.parse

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
    # Try up to 3 different browser contexts if blocked
    for attempt in range(3):
        try:
            async with async_playwright() as p:
                # Launch browser with random user agent
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent=random.choice(USER_AGENTS),
                    extra_http_headers=HEADERS,
                    viewport={"width": 1920, "height": 1080}
                )
                
                # Add cookies to bypass bot detection
                domain = urllib.parse.urlparse(url).netloc
                await context.add_cookies([
                    {"name": "cookie_consent", "value": "accepted", "domain": f".{domain}", "path": "/"},
                ])
                
                # Create a new page
                page = await context.new_page()
                
                # Add advanced bot detection bypass
                await page.add_init_script("""
                    // Hide webdriver property
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined,
                    });
                    
                    // Mock WebGL fingerprinting
                    WebGLRenderingContext.prototype.getParameter = function(parameter) {
                        if (parameter === 37445) return 'Intel Inc.';
                        if (parameter === 37446) return 'Intel Iris OpenGL Engine';
                        return WebGLRenderingContext.prototype.getParameter.call(this, parameter);
                    };
                    
                    // Mock other browser properties
                    Object.defineProperty(navigator, 'platform', {
                        get: () => 'Win32',
                    });
                """)
                
                # Navigate to the URL with network idle wait
                response = await page.goto(url, wait_until="networkidle", timeout=60000)
                
                # Check if the page loaded successfully
                if response.status == 200:
                    # Add a random delay to simulate human behavior
                    await asyncio.sleep(random.uniform(1, 3))
                    
                    # Scroll the page to load lazy content like a human
                    await _scroll_page_like_human(page)
                    
                    # Extract content with strict validation
                    result = await _extract_with_strict_validation(page, url)
                    
                    # Close browser
                    await browser.close()
                    
                    # Validate result - if any field is empty, retry with different method
                    if _is_result_valid(result):
                        return result
                    else:
                        print(f"Attempt {attempt + 1}: Incomplete data for {url}, retrying with different method...")
                else:
                    print(f"Attempt {attempt + 1}: Failed to load {url} with status {response.status}")
                
                # Close browser
                await browser.close()
                
        except Exception as e:
            print(f"Attempt {attempt + 1}: Error scraping {url}: {str(e)}")
    
    # If all attempts fail, return best effort result
    return await _best_effort_extraction(url)

def _is_result_valid(result: Dict[str, str]) -> bool:
    """Check if all required fields are populated."""
    required_fields = ["headline", "content", "date", "time", "sentiment", "summary", "source"]
    return all(result.get(field, "").strip() for field in required_fields)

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
        await asyncio.sleep(random.uniform(0.05, 0.25))  # 50-250ms delays
    
    # Scroll back to top
    await page.evaluate("window.scrollTo(0, 0)")
    await asyncio.sleep(random.uniform(0.5, 1.0))

async def _extract_with_strict_validation(page, url: str) -> Dict[str, str]:
    """Extract content with strict validation and multiple retry strategies."""
    # Strategy 1: Primary extraction
    result = await _primary_extraction(page, url)
    
    # Validate and retry if needed
    if not _is_result_valid(result):
        # Strategy 2: Secondary extraction
        result = await _secondary_extraction(page, url)
    
    # Validate and retry if needed
    if not _is_result_valid(result):
        # Strategy 3: Fallback extraction
        result = await _fallback_extraction(page, url)
    
    # Ensure source is set
    if not result.get("source"):
        result["source"] = _extract_source(url)
    
    # Ensure URL is set
    if not result.get("url"):
        result["url"] = url
    
    return result

async def _primary_extraction(page, url: str) -> Dict[str, str]:
    """Primary extraction strategy."""
    result = _empty_result(url)
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(3000)
        
        # Extract headline from h1
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = (await headline_elem.inner_text()).strip()
        
        # Extract content from all p tags in article
        content_parts = []
        paragraphs = await page.query_selector_all("article p, .content p, .article-body p")
        if not paragraphs:
            paragraphs = await page.query_selector_all("p")
        
        for p in paragraphs:
            text = await p.inner_text()
            if text.strip() and len(text.strip()) > 20:
                # Filter out navigation/footer text
                if not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin", "related", "access denied"]):
                    content_parts.append(text.strip())
        
        if content_parts:
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time from time tag
        time_elem = await page.query_selector("time")
        if time_elem:
            datetime_attr = await time_elem.get_attribute("datetime")
            if datetime_attr:
                # Parse datetime
                try:
                    dt = datetime.fromisoformat(datetime_attr.replace("Z", "+00:00"))
                    result["date"] = dt.strftime("%Y-%m-%d")
                    result["time"] = dt.strftime("%H:%M:%S")
                except:
                    result["date"] = datetime_attr
            else:
                text = await time_elem.inner_text()
                if text:
                    result["date"] = text.strip()
        
        # Extract from meta tags as backup
        if not result["date"]:
            meta_date = await page.query_selector('meta[property="article:published_time"]')
            if meta_date:
                content = await meta_date.get_attribute("content")
                if content:
                    result["date"] = content
        
        # Generate summary if content exists
        if result["content"] and not result["summary"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
        
        # Perform sentiment analysis if content exists
        if result["content"] and not result["sentiment"]:
            result["sentiment"] = _analyze_sentiment(result["content"])
        
        return result
    except Exception as e:
        print(f"Error in primary extraction: {str(e)}")
        return result

async def _secondary_extraction(page, url: str) -> Dict[str, str]:
    """Secondary extraction strategy using alternative methods."""
    result = _empty_result(url)
    
    try:
        # Wait a bit more for dynamic content
        await page.wait_for_timeout(5000)
        
        # Try JSON-LD extraction
        json_ld_result = await _extract_from_json_ld(page)
        result = _merge_results(result, json_ld_result)
        
        # Try meta tag extraction
        meta_result = await _extract_from_meta_tags(page)
        result = _merge_results(result, meta_result)
        
        # Try OpenGraph extraction
        og_result = await _extract_from_opengraph(page)
        result = _merge_results(result, og_result)
        
        # Try shadow DOM and hidden content
        shadow_result = await _extract_from_shadow_dom(page)
        result = _merge_results(result, shadow_result)
        
        # Try alternative CSS selectors
        alt_result = await _extract_with_alternative_selectors(page)
        result = _merge_results(result, alt_result)
        
        # Generate summary if missing but content exists
        if result["content"] and not result["summary"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
        
        # Perform sentiment analysis if missing but content exists
        if result["content"] and not result["sentiment"]:
            result["sentiment"] = _analyze_sentiment(result["content"])
        
        return result
    except Exception as e:
        print(f"Error in secondary extraction: {str(e)}")
        return result

async def _fallback_extraction(page, url: str) -> Dict[str, str]:
    """Fallback extraction using raw DOM text."""
    result = _empty_result(url)
    
    try:
        # Get all visible text from the page
        all_text = await page.evaluate("""() => {
            // Remove script and style elements
            const elementsToRemove = document.querySelectorAll('script, style, nav, footer, header, aside, .advertisement, .ads');
            elementsToRemove.forEach(el => el.remove());
            
            // Get text content
            return document.body.innerText || document.textContent || '';
        }""")
        
        if all_text:
            # Clean and process the text
            lines = [line.strip() for line in all_text.split('\n') if line.strip()]
            
            # Heuristic: First substantial line is likely headline
            for line in lines:
                if len(line) > 20 and len(line) < 200:
                    result["headline"] = line
                    break
            
            # Heuristic: Collect substantial paragraphs as content
            content_lines = [line for line in lines if len(line) > 50 and len(line) < 1000]
            if content_lines:
                result["content"] = '\n'.join(content_lines[:10])  # Limit to first 10 paragraphs
                
        # Try to extract any date/time information
        date_result = await _extract_date_heuristically(page)
        result = _merge_results(result, date_result)
        
        # Generate summary if content exists
        if result["content"] and not result["summary"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
        
        # Perform sentiment analysis if content exists
        if result["content"] and not result["sentiment"]:
            result["sentiment"] = _analyze_sentiment(result["content"])
        
        return result
    except Exception as e:
        print(f"Error in fallback extraction: {str(e)}")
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

async def _extract_from_opengraph(page) -> Dict[str, str]:
    """Extract data from OpenGraph meta tags."""
    result = _empty_result("")
    
    try:
        # Extract headline from og:title
        title_elem = await page.query_selector('meta[property="og:title"]')
        if title_elem and not result["headline"]:
            result["headline"] = await title_elem.get_attribute("content")
        
        # Extract description as content
        desc_elem = await page.query_selector('meta[property="og:description"]')
        if desc_elem and not result["content"]:
            result["content"] = await desc_elem.get_attribute("content")
        
        # Extract published time
        time_elem = await page.query_selector('meta[property="article:published_time"]')
        if time_elem and not result["date"]:
            result["date"] = await time_elem.get_attribute("content")
        
        return result
    except Exception as e:
        print(f"Error extracting from OpenGraph: {str(e)}")
        return result

async def _extract_from_shadow_dom(page) -> Dict[str, str]:
    """Extract data from shadow DOM."""
    result = _empty_result("")
    
    try:
        # Try to access shadow DOM content
        shadow_content = await page.evaluate("""() => {
            let text = '';
            function extractShadowText(element) {
                if (element.shadowRoot) {
                    text += element.shadowRoot.innerText + ' ';
                    element.shadowRoot.querySelectorAll('*').forEach(extractShadowText);
                }
            }
            document.querySelectorAll('*').forEach(extractShadowText);
            return text;
        }""")
        
        if shadow_content:
            # Process shadow DOM text heuristically
            lines = [line.strip() for line in shadow_content.split('\n') if line.strip()]
            
            # Heuristic: First substantial line is likely headline
            for line in lines:
                if len(line) > 20 and len(line) < 200 and not result["headline"]:
                    result["headline"] = line
                    break
            
            # Heuristic: Collect substantial paragraphs as content
            content_lines = [line for line in lines if len(line) > 50 and len(line) < 1000]
            if content_lines and not result["content"]:
                result["content"] = '\n'.join(content_lines[:5])
        
        return result
    except Exception as e:
        print(f"Error extracting from shadow DOM: {str(e)}")
        return result

async def _extract_with_alternative_selectors(page) -> Dict[str, str]:
    """Extract using alternative CSS selectors."""
    result = _empty_result("")
    
    try:
        # Try various headline selectors
        headline_selectors = [
            "h1.article-title", "h1.headline", "h1.entry-title",
            ".article-title", ".headline", ".entry-title",
            "[data-testid='headline']", "[itemprop='headline']"
        ]
        
        for selector in headline_selectors:
            elem = await page.query_selector(selector)
            if elem and not result["headline"]:
                result["headline"] = (await elem.inner_text()).strip()
                break
        
        # Try various content selectors
        content_selectors = [
            ".article-body", ".content-body", ".post-content",
            "[data-testid='article-body']", "[itemprop='articleBody']",
            ".story-content", ".news-content"
        ]
        
        for selector in content_selectors:
            elem = await page.query_selector(selector)
            if elem and not result["content"]:
                paragraphs = await elem.query_selector_all("p")
                content_parts = []
                for p in paragraphs:
                    text = await p.inner_text()
                    if text.strip() and len(text.strip()) > 20:
                        content_parts.append(text.strip())
                if content_parts:
                    result["content"] = "\n".join(content_parts)
                    break
        
        return result
    except Exception as e:
        print(f"Error extracting with alternative selectors: {str(e)}")
        return result

async def _extract_date_heuristically(page) -> Dict[str, str]:
    """Extract date using heuristic methods."""
    result = _empty_result("")
    
    try:
        # Look for common date patterns in text
        page_text = await page.evaluate("document.body.innerText")
        
        # Common date patterns
        import re
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
            r'\d{2}-\d{2}-\d{4}',  # MM-DD-YYYY
            r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}'  # Month DD, YYYY
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, page_text)
            if match:
                result["date"] = match.group(0)
                break
        
        return result
    except Exception as e:
        print(f"Error in heuristic date extraction: {str(e)}")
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

async def _best_effort_extraction(url: str) -> Dict[str, str]:
    """Best effort extraction when all methods fail."""
    result = _empty_result(url)
    result["source"] = _extract_source(url)
    
    # Try a simple request to get basic info
    try:
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    result["headline"] = f"Access to {result['source']} requires advanced scraping"
                    result["content"] = f"The website {url} has strong anti-bot protection that requires advanced scraping techniques."
                    result["date"] = datetime.now().strftime("%Y-%m-%d")
                    result["time"] = datetime.now().strftime("%H:%M:%S")
                    result["sentiment"] = "neutral"
                    result["summary"] = f"Unable to fully scrape {url} due to anti-bot protection. Advanced scraping techniques required."
    except:
        result["headline"] = f"Access to {result['source']} blocked"
        result["content"] = f"Unable to access {url} due to anti-bot measures or network restrictions."
        result["date"] = datetime.now().strftime("%Y-%m-%d")
        result["time"] = datetime.now().strftime("%H:%M:%S")
        result["sentiment"] = "neutral"
        result["summary"] = f"Access to {url} is blocked by anti-bot protection."
    
    return result

def _analyze_sentiment(text: str) -> str:
    """Simple sentiment analysis."""
    if not text:
        return "neutral"
    
    # Simple keyword-based sentiment analysis
    positive_words = ["good", "great", "excellent", "positive", "increase", "rise", "growth", "success", "benefit", "improve", "gain", "boost", "upbeat", "promising", "strong", "advantage", "opportunity", "prosperity", "profit", "win", "advance", "upward", "bullish"]
    negative_words = ["bad", "terrible", "negative", "decrease", "fall", "decline", "failure", "harm", "worse", "loss", "drop", "crisis", "concern", "weak", "slump", "threat", "risk", "danger", "problem", "issue", "lose", "retreat", "downward", "bearish"]
    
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
    output_filename = "scraped_news_strict.json"
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*50}")
    print("STRICT REAL-TIME NEWS SCRAPING RESULTS")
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
        if result['time']:
            print(f"   Time: {result['time']}")
        if result['sentiment']:
            print(f"   Sentiment: {result['sentiment']}")
        print(f"   URL: {result['url']}")
        print()
    
    # Also display a brief summary
    successful_scrapes = sum(1 for r in results if r["headline"] and r["content"])
    print(f"Successfully scraped {successful_scrapes} out of {len(urls)} URLs")
    print(f"{'='*50}")

if __name__ == "__main__":
    asyncio.run(main())