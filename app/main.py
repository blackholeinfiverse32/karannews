from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from .scraper import scrape_financial_news
import asyncio
import traceback
import sys
import os

# Add the current directory to Python path to ensure imports work correctly
sys.path.append(os.path.dirname(__file__))

app = FastAPI(
    title="Financial News Scraper API",
    description="Production-grade financial news scraper with advanced anti-bot evasion",
    version="2.0.0"
)

class URLRequest(BaseModel):
    url: str

class FinancialNewsResponse(BaseModel):
    success: bool
    blocked: bool
    headline: str
    content: str
    date: str
    time: str
    summary: str
    sentiment: str
    source: str
    url: str
    error: str

@app.get("/")
async def root():
    return {"message": "Financial News Scraper API is running"}

@app.post("/scrape", response_model=FinancialNewsResponse)
async def scrape_news(request: URLRequest):
    """
    Scrape financial news from the provided URL with advanced anti-bot evasion
    
    Args:
        request (URLRequest): Contains the URL to scrape
        
    Returns:
        FinancialNewsResponse: Complete financial news data
    """
    try:
        # Run the scraper in a separate thread to avoid blocking
        # Use a custom event loop policy for Windows compatibility
        if sys.platform == 'win32':
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, scrape_financial_news, request.url)
        
        # Validate that result is present
        if not result:
            raise HTTPException(status_code=500, detail="Scraping returned no results")
            
        return FinancialNewsResponse(**result)
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Log the full traceback for debugging
        error_details = f"Scraping failed: {str(e)}\nTraceback: {traceback.format_exc()}"
        print(error_details)  # Print to console for debugging
        raise HTTPException(status_code=500, detail=error_details)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)