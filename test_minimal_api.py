"""
Minimal API test to isolate the hash error
"""
import requests
import json

def test_minimal():
    """Test with minimal data"""
    
    test_data = {
        "data": {
            "email": "test@example.com",
            "age": "25",
            "amount": "1250.75"
        }
    }
    
    try:
        response = requests.post("http://localhost:8000/validate", json=test_data, timeout=5)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS!")
            print(f"Keys: {list(result.keys())}")
        else:
            print("FAILED")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_minimal()