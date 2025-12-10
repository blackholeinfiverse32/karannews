import requests
import json

def verify_implementation():
    """Verify that our financial news scraper implementation meets all requirements"""
    
    # Test the FastAPI endpoint
    url = "http://127.0.0.1:8000/scrape"
    
    # Test with a general business URL (should fail as non-specific article)
    test_payload = {
        "url": "https://www.reuters.com/business/"
    }
    
    print("🔍 Verifying Financial News Scraper Implementation")
    print("=" * 50)
    
    try:
        print(f"Sending request to: {url}")
        print(f"Payload: {test_payload}")
        
        response = requests.post(url, json=test_payload, timeout=30)
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\nResponse:")
            print(json.dumps(result, indent=2))
            
            # Verify response structure
            required_fields = [
                "success", "blocked", "headline", "content", "date", 
                "time", "summary", "sentiment", "source", "url", "error"
            ]
            
            print("\n📋 Verification Results:")
            print("-" * 30)
            
            # Check all required fields are present
            missing_fields = [field for field in required_fields if field not in result]
            if missing_fields:
                print(f"❌ Missing fields: {missing_fields}")
            else:
                print("✅ All required fields present")
            
            # Check success flag behavior
            if isinstance(result.get("success"), bool):
                print("✅ Success flag is boolean")
            else:
                print("❌ Success flag is not boolean")
                
            # Check blocked flag behavior
            if isinstance(result.get("blocked"), bool):
                print("✅ Blocked flag is boolean")
            else:
                print("❌ Blocked flag is not boolean")
                
            # Check error handling
            if result.get("success") == False:
                if result.get("error"):
                    print("✅ Error handling works correctly")
                else:
                    print("❌ Error field should not be empty when success=false")
            else:
                if result.get("error") == "":
                    print("✅ No error when success=true")
                else:
                    print("❌ Error field should be empty when success=true")
                    
            # Check that no sample data is returned
            if result.get("success") == False and result.get("content") == "":
                print("✅ No sample data returned for failed requests")
            elif result.get("success") == True:
                # For successful requests, check content validity
                if len(result.get("content", "")) >= 200:
                    print("✅ Content meets minimum length requirement")
                else:
                    print("❌ Content too short")
                    
                if len(result.get("headline", "")) >= 5:
                    print("✅ Headline meets minimum length requirement")
                else:
                    print("❌ Headline too short")
            
            print("\n🎉 Verification Complete!")
            
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Request failed: {str(e)}")

if __name__ == "__main__":
    verify_implementation()