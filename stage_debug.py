import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(__file__))

from app.scraper import scrape_with_advanced_retry, extract_content_multistage
from bs4 import BeautifulSoup

def stage_debug():
    """Debug each stage of content extraction"""
    url = "https://economictimes.indiatimes.com/tata-motors-passenger-vehicles-ltd/stocks/companyid-12934.cms"
    
    print(f"Debugging content extraction stages for: {url}")
    print("=" * 60)
    
    try:
        # Scrape content with advanced retry mechanism
        html_content = scrape_with_advanced_retry(url)
        
        if not html_content:
            print("Failed to retrieve content")
            return
            
        print(f"HTML content length: {len(html_content)}")
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Test each stage manually
        print("\nTesting manual extraction stages:")
        
        # Stage 1: JSON-LD Article schema
        try:
            json_ld_scripts = soup.find_all('script', type='application/ld+json')
            print(f"Stage 1 - JSON-LD scripts found: {len(json_ld_scripts)}")
            for i, script in enumerate(json_ld_scripts):
                try:
                    import json
                    data = json.loads(script.string)
                    print(f"  Script {i+1}: {type(data)} with keys: {list(data.keys()) if isinstance(data, dict) else 'list'}")
                    if isinstance(data, dict) and 'articleBody' in data:
                        print(f"    Found articleBody: {len(data['articleBody'])} chars")
                    elif isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict) and 'articleBody' in item:
                                print(f"    Found articleBody in list item: {len(item['articleBody'])} chars")
                except Exception as e:
                    print(f"  Script {i+1} parsing error: {e}")
        except Exception as e:
            print(f"Stage 1 error: {e}")
        
        # Stage 2: OpenGraph og:article
        try:
            og_article = soup.find('meta', property='og:article')
            if og_article and og_article.get('content'):
                print(f"Stage 2 - OpenGraph article found: {len(og_article['content'])} chars")
            else:
                print("Stage 2 - No OpenGraph article found")
        except Exception as e:
            print(f"Stage 2 error: {e}")
        
        # Stage 3: Twitter meta data
        try:
            twitter_desc = soup.find('meta', attrs={'name': 'twitter:description'})
            if twitter_desc and twitter_desc.get('content'):
                print(f"Stage 3 - Twitter description found: {len(twitter_desc['content'])} chars")
            else:
                print("Stage 3 - No Twitter description found")
        except Exception as e:
            print(f"Stage 3 error: {e}")
        
        # Stage 4: <article> tag content
        try:
            article = soup.find('article')
            if article:
                paragraphs = article.find_all('p')
                if paragraphs:
                    content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                    print(f"Stage 4 - Article tag found with {len(paragraphs)} paragraphs: {len(content)} chars")
                else:
                    print("Stage 4 - Article tag found but no paragraphs")
            else:
                print("Stage 4 - No article tag found")
        except Exception as e:
            print(f"Stage 4 error: {e}")
        
        # Stage 5: News-specific selectors
        try:
            news_selectors = [
                '.story-body', '.article-text', '.post-body', '.entry-content',
                '.news-content', '.story-content', '.article-body-text'
            ]
            found_any = False
            for selector in news_selectors:
                content_div = soup.select_one(selector)
                if content_div:
                    paragraphs = content_div.find_all('p')
                    if paragraphs:
                        content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                        print(f"Stage 5 - Selector '{selector}' found with {len(paragraphs)} paragraphs: {len(content)} chars")
                        found_any = True
                    else:
                        print(f"Stage 5 - Selector '{selector}' found but no paragraphs")
                        found_any = True
            if not found_any:
                print("Stage 5 - No news-specific selectors found")
        except Exception as e:
            print(f"Stage 5 error: {e}")
        
        # Stage 6: H1 + following paragraph blocks
        try:
            h1 = soup.find('h1')
            if h1:
                content_parts = []
                for sibling in h1.next_siblings:
                    if sibling.name == 'p':
                        content_parts.append(sibling.get_text().strip())
                if content_parts:
                    content = ' '.join(content_parts)
                    print(f"Stage 6 - H1 found with {len(content_parts)} following paragraphs: {len(content)} chars")
                else:
                    print("Stage 6 - H1 found but no following paragraphs")
            else:
                print("Stage 6 - No H1 found")
        except Exception as e:
            print(f"Stage 6 error: {e}")
        
        # Stage 7: All <p> text cleaned and concatenated
        try:
            all_paragraphs = soup.find_all('p')
            if all_paragraphs:
                content = ' '.join([p.get_text().strip() for p in all_paragraphs if p.get_text().strip()])
                print(f"Stage 7 - Found {len(all_paragraphs)} paragraphs total: {len(content)} chars")
            else:
                print("Stage 7 - No paragraphs found")
        except Exception as e:
            print(f"Stage 7 error: {e}")
        
        # Stage 8: Shadow DOM extraction (simplified)
        try:
            shadow_indicators = soup.find_all(attrs={"data-shadow-root": True})
            if shadow_indicators:
                content_parts = []
                for indicator in shadow_indicators:
                    content_parts.append(indicator.get_text().strip())
                if content_parts:
                    content = ' '.join(content_parts)
                    print(f"Stage 8 - Found {len(shadow_indicators)} shadow DOM elements: {len(content)} chars")
                else:
                    print("Stage 8 - Shadow DOM elements found but no content")
            else:
                print("Stage 8 - No shadow DOM elements found")
        except Exception as e:
            print(f"Stage 8 error: {e}")
        
        # Stage 9: JS-rendered DOM snapshot extraction
        try:
            body = soup.find('body')
            if body:
                body_text = body.get_text()
                # Clean up the text
                cleaned_text = ' '.join(body_text.split())
                if len(cleaned_text) > 100:
                    print(f"Stage 9 - Body found: {len(cleaned_text)} chars")
                else:
                    print("Stage 9 - Body found but content too short")
            else:
                print("Stage 9 - No body found")
        except Exception as e:
            print(f"Stage 9 error: {e}")
        
        # Test the actual function
        print("\nTesting extract_content_multistage function:")
        raw_content = extract_content_multistage(soup, html_content)
        print(f"Function returned: {len(raw_content)} chars")
        print(f"Content: {raw_content[:200]}...")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    stage_debug()