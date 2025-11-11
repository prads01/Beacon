import requests
import json

# Simulating what the frontend should send
url = "http://localhost:8000/api/auth/github/callback"
payload = {"code": "fake_test_code_123"}

print(f"Testing: POST {url}")
print(f"Payload: {json.dumps(payload, indent=2)}")

response = requests.post(
    url,
    json=payload,
    headers={"Content-Type": "application/json"}
)

print(f"\nStatus Code: {response.status_code}")
print(f"Response: {response.text}")
