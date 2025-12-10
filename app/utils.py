import re
try:
    from textblob import TextBlob
except ImportError:
    # Fallback if textblob is not available
    class TextBlob:
        def __init__(self, text):
            self.text = text
            self.sentiment = type('Sentiment', (), {'polarity': 0})()

        @staticmethod
        def download_corpora():
            pass

def clean_content(content):
    """
    Clean content by removing ads, navigation, and other unwanted elements
    
    Args:
        content (str): Raw content to clean
        
    Returns:
        str: Cleaned content
    """
    if not content:
        return ""
    
    # Remove extra whitespace and newlines
    content = re.sub(r'\n+', ' ', content)
    content = re.sub(r'\s+', ' ', content)
    
    # Remove common ad phrases
    ad_phrases = [
        r'advertisement',
        r'sponsored content',
        r'click here',
        r'subscribe now',
        r'read more',
        r'follow us',
        r'share this',
        r'newsletter',
        r'sign up',
        r'download app',
        r'cookies policy',
        r'privacy policy',
        r'terms of service',
        r'all rights reserved',
        r'© \d{4}',
        r'log in',
        r'sign in',
        r'create account',
        r'related articles',
        r'you may also like',
        r'popular stories',
        r'featured story'
    ]
    
    for phrase in ad_phrases:
        content = re.sub(phrase, '', content, flags=re.IGNORECASE)
    
    # Remove URLs
    content = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', content)
    
    # Remove excessive repeated characters
    content = re.sub(r'(.)\1{10,}', r'\1\1\1\1\1', content)
    
    # Remove common navigation/footer text
    nav_patterns = [
        r'home\s*[\|\/]\s*about\s*[\|\/]\s*contact',
        r'powered by\s*\w+',
        r'©\s*\d{4}\s*.*?\s*all rights reserved',
        r'this website uses cookies'
    ]
    
    for pattern in nav_patterns:
        content = re.sub(pattern, '', content, flags=re.IGNORECASE)
    
    return content.strip()

def generate_summary(content, sentences=4):
    """
    Generate a summary of the content
    
    Args:
        content (str): Content to summarize
        sentences (int): Number of sentences in summary
        
    Returns:
        str: Generated summary
    """
    if not content:
        return ""
    
    # Simple approach: Take the first few sentences
    # In a production environment, you might want to use a more sophisticated summarization algorithm
    content_sentences = re.split(r'[.!?]+', content)
    content_sentences = [sentence.strip() for sentence in content_sentences if sentence.strip()]
    
    # Take the first 3-4 sentences as summary
    summary_sentences = content_sentences[:sentences]
    return '. '.join(summary_sentences) + '.' if summary_sentences else ""

def analyze_sentiment(content):
    """
    Analyze sentiment of the content
    
    Args:
        content (str): Content to analyze
        
    Returns:
        str: Sentiment ('positive', 'negative', or 'neutral')
    """
    if not content:
        return ""
    
    try:
        blob = TextBlob(content)
        polarity = blob.sentiment.polarity
        
        if polarity > 0.1:
            return "positive"
        elif polarity < -0.1:
            return "negative"
        else:
            return "neutral"
    except:
        # Return empty string if sentiment analysis fails
        return ""

def is_financial_content(content):
    """
    Check if content is financial/market related using enhanced keyword scoring
    
    Args:
        content (str): Content to check
        
    Returns:
        bool: True if content is financial, False otherwise
    """
    if not content:
        return False
    
    # Convert to lowercase for matching
    content_lower = content.lower()
    
    # Special case: Company/stock profile pages
    # These pages may not have many financial keywords but are still financial content
    profile_indicators = [
        'company profile',
        'stock profile',
        'share price',
        'market capitalization',
        'financial performance',
        'corporate information',
        'business overview',
        'company information',
        'stock information',
        'equity',
        'ticker',
        'bse:',  # Bombay Stock Exchange
        'nse:',  # National Stock Exchange of India
        'stock code',
        'isin code',
        'sector:',
        'industry:'
    ]
    
    # Check if this is a company/stock profile page
    profile_matches = sum(1 for indicator in profile_indicators if indicator in content_lower)
    if profile_matches >= 2:
        # For profile pages, we have less strict requirements
        return len(content) >= 100
    
    # Financial keyword clusters with weights
    financial_clusters = {
        'stocks_indices_equities': {
            'keywords': [
                'stock', 'market', 'shares', 'equity', 'investment', 'trading', 'portfolio',
                'nyse', 'nasdaq', 'dow jones', 's&p', 'ftse', 'nikkei', 'hang seng',
                'bull market', 'bear market', 'ipo', 'dividend', 'share price', 'stock price',
                'earnings per share', 'market cap', 'volume', 'bid', 'ask', 'spread'
            ],
            'weight': 1.5
        },
        'interest_rates_inflation': {
            'keywords': [
                'interest rate', 'inflation', 'cpi', 'pmi', 'gdp', 'fed funds rate',
                'monetary policy', 'quantitative easing', 'yield curve', 'basis points',
                'repo rate', 'reverse repo', 'liquidity'
            ],
            'weight': 1.3
        },
        'central_banks': {
            'keywords': [
                'federal reserve', 'fed', 'rbi', 'ecb', 'boe', 'boc', 'boa', 'snb',
                'central bank', 'reserve bank', 'bank of japan', 'boj', 'bundesbank'
            ],
            'weight': 1.4
        },
        'commodities_currency': {
            'keywords': [
                'commodities', 'oil', 'gold', 'silver', 'copper', 'natural gas',
                'forex', 'currency', 'exchange rate', 'dollar', 'euro', 'yen', 'pound',
                'bond', 'treasury', 'yield', 'carry trade', 'forex market'
            ],
            'weight': 1.2
        },
        'corporate_earnings': {
            'keywords': [
                'earnings', 'revenue', 'profit', 'loss', 'eps', 'quarterly results',
                'annual report', 'earnings call', 'guidance', 'outlook',
                'merger', 'acquisition', 'takeover', 'buyout', 'company', 'limited', 'ltd',
                'ceo', 'cfo', 'chairman', 'board of directors'
            ],
            'weight': 1.3
        },
        'macroeconomic_data': {
            'keywords': [
                'economic growth', 'recession', 'unemployment', 'job market',
                'consumer spending', 'retail sales', 'manufacturing', 'services',
                'trade deficit', 'balance of payments', 'fiscal policy', 'budget deficit',
                'current account', 'capital flows', 'foreign investment'
            ],
            'weight': 1.2
        },
        'financial_markets': {
            'keywords': [
                'wall street', 'financial district', 'trading floor', 'market maker',
                'brokerage', 'investment bank', 'hedge fund', 'private equity',
                'mutual fund', 'etf', 'index fund', 'robo advisor'
            ],
            'weight': 1.1
        }
    }
    
    # Calculate cluster scores
    total_score = 0
    clusters_matched = 0
    
    for cluster_name, cluster_data in financial_clusters.items():
        keywords = cluster_data['keywords']
        weight = cluster_data['weight']
        
        cluster_matches = 0
        for keyword in keywords:
            # Use word boundaries to avoid partial matches
            if re.search(r'\b' + re.escape(keyword) + r'\b', content_lower):
                cluster_matches += 1
        
        if cluster_matches > 0:
            clusters_matched += 1
            # Apply weight to cluster score
            cluster_score = cluster_matches * weight
            total_score += cluster_score
    
    # Validation rules:
    # 1. Must have at least 2 clusters with matches
    # 2. Total score must be at least 3
    # 3. Content must be substantial (at least 200 characters)
    is_financial = (
        clusters_matched >= 2 and 
        total_score >= 3 and 
        len(content) >= 200
    )
    
    return is_financial