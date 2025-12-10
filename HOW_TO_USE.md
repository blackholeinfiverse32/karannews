# Financial News Scraper - How to Use

This is a FastAPI-based financial news scraper that extracts real-time financial/stock/economic news from user-provided URLs.

## Features

- Uses Playwright with Chromium for full JavaScript rendering
- Implements advanced anti-bot evasion techniques
- Extracts only real financial content (no sample/dummy data)
- Returns structured JSON with success/blocked/error flags
- Filters out non-financial content

## Requirements

- Python 3.7+
- Chromium browser (via Playwright)
- Required Python packages (see requirements.txt)

## Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Install Playwright browsers:
   ```bash
   playwright install chromium
   ```

## Running the Service

Start the FastAPI server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Usage

### Endpoint
```
POST /scrape
```

### Request Format
```json
{
  "url": "<financial_news_url>"
}
```

### Response Format
```json
{
  "success": true/false,
  "blocked": true/false,
  "headline": "<real_headline_or_empty>",
  "content": "<real_content_or_empty>",
  "date": "<real_date_or_empty>",
  "time": "<real_time_or_empty>",
  "summary": "<3-4_line_summary_or_empty>",
  "sentiment": "<positive|negative|neutral_or_empty>",
  "source": "<domain_name>",
  "url": "<original_request_url>",
  "error": "<error_message_if_any>"
}
```

### Response Codes

1. **Successful Extraction**:
   - `success`: true
   - `blocked`: false
   - `error`: ""

2. **Anti-bot Blocking**:
   - `success`: false
   - `blocked`: true
   - `error`: "Cloudflare or anti-bot protection"

3. **Non-financial Content**:
   - `success`: false
   - `blocked`: false
   - `error`: "Non-financial content"

4. **Content Validation Failure**:
   - `success`: false
   - `blocked`: false
   - `error`: "Content too short to be valid financial article" or "Headline too short"

## Anti-bot Features

The scraper implements several anti-bot evasion techniques:

- Random realistic Chrome user-agents
- Standard browser headers with compression support
- Cookie acceptance
- Viewport emulation (1920x1080)
- Human-like mouse movements
- Auto-scrolling to trigger lazy loading
- Retry mechanism with fresh browser contexts

## Financial Content Filtering

The scraper only processes content related to:

- Stock markets, indices, equities
- Central bank news (Federal Reserve, ECB, etc.)
- Macro economic data (GDP, inflation, CPI, etc.)
- Forex, currencies, bonds
- Commodities (gold, oil, metals)
- Corporate earnings, M&A, IPO
- World Bank, IMF reports
- Economic policy/regulation

## Error Handling

The scraper handles various error conditions gracefully:

- Invalid URLs
- Network timeouts
- Anti-bot protection (Cloudflare, etc.)
- Non-financial content
- Content validation failures
- Parsing errors

## Testing

To test the scraper:

1. Start the FastAPI server
2. Run one of the test scripts:
   ```bash
   python test_financial_urls.py
   python test_specific_article.py
   ```

Or send a manual request:
```bash
curl -X POST "http://localhost:8000/scrape" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://www.reuters.com/business/"}'
```

## Notes

- The scraper respects robots.txt and rate limits
- For sites with strong anti-bot protection, multiple retries may be needed
- Content validation ensures only substantial financial articles are returned
- All extracted data is real - no sample or fabricated content is ever returned