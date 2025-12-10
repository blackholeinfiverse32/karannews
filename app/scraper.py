import asyncio
import json
import random
import re
import time
from urllib.parse import urlparse
from datetime import datetime, timedelta

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import requests

from .extractor import extract_headline, extract_date, extract_content
from .utils import generate_summary, analyze_sentiment, is_financial_content, clean_content
from .antibot import (
    create_stealth_context, 
    apply_stealth_to_page,
    simulate_human_behavior, 
    detect_cloudflare_challenge,
    get_random_proxy,
    get_random_user_agent
)

def handle_infinite_scroll(page):
    """Handle infinite scroll and 'Load More' buttons"""
    previous_height = None
    tries = 0
    max_tries = 5
    
    while tries < max_tries:
        current_height = page.evaluate("document.body.scrollHeight")
        
        # If height hasn't changed, we've reached the end or there's no more content
        if previous_height == current_height:
            break
            
        previous_height = current_height
        
        # Scroll to bottom
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        
        # Wait for new content to load
        time.sleep(random.uniform(0.5, 2))
        
        # Check for "Load More" buttons and click them
        try:
            load_more_buttons = page.query_selector_all("button")
            for button in load_more_buttons:
                try:
                    if button.is_visible():
                        button_text = button.text_content().lower()
                        if 'load' in button_text or 'more' in button_text:
                            button.click()
                            time.sleep(random.uniform(0.5, 2))
                except:
                    pass
        except:
            pass
                
        tries += 1

def scrape_with_advanced_retry(url, max_retries=5):
    """Scrape with advanced retry mechanism using different approaches"""
    for attempt in range(max_retries):
        browser = None
        context = None
        page = None
        
        try:
            with sync_playwright() as p:
                # Launch browser with stealth options
                browser = p.chromium.launch(
                    headless=True,
                    args=[
                        "--no-sandbox",
                        "--disable-setuid-sandbox",
                        "--disable-blink-features=AutomationControlled",
                        "--disable-extensions"
                    ]
                )
                
                # Create stealth context with random fingerprint
                context = create_stealth_context(browser)
                page = context.new_page()
                
                # Apply stealth measures to the page
                apply_stealth_to_page(page)
                
                # Set adaptive timeout based on attempt
                timeout = 15000 if attempt == 0 else 20000 if attempt == 1 else 25000 if attempt == 2 else 30000
                
                # Enable JavaScript and wait for network idle
                page.goto(url, wait_until="networkidle", timeout=timeout)
                
                # Additional wait for JavaScript to load
                time.sleep(random.uniform(2, 5))
                
                # Try different wait strategies
                page.wait_for_load_state("domcontentloaded")
                page.wait_for_load_state("load")
                
                # Simulate human-like behavior
                simulate_human_behavior(page)
                
                # Handle infinite scroll
                handle_infinite_scroll(page)
                
                # Get page content
                html_content = page.content()
                
                # Check for Cloudflare challenge
                if detect_cloudflare_challenge(html_content):
                    print(f"Cloudflare challenge detected on attempt {attempt + 1}")
                    # If this is not the last attempt, try again with new fingerprint
                    if attempt < max_retries - 1:
                        raise Exception("Cloudflare challenge detected")
                
                # Close browser
                if browser:
                    browser.close()
                
                return html_content
                
        except Exception as e:
            # Close browser if it was opened
            if browser:
                try:
                    browser.close()
                except:
                    pass
            
            print(f"Attempt {attempt + 1} failed: {str(e)}")
            if attempt < max_retries - 1:
                # Wait before retrying with a new context
                time.sleep(random.uniform(5, 10))
            else:
                raise e
    
    return None

def extract_content_multistage(soup, html_content):
    """Extract content using 9-layer extraction pipeline"""
    best_content = ""
    
    # Stage 1: JSON-LD Article schema
    try:
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                if isinstance(data, list):
                    for item in data:
                        if '@type' in item and item['@type'] in ['NewsArticle', 'Article']:
                            if 'articleBody' in item:
                                content = item['articleBody']
                                if len(content) > len(best_content):
                                    best_content = content
                elif isinstance(data, dict):
                    if '@type' in data and data['@type'] in ['NewsArticle', 'Article']:
                        if 'articleBody' in data:
                            content = data['articleBody']
                            if len(content) > len(best_content):
                                best_content = content
            except:
                continue
    except:
        pass
    
    # Stage 2: OpenGraph og:article
    try:
        og_article = soup.find('meta', property='og:article')
        if og_article and og_article.get('content'):
            content = og_article['content']
            if len(content) > len(best_content):
                best_content = content
    except:
        pass
    
    # Stage 3: Twitter meta data
    try:
        twitter_desc = soup.find('meta', attrs={'name': 'twitter:description'})
        if twitter_desc and twitter_desc.get('content'):
            content = twitter_desc['content']
            if len(content) > len(best_content):
                best_content = content
    except:
        pass
    
    # Stage 4: <article> tag content
    try:
        article = soup.find('article')
        if article:
            paragraphs = article.find_all('p')
            if paragraphs:
                content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                if len(content) > len(best_content):
                    best_content = content
    except:
        pass
    
    # Stage 5: News-specific selectors
    try:
        news_selectors = [
            '.story-body', '.article-text', '.post-body', '.entry-content',
            '.news-content', '.story-content', '.article-body-text'
        ]
        for selector in news_selectors:
            content_div = soup.select_one(selector)
            if content_div:
                paragraphs = content_div.find_all('p')
                if paragraphs:
                    content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                    if len(content) > len(best_content):
                        best_content = content
    except:
        pass
    
    # Stage 6: H1 + following paragraph blocks
    try:
        h1 = soup.find('h1')
        if h1:
            # Get siblings and parent content
            content_parts = []
            for sibling in h1.next_siblings:
                if sibling.name == 'p':
                    content_parts.append(sibling.get_text().strip())
            if content_parts:
                content = ' '.join(content_parts)
                if len(content) > len(best_content):
                    best_content = content
    except:
        pass
    
    # Stage 7: All <p> text cleaned and concatenated
    try:
        all_paragraphs = soup.find_all('p')
        if all_paragraphs:
            content = ' '.join([p.get_text().strip() for p in all_paragraphs if p.get_text().strip()])
            if len(content) > len(best_content):
                best_content = content
    except:
        pass
    
    # Stage 8: Shadow DOM extraction (simplified)
    try:
        # Look for common shadow DOM indicators
        shadow_indicators = soup.find_all(attrs={"data-shadow-root": True})
        if shadow_indicators:
            content_parts = []
            for indicator in shadow_indicators:
                content_parts.append(indicator.get_text().strip())
            if content_parts:
                content = ' '.join(content_parts)
                if len(content) > len(best_content):
                    best_content = content
    except:
        pass
    
    # Stage 9: JS-rendered DOM snapshot extraction
    try:
        body = soup.find('body')
        if body:
            body_text = body.get_text()
            # Clean up the text
            cleaned_text = ' '.join(body_text.split())
            if len(cleaned_text) > len(best_content):
                best_content = cleaned_text
    except:
        pass
    
    return best_content

def extract_headline_multistage(soup, html_content):
    """Extract headline using multi-layered approach"""
    # Stage 1: JSON-LD
    try:
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                if isinstance(data, list):
                    for item in data:
                        if '@type' in item and item['@type'] in ['NewsArticle', 'Article']:
                            if 'headline' in item:
                                return item['headline']
                elif isinstance(data, dict):
                    if '@type' in data and data['@type'] in ['NewsArticle', 'Article']:
                        if 'headline' in data:
                            return data['headline']
            except:
                continue
    except:
        pass
    
    # Stage 2: OpenGraph
    try:
        og_title = soup.find('meta', property='og:title')
        if og_title and og_title.get('content'):
            return og_title['content']
    except:
        pass
    
    # Stage 3: Twitter meta
    try:
        twitter_title = soup.find('meta', attrs={'name': 'twitter:title'})
        if twitter_title and twitter_title.get('content'):
            return twitter_title['content']
    except:
        pass
    
    # Stage 4: H1 tags
    try:
        h1_tags = soup.find_all('h1')
        if h1_tags:
            headlines = [tag.get_text().strip() for tag in h1_tags if tag.get_text().strip()]
            if headlines:
                return max(headlines, key=len)
    except:
        pass
    
    # Stage 5: Title tag
    try:
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text().strip()
    except:
        pass
    
    # Stage 6: Article header
    try:
        article = soup.find('article')
        if article:
            header = article.find(['h1', 'h2', 'h3'])
            if header:
                return header.get_text().strip()
    except:
        pass
    
    return ""

def scrape_financial_news(url):
    """
    Main function to scrape financial news from a URL with advanced anti-bot evasion
    
    Args:
        url (str): The URL to scrape
        
    Returns:
        dict: Financial news data with all required fields
    """
    # Validate URL
    if not url or not re.match(r'^https?://', url):
        return {
            "success": False,
            "blocked": False,
            "headline": "",
            "content": "",
            "date": "",
            "time": "",
            "summary": "",
            "sentiment": "",
            "source": "",
            "url": url,
            "error": "Invalid URL provided"
        }
    
    # Get domain for source field
    parsed_url = urlparse(url)
    source = parsed_url.netloc.replace('www.', '')
    
    try:
        # Scrape content with advanced retry mechanism
        html_content = scrape_with_advanced_retry(url)
        
        if not html_content:
            return {
                "success": False,
                "blocked": True,
                "headline": "",
                "content": "",
                "date": "",
                "time": "",
                "summary": "",
                "sentiment": "",
                "source": source,
                "url": url,
                "error": "Failed to retrieve content from the URL after multiple attempts"
            }
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract headline using multistage approach
        headline = extract_headline_multistage(soup, html_content)
        
        # Extract content using 9-layer pipeline
        raw_content = extract_content_multistage(soup, html_content)
        
        # Clean content
        content = clean_content(raw_content)
        
        # Validate content is financial
        is_financial = is_financial_content(content)
        
        # If not financial content, return appropriate error
        if not is_financial:
            return {
                "success": False,
                "blocked": False,
                "headline": "",
                "content": "",
                "date": "",
                "time": "",
                "summary": "",
                "sentiment": "",
                "source": source,
                "url": url,
                "error": "Non-financial content"
            }
        
        # For profile pages, we have less strict content length requirements
        # Check if this is a profile page
        content_lower = content.lower()
        profile_indicators = [
            'company profile', 'stock profile', 'share price', 'market capitalization',
            'financial performance', 'corporate information', 'business overview',
            'company information', 'stock information', 'equity', 'ticker'
        ]
        is_profile_page = sum(1 for indicator in profile_indicators if indicator in content_lower) >= 2
        
        # Validate content length
        min_content_length = 100 if is_profile_page else 250
        if len(content) < min_content_length:
            return {
                "success": False,
                "blocked": False,
                "headline": "",
                "content": "",
                "date": "",
                "time": "",
                "summary": "",
                "sentiment": "",
                "source": source,
                "url": url,
                "error": "Content too short to be valid financial article"
            }
        
        # Validate headline length
        min_headline_length = 3 if is_profile_page else 6
        if len(headline.strip() if headline else "") < min_headline_length:
            return {
                "success": False,
                "blocked": False,
                "headline": "",
                "content": "",
                "date": "",
                "time": "",
                "summary": "",
                "sentiment": "",
                "source": source,
                "url": url,
                "error": "Headline too short"
            }
        
        # Extract date
        date_time = extract_date(soup, html_content)
        
        # Split date and time
        date = date_time.split('T')[0] if 'T' in date_time else date_time
        time_part = date_time.split('T')[1] if 'T' in date_time else ""
        
        # Generate summary and sentiment
        summary = generate_summary(content)
        sentiment = analyze_sentiment(content)
        
        # Return structured data
        return {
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
    except Exception as e:
        # Handle scraping errors
        error_msg = str(e).lower()
        if "cloudflare" in error_msg or "challenge" in error_msg or "captcha" in error_msg:
            blocked = True
            error = "Advanced anti-bot protection detected"
        elif "timeout" in error_msg:
            blocked = True
            error = "Timeout during scraping"
        else:
            blocked = True
            error = f"Scraping failed: {str(e)}"
            
        return {
            "success": False,
            "blocked": blocked,
            "headline": "",
            "content": "",
            "date": "",
            "time": "",
            "summary": "",
            "sentiment": "",
            "source": source,
            "url": url,
            "error": error
        }