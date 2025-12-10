# Financial News Scraper

A FastAPI-based real-time financial news scraper that extracts financial articles from URLs with advanced anti-bot bypass capabilities.

## Features

- Real-time financial news extraction
- Advanced anti-bot evasion techniques
- Multi-method content extraction (JSON-LD, OpenGraph, article tags)
- Financial content validation
- Sentiment analysis
- Content summarization
- Cloudflare challenge detection

## Requirements

- Python 3.7+
- Playwright
- Chromium browser

## Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Install Playwright browsers:
   ```bash
   playwright install chromium
   ```

## Usage

1. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

2. Send a POST request to `/scrape` with a JSON payload:
   ```json
   {
     "url": "https://example.com/financial-news-article"
   }
   ```

3. Receive structured financial news data:
   ```json
   {
     "success": true,
     "blocked": false,
     "headline": "Article Headline",
     "content": "Full article content...",
     "date": "2023-07-27",
     "time": "14:30:00",
     "summary": "Brief summary of the article...",
     "sentiment": "positive",
     "source": "example.com",
     "url": "https://example.com/financial-news-article",
     "error": ""
   }
   ```

## API Endpoints

- `GET /` - Health check endpoint
- `POST /scrape` - Scrape financial news from URL

## Anti-Bot Features

- Rotating user agents
- Canvas and WebGL fingerprint spoofing
- Human-like mouse movement simulation
- Stealth mode (disables automation fingerprints)
- Retry mechanism with new fingerprints
- Cloudflare challenge detection

## Validation

- Financial content scoring system
- Minimum content length requirements (200+ characters)
- Date/time extraction and validation
- Placeholder content detection

## Error Handling

- `success=false, blocked=true` - Blocked by anti-bot protection
- `success=false, blocked=false` - Non-financial content
- `success=false, blocked=false` - Extraction failed