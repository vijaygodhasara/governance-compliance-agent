"""
Test API endpoints
"""
import requests
import json

def test_api():
    """Test the validation API"""
    
    base_url = "http://localhost:8000"
    
    print("Testing API Endpoints")
    print("=" * 30)
    
    # Test validation endpoint
    test_data = {
        "data": {
            "email": "test@example.com",
            "age": "25",
            "amount": "1250.75"
        }
    }
    
    try:
        print("Testing /validate endpoint...")
        response = requests.post(f"{base_url}/validate", json=test_data, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print(f"SUCCESS: {response.status_code}")
            print(f"Passed: {result.get('passed')}")
            print(f"Domain: {result.get('domain')}")
            print(f"Levels: {len(result.get('levels', []))}")
            
            # Show level results
            for level in result.get('levels', []):
                status = "PASS" if level['passed'] else "FAIL"
                print(f"  Level {level['level']}: {level['name']} - {status}")
        else:
            print(f"FAILED: {response.status_code}")
            print(f"Response: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("Connection failed - is the server running?")
        print("Start server with: python server.py")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api()