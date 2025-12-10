import sys
import subprocess
import importlib

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print(f"❌ Python 3.7+ required. Current version: {version.major}.{version.minor}")
        return False
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    return True

def check_package_installed(package_name, import_name=None):
    """Check if a package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        importlib.import_module(import_name)
        print(f"✅ {package_name} is installed")
        return True
    except ImportError as e:
        print(f"❌ {package_name} is NOT installed: {e}")
        return False

def check_playwright_browsers():
    """Check if Playwright browsers are installed"""
    try:
        result = subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], 
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("✅ Playwright Chromium browser is installed")
            return True
        else:
            print("❌ Playwright Chromium browser is NOT installed")
            return False
    except Exception as e:
        print(f"❌ Error checking Playwright browsers: {e}")
        return False

def main():
    """Verify all installation requirements"""
    print("Financial News Scraper - Installation Verification")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    print()
    
    # Check required packages
    required_packages = [
        ("fastapi", None),
        ("uvicorn", None),
        ("playwright", None),
        ("beautifulsoup4", "bs4"),
        ("textblob", None),
        ("pydantic", None),
        ("python-multipart", "multipart"),
        ("requests", None),
        ("undetected-chromedriver", "undetected_chromedriver"),
        ("playwright-stealth", "playwright_stealth"),  # Updated import name
        ("browserforge", None),
        ("2captcha-python", "twocaptcha")
    ]
    
    all_packages_installed = True
    for package_name, import_name in required_packages:
        if not check_package_installed(package_name, import_name):
            all_packages_installed = False
    
    print()
    
    # Check Playwright browsers
    if not check_playwright_browsers():
        all_packages_installed = False
    
    print()
    
    if all_packages_installed:
        print("🎉 All dependencies are installed correctly!")
        print("You can now start the server with: uvicorn app.main:app --reload")
        return True
    else:
        print("⚠️  Some dependencies are missing. Please install them using:")
        print("   pip install -r requirements.txt")
        print("   playwright install chromium")
        return False

if __name__ == "__main__":
    main()