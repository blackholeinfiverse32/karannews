import json
import re
from datetime import datetime, timedelta
from bs4 import BeautifulSoup

def extract_headline(soup, html_content):
    """
    Extract headline using multiple methods
    
    Args:
        soup (BeautifulSoup): Parsed HTML content
        html_content (str): Raw HTML content
        
    Returns:
        str: Extracted headline
    """
    # Method 1: Try JSON-LD
    try:
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_ld_scripts:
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
        pass
    
    # Method 2: Try OpenGraph
    og_title = soup.find('meta', property='og:title')
    if og_title and og_title.get('content'):
        return og_title['content']
    
    # Method 3: Try Twitter
    twitter_title = soup.find('meta', attrs={'name': 'twitter:title'})
    if twitter_title and twitter_title.get('content'):
        return twitter_title['content']
    
    # Method 4: Try H1 tags
    h1_tags = soup.find_all('h1')
    if h1_tags:
        # Return the longest H1 as it's likely the main headline
        headlines = [tag.get_text().strip() for tag in h1_tags if tag.get_text().strip()]
        if headlines:
            return max(headlines, key=len)
    
    # Method 5: Try title tag
    title_tag = soup.find('title')
    if title_tag:
        return title_tag.get_text().strip()
    
    return ""

def extract_date(soup, html_content):
    """
    Extract publication date using multiple methods
    
    Args:
        soup (BeautifulSoup): Parsed HTML content
        html_content (str): Raw HTML content
        
    Returns:
        str: Extracted date in ISO format
    """
    # Method 1: Try JSON-LD
    try:
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_ld_scripts:
            data = json.loads(script.string)
            if isinstance(data, list):
                for item in data:
                    if '@type' in item and item['@type'] in ['NewsArticle', 'Article']:
                        if 'datePublished' in item:
                            return item['datePublished']
            elif isinstance(data, dict):
                if '@type' in data and data['@type'] in ['NewsArticle', 'Article']:
                    if 'datePublished' in data:
                        return data['datePublished']
    except:
        pass
    
    # Method 2: Try common date attributes
    date_selectors = [
        'meta[property="article:published_time"]',
        'meta[name="pubdate"]',
        'meta[name="publish-date"]',
        'meta[property="og:article:published_time"]',
        'time[datetime]',
        '[data-testid="timestamp"]',
        '.published-date',
        '.publish-date',
        '.article-date',
        '.post-date',
        '.entry-date'
    ]
    
    for selector in date_selectors:
        element = soup.select_one(selector)
        if element:
            # Check for datetime attribute first
            if element.get('datetime'):
                return element['datetime']
            # Check for content attribute
            elif element.get('content'):
                return element['content']
            # Check for text content
            elif element.get_text().strip():
                date_text = element.get_text().strip()
                # Try to parse the date
                parsed_date = parse_date_text(date_text)
                if parsed_date:
                    return parsed_date
    
    # Method 3: Search in text for date patterns
    date_patterns = [
        r'(\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2})',
        r'(\d{4}-\d{2}-\d{2})',
        r'([A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4})',
        r'(\d{1,2}/\d{1,2}/\d{4})',
        r'(\d{1,2}-\d{1,2}-\d{4})',
        r'([A-Za-z]{3,9}\s+\d{1,2})'  # Date without year
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, html_content)
        if match:
            date_text = match.group(1)
            parsed_date = parse_date_text(date_text)
            if parsed_date:
                return parsed_date
    
    # Method 4: Try to extract from URL patterns
    try:
        # Common URL patterns with dates
        url_patterns = [
            r'/(\d{4}/\d{2}/\d{2})/',
            r'/(\d{4}-\d{2}-\d{2})/',
            r'/(\d{2}-\d{2}-\d{4})/'
        ]
        
        for pattern in url_patterns:
            match = re.search(pattern, html_content)
            if match:
                date_text = match.group(1)
                parsed_date = parse_date_text(date_text)
                if parsed_date:
                    return parsed_date
    except:
        pass
    
    # Return current date as fallback
    return datetime.now().isoformat()

def parse_date_text(date_text):
    """
    Parse various date formats into ISO format
    
    Args:
        date_text (str): Date text to parse
        
    Returns:
        str: ISO formatted date or None
    """
    if not date_text:
        return None
    
    # Handle relative dates like "Updated 2 hours ago"
    if "hour" in date_text.lower() or "minute" in date_text.lower() or "second" in date_text.lower():
        # Extract number of hours/minutes/seconds
        numbers = re.findall(r'\d+', date_text)
        if numbers:
            num = int(numbers[0])
            if "hour" in date_text.lower():
                return (datetime.now() - timedelta(hours=num)).isoformat()
            elif "minute" in date_text.lower():
                return (datetime.now() - timedelta(minutes=num)).isoformat()
            elif "second" in date_text.lower():
                return (datetime.now() - timedelta(seconds=num)).isoformat()
    
    # Handle "Published: DD MMM YYYY" format
    published_match = re.search(r'Published[:\s]*(.+)', date_text, re.IGNORECASE)
    if published_match:
        date_text = published_match.group(1)
    
    # Handle "Last updated: ..." format
    updated_match = re.search(r'(?:Last\s*)?updated[:\s]*(.+)', date_text, re.IGNORECASE)
    if updated_match:
        date_text = updated_match.group(1)
    
    # Handle "Today" and "Yesterday"
    if "today" in date_text.lower():
        return datetime.now().isoformat()
    elif "yesterday" in date_text.lower():
        return (datetime.now() - timedelta(days=1)).isoformat()
    
    # Common date formats
    formats = [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%d',
        '%B %d, %Y',
        '%b %d, %Y',
        '%m/%d/%Y',
        '%d/%m/%Y',
        '%m-%d-%Y',
        '%d-%m-%Y',
        '%d %B %Y',
        '%d %b %Y',
        '%B %d',
        '%b %d'
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_text, fmt)
            # If no year was provided, use current year
            if '%Y' not in fmt:
                dt = dt.replace(year=datetime.now().year)
            return dt.isoformat()
        except ValueError:
            continue
    
    return None

def extract_content(soup):
    """
    Extract article content using multiple methods
    
    Args:
        soup (BeautifulSoup): Parsed HTML content
        
    Returns:
        str: Extracted content
    """
    # Remove unwanted elements
    for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'advertisement', 'noscript']):
        element.decompose()
    
    # Method 1: Try to find article or main content divs
    content_selectors = [
        'article',
        '[role="main"]',
        '.article-body',
        '.article-content',
        '.post-content',
        '.entry-content',
        '.news-content',
        '.story-content',
        '.content',
        '.main-content',
        '.container',
        '.wrapper',
        '.post-body',
        '.story-body-text'
    ]
    
    for selector in content_selectors:
        content_div = soup.select_one(selector)
        if content_div:
            # Get all paragraph texts
            paragraphs = content_div.find_all('p')
            if paragraphs:
                content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                if content:
                    return content
            # If no paragraphs, try getting text directly
            content_text = content_div.get_text().strip()
            if content_text:
                return content_text
    
    # Method 2: Look for content-rich sections
    all_paragraphs = soup.find_all('p')
    if all_paragraphs:
        content = ' '.join([p.get_text().strip() for p in all_paragraphs if p.get_text().strip()])
        if content:
            return content
    
    # Method 3: Extract all text content as last resort
    all_text = soup.get_text()
    if all_text:
        # Clean up the text
        cleaned_text = ' '.join(all_text.split())
        if cleaned_text:
            return cleaned_text
    
    # Method 4: Extract from body as last resort
    body = soup.find('body')
    if body:
        body_text = body.get_text().strip()
        if body_text:
            return body_text
    
    return ""