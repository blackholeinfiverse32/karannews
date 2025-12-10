from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    print("Page methods with 'init':")
    print([method for method in dir(page) if 'init' in method.lower()])
    browser.close()