import requests
import json

# Test addresses (example addresses)
test_data = {
    "person1_address": "0x57631Cf3266B84fa91e54e41516961d9DfE63100",
    "person2_address": "0x10676787c11211e03EB5a93AddaA1c10F16762F9",
    "person1_percentage": 60,
    "cryptocurrency": "ETH"
}

print("Testing connection to Flask server...")
print("-" * 50)

try:
    # Test the submit-split endpoint
    print("Testing POST /api/submit-split...")
    response = requests.post("http://localhost:5000/api/submit-split", 
                            json=test_data,
                            headers={'Content-Type': 'application/json'})
    
    if response.status_code == 200:
        result = response.json()
        print("[SUCCESS] Proposal created")
        print(f"  Message: {result['message']}")
        print(f"  Review link: {result['review_link']}")
    else:
        print(f"[ERROR] Status code: {response.status_code}")
        print(f"  Response: {response.text}")
    
    print("-" * 50)
    
    # Test getting the proposal
    print("Testing GET /api/get-proposal...")
    response = requests.get("http://localhost:5000/api/get-proposal")
    
    if response.status_code == 200:
        proposal = response.json()
        print("[SUCCESS] Proposal retrieved")
        print(f"  Split: {proposal['person1_percentage']}% / {proposal['person2_percentage']}%")
        print(f"  Status: {proposal['status']}")
    else:
        print(f"[ERROR] Status code: {response.status_code}")
        
except requests.exceptions.ConnectionError:
    print("[ERROR] Cannot connect to Flask server. Make sure it's running on http://localhost:5000")
except Exception as e:
    print(f"[ERROR] {e}")

print("-" * 50)
print("Test complete!")