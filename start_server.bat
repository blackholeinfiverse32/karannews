@echo off
echo Starting Financial News Scraper Server...
echo ======================================
echo Server will be available at http://127.0.0.1:8000
echo Press Ctrl+C to stop the server
echo ======================================
py -3.11 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000