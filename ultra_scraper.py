import asyncio
import json
import random
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import urllib.parse
from urllib.parse import urljoin, urlparse

from playwright.async_api import async_playwright

# User agents for bot detection bypass
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0"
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

async def scrape_domain(domain_url: str) -> List[Dict[str, str]]:
    """Scrape multiple articles from a domain."""
    print(f"Starting scrape of {domain_url}")
    
    # Try up to 5 different browser contexts if blocked
    for attempt in range(5):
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
                domain = urlparse(domain_url).netloc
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
                    
                    // Mock canvas fingerprinting
                    HTMLCanvasElement.prototype.toDataURL = function() {
                        return 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==';
                    };
                """)
                
                # Navigate to the domain with network idle wait
                response = await page.goto(domain_url, wait_until="networkidle", timeout=60000)
                
                # Check if the page loaded successfully
                if response.status == 200:
                    # Add a random delay to simulate human behavior
                    await asyncio.sleep(random.uniform(1, 3))
                    
                    # Extract article links
                    article_links = await _extract_article_links(page, domain_url)
                    print(f"Found {len(article_links)} article links on {domain_url}")
                    
                    if not article_links:
                        # Try alternative methods to find articles
                        article_links = await _find_articles_alternative(page, domain_url)
                        print(f"Alternative method found {len(article_links)} article links on {domain_url}")
                    
                    if article_links:
                        # Scrape multiple articles
                        articles = []
                        for i, link in enumerate(article_links[:50]):  # Limit to 50 articles max
                            print(f"Scraping article {i+1}/{min(len(article_links), 50)}: {link}")
                            try:
                                article = await _scrape_single_article(page, link, domain_url)
                                if _is_article_valid(article):
                                    articles.append(article)
                                    print(f"Successfully scraped article {i+1}")
                                else:
                                    print(f"Article {i+1} invalid, skipping")
                            except Exception as e:
                                print(f"Error scraping article {i+1}: {str(e)}")
                                continue
                            
                            # Random delay between articles
                            await asyncio.sleep(random.uniform(0.5, 2))
                        
                        # Close browser
                        await browser.close()
                        return articles
                    else:
                        print(f"No article links found on {domain_url}")
                else:
                    print(f"Failed to load {domain_url} with status {response.status}")
                
                # Close browser
                await browser.close()
                
        except Exception as e:
            print(f"Attempt {attempt + 1}: Error scraping {domain_url}: {str(e)}")
    
    # If all attempts fail, return empty list
    return []

async def _extract_article_links(page, base_url: str) -> List[str]:
    """Extract article links from the page."""
    links = []
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(3000)
        
        # Common selectors for article links
        selectors = [
            "a[href*='/news/']", "a[href*='/article/']", "a[href*='/story/']",
            "a[data-testid*='article']", "a[rel='bookmark']", 
            ".article-link", ".story-link", ".news-link",
            "h1 a", "h2 a", "h3 a", "h4 a",
            ".headline a", ".title a",
            "article h1 a", "article h2 a", "article h3 a"
        ]
        
        # Try to find "Load More" or pagination buttons
        await _click_load_more_buttons(page)
        
        # Collect links using all selectors
        for selector in selectors:
            try:
                elements = await page.query_selector_all(selector)
                for elem in elements:
                    href = await elem.get_attribute("href")
                    if href:
                        full_url = urljoin(base_url, href)
                        # Validate URL
                        if _is_valid_article_url(full_url, base_url):
                            links.append(full_url)
            except:
                continue
        
        # Remove duplicates and limit to reasonable amount
        links = list(dict.fromkeys(links))[:100]
        
        # If we don't have enough links, try generic approach
        if len(links) < 10:
            all_links = await page.query_selector_all("a[href]")
            for elem in all_links:
                href = await elem.get_attribute("href")
                if href:
                    full_url = urljoin(base_url, href)
                    if _is_valid_article_url(full_url, base_url):
                        links.append(full_url)
            links = list(dict.fromkeys(links))[:100]
        
        return links
    except Exception as e:
        print(f"Error extracting article links: {str(e)}")
        return []

async def _click_load_more_buttons(page):
    """Click load more buttons to reveal additional articles."""
    try:
        # Common selectors for load more buttons
        load_more_selectors = [
            "button[data-testid*='load']", "button[aria-label*='load']",
            ".load-more", ".loadmore", "#loadMore", "#load-more",
            "a.load-more", "a.loadmore", ".see-more", ".show-more",
            "button:has-text('Load')", "button:has-text('More')"
        ]
        
        # Click each load more button up to 3 times
        for _ in range(3):
            clicked = False
            for selector in load_more_selectors:
                try:
                    button = await page.query_selector(selector)
                    if button:
                        await button.click()
                        await page.wait_for_timeout(random.uniform(1, 2))
                        clicked = True
                except:
                    continue
            
            if not clicked:
                break
                
        # Scroll to bottom to trigger infinite scroll
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(random.uniform(1, 2))
    except:
        pass

def _is_valid_article_url(url: str, base_url: str) -> bool:
    """Check if URL is a valid article URL."""
    try:
        # Parse URLs
        base_parsed = urlparse(base_url)
        url_parsed = urlparse(url)
        
        # Must be same domain
        if url_parsed.netloc != base_parsed.netloc:
            return False
            
        # Must not be a file extension (jpg, pdf, etc.)
        if any(url.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx']):
            return False
            
        # Must not contain common non-article paths
        excluded_paths = ['tag', 'category', 'author', 'about', 'contact', 'privacy', 'terms']
        if any(path in url.lower() for path in excluded_paths):
            return False
            
        # Must contain article-like path
        article_indicators = ['/news/', '/article/', '/story/', '/post/', '/blog/']
        if any(indicator in url.lower() for indicator in article_indicators):
            return True
            
        # If no specific indicators, check if it's a page with a slug
        path_parts = url_parsed.path.strip('/').split('/')
        if len(path_parts) >= 2 and len(path_parts[-1]) > 10:
            return True
            
        return False
    except:
        return False

async def _find_articles_alternative(page, base_url: str) -> List[str]:
    """Alternative method to find articles."""
    links = []
    
    try:
        # Try to find articles by looking for common patterns
        await page.wait_for_timeout(2000)
        
        # Look for elements that might contain articles
        container_selectors = [
            ".articles", ".stories", ".news", ".posts", ".content",
            "main", "#main", "#content", ".main-content",
            "[role='main']", "[class*='main']", "[id*='main']"
        ]
        
        for selector in container_selectors:
            try:
                container = await page.query_selector(selector)
                if container:
                    # Look for links within this container
                    link_elements = await container.query_selector_all("a[href]")
                    for elem in link_elements:
                        href = await elem.get_attribute("href")
                        if href:
                            full_url = urljoin(base_url, href)
                            if _is_valid_article_url(full_url, base_url):
                                links.append(full_url)
                    if links:
                        break
            except:
                continue
                
        return list(dict.fromkeys(links))[:50]
    except:
        return []

async def _scrape_single_article(page, article_url: str, base_url: str) -> Dict[str, str]:
    """Scrape a single article."""
    # Navigate to the article
    await page.goto(article_url, wait_until="networkidle", timeout=30000)
    await asyncio.sleep(random.uniform(0.5, 1.5))
    
    # Try multiple extraction strategies
    result = await _extract_article_data(page, article_url)
    
    # If not valid, try alternative strategies
    if not _is_article_valid(result):
        result = await _extract_article_alternative(page, article_url)
    
    # Ensure source and URL are set
    if not result.get("source"):
        result["source"] = urlparse(base_url).netloc.replace("www.", "")
    if not result.get("url"):
        result["url"] = article_url
    
    return result

async def _extract_article_data(page, url: str) -> Dict[str, str]:
    """Extract article data using primary strategy."""
    result = _empty_article_result(url)
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(2000)
        
        # Extract headline
        headline_selectors = [
            "h1", "h1.headline", "h1.article-title", "h1.entry-title",
            "[data-testid='headline']", "[itemprop='headline']",
            "meta[property='og:title']", "meta[name='title']"
        ]
        
        for selector in headline_selectors:
            try:
                if selector.startswith("meta"):
                    elem = await page.query_selector(selector)
                    if elem:
                        result["headline"] = await elem.get_attribute("content")
                        if result["headline"]:
                            break
                else:
                    elem = await page.query_selector(selector)
                    if elem:
                        result["headline"] = (await elem.inner_text()).strip()
                        if result["headline"]:
                            break
            except:
                continue
        
        # Extract content
        content_selectors = [
            "article", ".article-body", ".content", ".post-content",
            "[itemprop='articleBody']", "[data-testid='article-body']",
            ".story-content", ".news-content", ".entry-content"
        ]
        
        for selector in content_selectors:
            try:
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
                                "share", "facebook", "twitter", "linkedin", "related", 
                                "access denied", "javascript", "loading", "comments"]):
                                content_parts.append(text.strip())
                    
                    if content_parts:
                        result["content"] = "\n".join(content_parts)
                        break
            except:
                continue
        
        # If no content found with selectors, try getting all text
        if not result["content"]:
            try:
                # Remove unwanted elements
                await page.evaluate("""() => {
                    const elementsToRemove = document.querySelectorAll('script, style, nav, footer, header, aside, .advertisement, .ads, .sidebar');
                    elementsToRemove.forEach(el => el.remove());
                }""")
                
                # Get body text
                body_text = await page.evaluate("document.body.innerText")
                if body_text:
                    lines = [line.strip() for line in body_text.split('\n') if line.strip()]
                    content_lines = [line for line in lines if len(line) > 50 and len(line) < 1000]
                    if content_lines:
                        result["content"] = '\n'.join(content_lines[:15])  # Limit to first 15 paragraphs
            except:
                pass
        
        # Extract date and time
        date_selectors = [
            "time", "[itemprop='datePublished']", "[property='article:published_time']",
            "meta[property='article:published_time']", "meta[name='pubdate']",
            ".publish-date", ".published", ".date"
        ]
        
        for selector in date_selectors:
            try:
                elem = await page.query_selector(selector)
                if elem:
                    if selector.startswith("meta"):
                        datetime_attr = await elem.get_attribute("content")
                    else:
                        datetime_attr = await elem.get_attribute("datetime")
                    
                    if datetime_attr:
                        # Parse datetime
                        parsed_date = _parse_datetime(datetime_attr)
                        if parsed_date:
                            result["date"] = parsed_date["date"]
                            result["time"] = parsed_date["time"]
                            break
                    else:
                        text = await elem.inner_text()
                        if text:
                            parsed_date = _parse_datetime(text.strip())
                            if parsed_date:
                                result["date"] = parsed_date["date"]
                                result["time"] = parsed_date["time"]
                                break
            except:
                continue
        
        # Generate summary if content exists
        if result["content"] and not result["summary"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
        
        # Perform sentiment analysis if content exists
        if result["content"] and not result["sentiment"]:
            result["sentiment"] = _analyze_sentiment(result["content"])
        
        return result
    except Exception as e:
        print(f"Error in primary article extraction: {str(e)}")
        return result

async def _extract_article_alternative(page, url: str) -> Dict[str, str]:
    """Extract article data using alternative strategies."""
    result = _empty_article_result(url)
    
    try:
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
        
        # Generate summary if missing but content exists
        if result["content"] and not result["summary"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
        
        # Perform sentiment analysis if missing but content exists
        if result["content"] and not result["sentiment"]:
            result["sentiment"] = _analyze_sentiment(result["content"])
        
        return result
    except Exception as e:
        print(f"Error in alternative article extraction: {str(e)}")
        return result

def _parse_datetime(date_str: str) -> Optional[Dict[str, str]]:
    """Parse datetime string into date and time."""
    if not date_str:
        return None
    
    try:
        # Handle relative time (e.g., "5 minutes ago")
        if "ago" in date_str.lower() or "minute" in date_str.lower() or "hour" in date_str.lower():
            # Calculate approximate time
            now = datetime.now()
            if "minute" in date_str.lower():
                minutes = int(re.search(r'(\d+)', date_str).group(1))
                approx_time = now - timedelta(minutes=minutes)
            elif "hour" in date_str.lower():
                hours = int(re.search(r'(\d+)', date_str).group(1))
                approx_time = now - timedelta(hours=hours)
            else:
                approx_time = now
            
            return {
                "date": approx_time.strftime("%Y-%m-%d"),
                "time": approx_time.strftime("%H:%M:%S")
            }
        
        # Try to parse ISO format dates
        if "T" in date_str and ("+" in date_str or "Z" in date_str):
            dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            return {
                "date": dt.strftime("%Y-%m-%d"),
                "time": dt.strftime("%H:%M:%S")
            }
        
        # Try common formats
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d",
            "%m/%d/%Y %H:%M:%S",
            "%m/%d/%Y %H:%M",
            "%m/%d/%Y",
            "%d/%m/%Y %H:%M:%S",
            "%d/%m/%Y %H:%M",
            "%d/%m/%Y"
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return {
                    "date": dt.strftime("%Y-%m-%d"),
                    "time": dt.strftime("%H:%M:%S")
                }
            except:
                continue
        
        # If we can't parse it, return as is
        return {
            "date": date_str,
            "time": ""
        }
    except:
        return None

async def _extract_from_json_ld(page) -> Dict[str, str]:
    """Extract data from JSON-LD structured data."""
    result = _empty_article_result("")
    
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
    result = _empty_article_result("")
    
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
    result = _empty_article_result("")
    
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
    result = _empty_article_result("")
    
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
                result["content"] = '\n'.join(content_lines[:10])
        
        return result
    except Exception as e:
        print(f"Error extracting from shadow DOM: {str(e)}")
        return result

def _merge_results(primary: Dict[str, str], secondary: Dict[str, str]) -> Dict[str, str]:
    """Merge two result dictionaries, preferring non-empty values from secondary."""
    merged = primary.copy()
    for key, value in secondary.items():
        if value and not merged.get(key):
            merged[key] = value
    return merged

def _empty_article_result(url: str) -> Dict[str, str]:
    """Return an empty article result structure."""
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

def _is_article_valid(article: Dict[str, str]) -> bool:
    """Check if article has required fields."""
    required_fields = ["headline", "content"]
    return all(article.get(field, "").strip() for field in required_fields)

def _analyze_sentiment(text: str) -> str:
    """Simple sentiment analysis."""
    if not text:
        return "neutral"
    
    # Simple keyword-based sentiment analysis
    positive_words = [
        "good", "great", "excellent", "positive", "increase", "rise", "growth", "success", 
        "benefit", "improve", "gain", "boost", "upbeat", "promising", "strong", "advantage", 
        "opportunity", "prosperity", "profit", "win", "advance", "upward", "bullish",
        "optimistic", "confidence", "achievement", "breakthrough", "innovation"
    ]
    negative_words = [
        "bad", "terrible", "negative", "decrease", "fall", "decline", "failure", "harm", 
        "worse", "loss", "drop", "crisis", "concern", "weak", "slump", "threat", "risk", 
        "danger", "problem", "issue", "lose", "retreat", "downward", "bearish",
        "pessimistic", "worried", "disappointing", "trouble", "difficulty"
    ]
    
    positive_count = sum(1 for word in positive_words if word in text.lower())
    negative_count = sum(1 for word in negative_words if word in text.lower())
    
    if positive_count > negative_count:
        return "positive"
    elif negative_count > positive_count:
        return "negative"
    else:
        return "neutral"

async def main():
    """Main function to scrape multiple domains."""
    domains = [
        "https://www.moneycontrol.com",
        "https://www.livemint.com",
        "https://www.cnbc.com",
        "https://economictimes.indiatimes.com",
        "https://news.google.com",
        "https://www.business-standard.com",
        "https://www.firstpost.com",
        "https://www.bbc.com/news",
        "https://www.worldbank.org",
        "https://www.federalreserve.gov"
    ]
    
    all_articles = []
    
    # Scrape each domain
    for domain in domains:
        print(f"\n{'='*60}")
        print(f"SCRAPING DOMAIN: {domain}")
        print(f"{'='*60}")
        
        articles = await scrape_domain(domain)
        all_articles.extend(articles)
        
        print(f"Successfully scraped {len(articles)} articles from {domain}")
        print(f"{'='*60}\n")
    
    # Save results to a JSON file
    output_filename = "ultra_scraped_news.json"
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(all_articles, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print("ULTRA-REAL-TIME NEWS SCRAPING RESULTS")
    print(f"{'='*60}")
    print(f"Total articles scraped: {len(all_articles)}")
    print(f"Data has been saved to {output_filename}")
    print(f"{'='*60}")
    
    # Display results summary
    print("\nARTICLES BY SOURCE:")
    print("-" * 30)
    source_counts = {}
    for article in all_articles:
        source = article.get('source', 'unknown')
        source_counts[source] = source_counts.get(source, 0) + 1
    
    for source, count in source_counts.items():
        print(f"{source}: {count} articles")

if __name__ == "__main__":
    asyncio.run(main())