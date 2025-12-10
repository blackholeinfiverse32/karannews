"""
Site-specific scrapers for financial news websites.
Each function handles the unique structure and anti-bot measures of a specific site.
"""

import asyncio
import random
from typing import Dict

async def scrape_moneycontrol(page) -> Dict[str, str]:
    """Scrape content from MoneyControl."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "MoneyControl"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1.article_title")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector(".arti-flow")
        if not content_elem:
            content_elem = await page.query_selector(".content_wrapper")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            result["content"] = await content_elem.inner_text()
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Try to get date
        date_elem = await page.query_selector(".arttidate")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping MoneyControl: {str(e)}")
    
    return result

async def scrape_livemint(page) -> Dict[str, str]:
    """Scrape content from LiveMint."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "LiveMint"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1.headline")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector(".contentSec")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            result["content"] = await content_elem.inner_text()
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Try to get date
        date_elem = await page.query_selector(".publishOn")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping LiveMint: {str(e)}")
    
    return result

async def scrape_cnbc(page) -> Dict[str, str]:
    """Scrape content from CNBC."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "CNBC"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1.ArticleHeader-headline")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector(".ArticleBody-articleBody")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            result["content"] = await content_elem.inner_text()
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Try to get date
        date_elem = await page.query_selector(".ArticleHeader-time")
        if not date_elem:
            date_elem = await page.query_selector("time")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping CNBC: {str(e)}")
    
    return result

async def scrape_economic_times(page) -> Dict[str, str]:
    """Scrape content from Economic Times."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "Economic Times"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1.artTitle")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector(".artText")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            result["content"] = await content_elem.inner_text()
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Try to get date
        date_elem = await page.query_selector(".artDate")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping Economic Times: {str(e)}")
    
    return result

async def scrape_google_news(page) -> Dict[str, str]:
    """Scrape content from Google News."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "Google News"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector("article")
        if not content_elem:
            content_elem = await page.query_selector(".xBbh9")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            result["content"] = await content_elem.inner_text()
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping Google News: {str(e)}")
    
    return result

async def scrape_business_standard(page) -> Dict[str, str]:
    """Scrape content from Business Standard."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "Business Standard"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1.ArticleHeadertop")
        if not headline_elem:
            headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector(".MainStory")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            result["content"] = await content_elem.inner_text()
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Try to get date
        date_elem = await page.query_selector(".storyMeta")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping Business Standard: {str(e)}")
    
    return result

async def scrape_firstpost(page) -> Dict[str, str]:
    """Scrape content from Firstpost."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "Firstpost"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector(".full-cont")
        if not content_elem:
            content_elem = await page.query_selector(".content")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            result["content"] = await content_elem.inner_text()
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Try to get date
        date_elem = await page.query_selector(".author")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping Firstpost: {str(e)}")
    
    return result

async def scrape_bbc(page) -> Dict[str, str]:
    """Scrape content from BBC."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "BBC"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector("[data-component='text-block']")
        if not content_elem:
            content_elem = await page.query_selector(".story-body__inner")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            paragraphs = await content_elem.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Try to get date
        date_elem = await page.query_selector("time")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.get_attribute("datetime")
            if not date_text:
                date_text = await date_elem.inner_text()
            result["date"] = date_text
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping BBC: {str(e)}")
    
    return result

async def scrape_world_bank(page) -> Dict[str, str]:
    """Scrape content from World Bank."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "World Bank"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector(".content")
        if not content_elem:
            content_elem = await page.query_selector(".news-content")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            result["content"] = await content_elem.inner_text()
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Try to get date
        date_elem = await page.query_selector(".date-display-single")
        if not date_elem:
            date_elem = await page.query_selector(".date")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping World Bank: {str(e)}")
    
    return result

async def scrape_federal_reserve(page) -> Dict[str, str]:
    """Scrape content from Federal Reserve."""
    result = {
        "headline": "",
        "content": "",
        "date": "",
        "time": "",
        "sentiment": "",
        "summary": "",
        "source": "Federal Reserve"
    }
    
    try:
        # Wait for content to load
        await page.wait_for_timeout(5000)
        
        # Try to get headline
        headline_elem = await page.query_selector("h1")
        if headline_elem:
            result["headline"] = await headline_elem.inner_text()
        
        # Try to get content
        content_elem = await page.query_selector(".content")
        if not content_elem:
            content_elem = await page.query_selector(".news-content")
        if not content_elem:
            # Try to get all paragraphs
            paragraphs = await page.query_selector_all("p")
            content_parts = []
            for p in paragraphs:
                text = await p.inner_text()
                if text.strip():
                    content_parts.append(text)
            result["content"] = "\n".join(content_parts)
        else:
            result["content"] = await content_elem.inner_text()
        
        # Clean the content
        result["content"] = _clean_content(result["content"])
        
        # Try to get date
        date_elem = await page.query_selector(".date")
        if not date_elem:
            date_elem = await page.query_selector(".published")
        if date_elem:
            date_text = await date_elem.inner_text()
            result["date"] = date_text.strip()
        
        # Generate summary
        if result["content"]:
            sentences = result["content"].split('.')[:4]
            result["summary"] = '. '.join(sentences) + '.'
            
        # Sentiment analysis
        result["sentiment"] = _analyze_sentiment(result["content"])
        
    except Exception as e:
        print(f"Error scraping Federal Reserve: {str(e)}")
    
    return result

def _clean_content(text: str) -> str:
    """Clean content by removing common navigation and advertisement elements."""
    if not text:
        return ""
    
    # Split into lines and filter out common unwanted elements
    lines = text.split('\n')
    cleaned_lines = []
    
    # Common patterns to exclude (concise list)
    exclude_patterns = [
        "follow us", "powered by", "invest now", "see the top", "discover the secret",
        "my account", "login", "subscribe", "newsletter", "advertisement", "ad:",
        "©", "all rights reserved", "terms of use", "privacy policy", "cookies",
        "skip to content", "navigation", "menu", "home", "search", "share",
        "facebook", "twitter", "linkedin", "email", "print", "comment", "related articles",
        "sign in", "register", "log in", "forgot password", "create account",
        "latest news", "trending", "popular", "breaking", "more stories",
        "read more", "continue reading", "load more", "show more", "view all",
        "save story", "bookmark", "saved", "bookmarked", "report story",
        "source:", "updated:", "published:", "last updated", "time to read",
        "minute read", "min read", "ago", "just now", "today", "yesterday",
        "data is a real-time snapshot", "delayed", "global business and financial news",
        "stock quotes", "market data", "analysis", "confidential news tip",
        "get this delivered", "products and services", "download the app",
        "get app", "app store", "google play", "available on", "connect with us",
        "official website", "government organization", "secure website", "https",
        "modal window", "dialog window", "escape will cancel", "close window",
        "accessible keys", "toggle", "fullscreen", "mute", "volume", "arrow",
        "tab key", "enter", "return", "activate", "caption", "video", "audio"
    ]
    
    for line in lines:
        line_lower = line.lower().strip()
        # Skip empty lines
        if not line_lower:
            continue
            
        # Skip lines with excluded patterns
        if any(pattern in line_lower for pattern in exclude_patterns):
            continue
            
        # Skip very short lines (likely navigation elements)
        if len(line.strip()) < 15:
            continue
            
        # Skip lines that are mostly numbers or special characters
        if len([c for c in line if c.isalpha()]) < len(line) * 0.5:
            continue
            
        cleaned_lines.append(line.strip())
    
    # Join the cleaned lines and remove excess whitespace
    cleaned_text = '\n'.join(cleaned_lines)
    # Remove excessive newlines
    while '\n\n\n' in cleaned_text:
        cleaned_text = cleaned_text.replace('\n\n\n', '\n\n')
    
    return cleaned_text.strip()

def _analyze_sentiment(text: str) -> str:
    """Simple sentiment analysis."""
    if not text:
        return ""
    
    # Simple keyword-based sentiment analysis
    positive_words = ["good", "great", "excellent", "positive", "increase", "rise", "growth", "success", "benefit", "improve", "gain", "boost", "upbeat", "promising", "strong"]
    negative_words = ["bad", "terrible", "negative", "decrease", "fall", "decline", "failure", "harm", "worse", "loss", "drop", "crisis", "concern", "weak", "slump"]
    
    positive_count = sum(1 for word in positive_words if word in text.lower())
    negative_count = sum(1 for word in negative_words if word in text.lower())
    
    if positive_count > negative_count:
        return "positive"
    elif negative_count > positive_count:
        return "negative"
    else:
        return "neutral"