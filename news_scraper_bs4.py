import requests
from bs4 import BeautifulSoup
import json
import time
import random
from datetime import datetime
from typing import Dict, List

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
    "Cache-Control": "no-cache",
    "Pragma": "no-cache"
}

def scrape_news(url: str) -> Dict[str, str]:
    """Scrape news from the given URL using requests and BeautifulSoup."""
    # Set up session with random user agent
    session = requests.Session()
    session.headers.update({
        "User-Agent": random.choice(USER_AGENTS),
        **HEADERS
    })
    
    try:
        # Add a small delay to be respectful to servers and mimic human behavior
        time.sleep(random.uniform(2, 5))
        
        # Send GET request with timeout
        response = session.get(url, timeout=30)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract content based on the website
        result = _extract_content(soup, url)
        result["url"] = url
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"Network error scraping {url}: {str(e)}")
        return _empty_result(url)
    except Exception as e:
        print(f"Error scraping {url}: {str(e)}")
        return _empty_result(url)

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

def _extract_content(soup, url: str) -> Dict[str, str]:
    """Extract content based on the website."""
    # Initialize result
    result = _empty_result(url)
    
    # Extract based on website
    if "moneycontrol.com" in url:
        result = _extract_moneycontrol(soup)
    elif "livemint.com" in url:
        result = _extract_livemint(soup)
    elif "cnbc.com" in url:
        result = _extract_cnbc(soup)
    elif "economictimes.indiatimes.com" in url:
        result = _extract_economic_times(soup)
    elif "news.google.com" in url:
        result = _extract_google_news(soup)
    elif "business-standard.com" in url:
        result = _extract_business_standard(soup)
    elif "firstpost.com" in url:
        result = _extract_firstpost(soup)
    elif "bbc.com" in url:
        result = _extract_bbc(soup)
    elif "worldbank.org" in url:
        result = _extract_world_bank(soup)
    elif "federalreserve.gov" in url:
        result = _extract_federal_reserve(soup)
    else:
        # Generic extraction
        result = _extract_generic(soup)
    
    return result

def _extract_moneycontrol(soup):
    """Extract content from MoneyControl."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1", class_="article_title")
        if not headline_elem:
            headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content
        content_elem = soup.find("div", class_="arti-flow")
        if not content_elem:
            content_elem = soup.find("div", class_="content_wrapper")
        if content_elem:
            # Get all paragraph text
            paragraphs = content_elem.find_all("p")
            content_parts = [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)]
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = soup.find("div", class_="arttidate")
        if not date_elem:
            date_elem = soup.find("div", class_="date")
        if date_elem:
            result["date"] = date_elem.get_text(strip=True)
        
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

def _extract_livemint(soup):
    """Extract content from LiveMint."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1", class_="headline")
        if not headline_elem:
            headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content
        content_elem = soup.find("div", class_="contentSec")
        if not content_elem:
            content_elem = soup.find("div", class_="content")
        if content_elem:
            # Get all paragraph text
            paragraphs = content_elem.find_all("p")
            content_parts = [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)]
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = soup.find("div", class_="publishOn")
        if not date_elem:
            date_elem = soup.find("div", class_="date")
        if date_elem:
            result["date"] = date_elem.get_text(strip=True)
        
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

def _extract_cnbc(soup):
    """Extract content from CNBC."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1", class_="ArticleHeader-headline")
        if not headline_elem:
            headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content
        content_elem = soup.find("div", class_="ArticleBody-articleBody")
        if not content_elem:
            content_elem = soup.find("div", class_="content")
        if content_elem:
            # Get all paragraph text
            paragraphs = content_elem.find_all("p")
            content_parts = [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)]
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = soup.find("time", class_="ArticleHeader-time")
        if not date_elem:
            date_elem = soup.find("time")
        if date_elem:
            result["date"] = date_elem.get_text(strip=True)
        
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

def _extract_economic_times(soup):
    """Extract content from Economic Times."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1", class_="artTitle")
        if not headline_elem:
            headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content
        content_elem = soup.find("div", class_="artText")
        if not content_elem:
            content_elem = soup.find("div", class_="content")
        if content_elem:
            # Get all paragraph text
            paragraphs = content_elem.find_all("p")
            content_parts = [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)]
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = soup.find("div", class_="artDate")
        if not date_elem:
            date_elem = soup.find("div", class_="date")
        if date_elem:
            result["date"] = date_elem.get_text(strip=True)
        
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

def _extract_google_news(soup):
    """Extract content from Google News."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content (Google News aggregates, so content may be limited)
        content_elem = soup.find("article")
        if content_elem:
            # Get all paragraph text
            paragraphs = content_elem.find_all("p")
            content_parts = [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)]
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

def _extract_business_standard(soup):
    """Extract content from Business Standard."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1", class_="ArticleHeadertop")
        if not headline_elem:
            headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content
        content_elem = soup.find("div", class_="MainStory")
        if not content_elem:
            content_elem = soup.find("div", class_="content")
        if content_elem:
            # Get all paragraph text
            paragraphs = content_elem.find_all("p")
            content_parts = [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)]
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = soup.find("div", class_="storyMeta")
        if not date_elem:
            date_elem = soup.find("div", class_="date")
        if date_elem:
            result["date"] = date_elem.get_text(strip=True)
        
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

def _extract_firstpost(soup):
    """Extract content from Firstpost."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content
        content_elem = soup.find("div", class_="full-cont")
        if not content_elem:
            content_elem = soup.find("div", class_="content")
        if content_elem:
            # Get all paragraph text
            paragraphs = content_elem.find_all("p")
            content_parts = [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)]
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = soup.find("div", class_="author")
        if not date_elem:
            date_elem = soup.find("div", class_="date")
        if date_elem:
            result["date"] = date_elem.get_text(strip=True)
        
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

def _extract_bbc(soup):
    """Extract content from BBC."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content - BBC has complex structure, try multiple approaches
        content_parts = []
        
        # Try to get all paragraphs from the page
        paragraphs = soup.find_all("p")
        for p in paragraphs:
            text = p.get_text(strip=True)
            # Filter out very short paragraphs and common navigation/footer text
            if len(text) > 20 and not any(skip in text.lower() for skip in [
                "©", "all rights reserved", "terms of use", "privacy policy", 
                "cookie", "sign in", "register", "subscribe", "newsletter",
                "share", "facebook", "twitter", "linkedin"]):
                content_parts.append(text)
        
        if content_parts:
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = soup.find("time")
        if not date_elem:
            date_elem = soup.find("div", class_="date")
        if date_elem:
            # Try to get datetime attribute first
            date_text = date_elem.get("datetime")
            if not date_text:
                date_text = date_elem.get_text(strip=True)
            result["date"] = date_text
        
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

def _extract_world_bank(soup):
    """Extract content from World Bank."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content - try multiple approaches
        content_parts = []
        
        # Look for common content containers
        content_containers = soup.find_all(["div", "section"], class_=["content", "news-content", "body", "main-content"])
        if not content_containers:
            # If no specific containers found, get all paragraphs
            content_containers = [soup]
            
        for container in content_containers:
            paragraphs = container.find_all("p")
            for p in paragraphs:
                text = p.get_text(strip=True)
                # Filter out very short paragraphs and common navigation/footer text
                if len(text) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text)
        
        if content_parts:
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = soup.find("div", class_=["date-display-single", "date", "published"])
        if not date_elem:
            # Try time elements
            date_elem = soup.find("time")
        if date_elem:
            result["date"] = date_elem.get_text(strip=True)
        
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

def _extract_federal_reserve(soup):
    """Extract content from Federal Reserve."""
    result = _empty_result("")
    
    try:
        # Extract headline
        headline_elem = soup.find("h1")
        if headline_elem:
            result["headline"] = headline_elem.get_text(strip=True)
        
        # Extract content - try multiple approaches
        content_parts = []
        
        # Look for common content containers
        content_containers = soup.find_all(["div", "section"], class_=["content", "news-content", "body", "main-content"])
        if not content_containers:
            # If no specific containers found, get all paragraphs
            content_containers = [soup]
            
        for container in content_containers:
            paragraphs = container.find_all("p")
            for p in paragraphs:
                text = p.get_text(strip=True)
                # Filter out very short paragraphs and common navigation/footer text
                if len(text) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin"]):
                    content_parts.append(text)
        
        if content_parts:
            result["content"] = "\n".join(content_parts)
        
        # Extract date and time
        date_elem = soup.find("div", class_=["date", "published", "date-display-single"])
        if not date_elem:
            # Try time elements
            date_elem = soup.find("time")
        if date_elem:
            result["date"] = date_elem.get_text(strip=True)
        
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

def _extract_generic(soup):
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
        # Extract headline (try common selectors)
        headline_selectors = ["h1", "h2", ".headline", ".title", ".article-title"]
        for selector in headline_selectors:
            if selector.startswith('.'):
                headline_elem = soup.find(class_=selector[1:])
            else:
                headline_elem = soup.find(selector)
            if headline_elem:
                result["headline"] = headline_elem.get_text(strip=True)
                break
        
        # Extract content - try multiple approaches
        content_parts = []
        
        # Look for common content containers
        content_containers = soup.find_all(["div", "article", "section"], 
                                          class_=["content", "article-body", "post-content", 
                                                  "story-content", "entry-content", "main-content"])
        if not content_containers:
            # If no specific containers found, get all paragraphs
            content_containers = [soup]
            
        for container in content_containers:
            paragraphs = container.find_all("p")
            for p in paragraphs:
                text = p.get_text(strip=True)
                # Filter out very short paragraphs and common navigation/footer text
                if len(text) > 20 and not any(skip in text.lower() for skip in [
                    "©", "all rights reserved", "terms of use", "privacy policy", 
                    "cookie", "sign in", "register", "subscribe", "newsletter",
                    "share", "facebook", "twitter", "linkedin", "follow us", 
                    "advertisement", "related", "comments", "read more"]):
                    content_parts.append(text)
        
        if content_parts:
            result["content"] = "\n".join(content_parts)
        
        # Extract date (try common selectors)
        date_selectors = [
            ("div", "date"), ("div", "published"), ("div", "timestamp"),
            ("time", None), (None, "date"), (None, "published"), (None, "timestamp")
        ]
        for tag, class_name in date_selectors:
            if class_name:
                if tag:
                    date_elem = soup.find(tag, class_=class_name)
                else:
                    date_elem = soup.find(class_=class_name)
            else:
                date_elem = soup.find(tag)
                
            if date_elem:
                # Try to get datetime attribute first
                date_text = date_elem.get("datetime")
                if not date_text:
                    date_text = date_elem.get_text(strip=True)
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

def main():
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
    
    # Scrape all URLs
    results = []
    for url in urls:
        print(f"Scraping {url}...")
        result = scrape_news(url)
        results.append(result)
    
    # Save results to a JSON file
    output_filename = "scraped_news.json"
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*50}")
    print("REAL-TIME NEWS SCRAPING RESULTS")
    print(f"{'='*50}")
    print(f"Data has been saved to {output_filename}")
    print(f"{'='*50}")
    
    # Also display a brief summary
    successful_scrapes = sum(1 for r in results if r["headline"] or r["content"])
    print(f"Successfully scraped {successful_scrapes} out of {len(urls)} URLs")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()