import requests
import json

print("Testing GitHub OAuth callback endpoint...")

url = "http://localhost:8000/api/auth/github/callback"
data = {"code": "test_fake_code_12345"}

print(f"Sending POST request to {url}")
print(f"Payload: {json.dumps(data)}")

try:
    response = requests.post(url, json=data)
    print(f"\nResponse Status: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Body: {response.text}")
except Exception as e:
    print(f"Error: {e}")
