from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context()
    print("BrowserContext methods:")
    print([method for method in dir(context) if not method.startswith('_')])
    browser.close()