import random
import time
from urllib.parse import urlparse
import undetected_chromedriver as uc
from browserforge.headers import HeaderGenerator
from browserforge.fingerprints import FingerprintGenerator

def get_random_proxy():
    """Returns a random residential proxy (placeholder - replace with actual proxy list)"""
    # In production, integrate with a residential proxy service
    proxies = [
        # Add your residential proxies here
        # Format: "ip:port:username:password" or "ip:port"
    ]
    return random.choice(proxies) if proxies else None

def get_random_user_agent():
    """Returns a random Chrome user agent string"""
    generator = HeaderGenerator()
    headers = generator.generate()
    return headers.get('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

def get_random_fingerprint():
    """Generate a random browser fingerprint"""
    generator = FingerprintGenerator()
    return generator.generate()

def create_stealth_driver():
    """Create an undetected Chrome driver with anti-detection measures"""
    options = uc.ChromeOptions()
    
    # Add anti-detection arguments
    options.add_argument("--no-first-run")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-plugins")
    options.add_argument("--disable-images")
    options.add_argument("--disable-javascript")  # Enable later after page load
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-background-timer-throttling")
    options.add_argument("--disable-renderer-backgrounding")
    options.add_argument("--disable-backgrounding-occluded-windows")
    
    # Create driver
    driver = uc.Chrome(options=options)
    
    # Execute CDP commands to hide automation
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": """
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
        """
    })
    
    driver.execute_cdp_cmd("Network.enable", {})
    
    return driver

def create_stealth_context(browser):
    """Create a Playwright context with anti-detection measures"""
    # Generate random fingerprint
    fingerprint = get_random_fingerprint()
    
    context = browser.new_context(
        user_agent=fingerprint.headers.get('User-Agent', get_random_user_agent()),
        viewport={
            "width": fingerprint.screen.width,
            "height": fingerprint.screen.height
        },
        device_scale_factor=fingerprint.screen.devicePixelRatio,
        is_mobile=False,
        has_touch=False,
        locale="en-US",
        timezone_id="America/New_York"
    )
    
    # Set additional headers
    context.set_extra_http_headers({
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0"
    })
    
    return context

def apply_stealth_to_page(page):
    """Apply stealth measures to a Playwright page"""
    # Common stealth scripts to avoid bot detection
    stealth_scripts = [
        # Hide webdriver property
        """
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
        """,
        # Hide plugins
        """
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5]
        });
        """,
        # Hide languages
        """
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en']
        });
        """,
        # Hide chrome property
        """
        window.chrome = {
            runtime: {}
        };
        """,
        # Hide memory info
        """
        if (!window.memory) {
            Object.defineProperty(navigator, 'deviceMemory', {
                get: () => 8
            });
        }
        """,
        # Hide touch support
        """
        Object.defineProperty(navigator, 'maxTouchPoints', {
            get: () => 0
        });
        """
    ]
    
    # Apply all stealth scripts
    for script in stealth_scripts:
        page.add_init_script(script)

def simulate_human_behavior(page):
    """Simulate human-like behavior to avoid bot detection"""
    # Random mouse movements
    for _ in range(random.randint(5, 10)):
        x = random.randint(100, 1800)
        y = random.randint(100, 800)
        page.mouse.move(x, y)
        time.sleep(random.uniform(0.1, 0.5))
    
    # Random scrolling
    scroll_count = random.randint(3, 7)
    for _ in range(scroll_count):
        scroll_amount = random.randint(300, 1000)
        page.evaluate(f"window.scrollBy(0, {scroll_amount})")
        time.sleep(random.uniform(0.3, 1.2))

def detect_cloudflare_challenge(html_content):
    """Detect if Cloudflare challenge is present"""
    if not html_content:
        return False
    
    # Common Cloudflare challenge indicators
    cf_indicators = [
        'checking your browser',
        'just a moment',
        'cloudflare',
        'challenge-form',
        'cf-browser-verification',
        'checking your browser before accessing',
        'please allow up to 5 seconds',
        'ddos protection by cloudflare',
        'captcha-delivery.com',
        'datadome',
        'blocked',
        'access denied',
        'turnstile',
        'hcaptcha'
    ]
    
    html_lower = html_content.lower()
    
    # Check for multiple indicators
    cf_matches = sum(1 for indicator in cf_indicators if indicator in html_lower)
    
    # Strong indicators
    strong_indicators = ['captcha-delivery.com', 'datadome', 'challenge-form', 'turnstile', 'hcaptcha']
    strong_matches = sum(1 for indicator in strong_indicators if indicator in html_lower)
    
    return cf_matches >= 3 or strong_matches >= 1

def solve_captcha_2captcha(api_key, site_key, url):
    """Solve captcha using 2Captcha service"""
    try:
        from twocaptcha import TwoCaptcha
        solver = TwoCaptcha(api_key)
        
        # Try to solve different types of captchas
        try:
            # Try Turnstile first
            result = solver.turnstile(sitekey=site_key, url=url)
            return result['code']
        except:
            try:
                # Try hCaptcha
                result = solver.hcaptcha(sitekey=site_key, url=url)
                return result['code']
            except:
                # Try reCAPTCHA as fallback
                result = solver.recaptcha(sitekey=site_key, url=url)
                return result['code']
    except Exception as e:
        print(f"Captcha solving failed: {e}")
        return None