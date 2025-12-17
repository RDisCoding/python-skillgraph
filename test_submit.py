import requests

API_URL = "http://127.0.0.1:8000"

# Test the submit endpoint
payload = {
    "user_id": "test_user",
    "question": "Create a variable x equal to 10.",
    "concept": "Variables",
    "code": "x = 10\nprint(x)"
}

print("Testing /submit endpoint...")
print(f"Code:\n{payload['code']}\n")

res = requests.post(f"{API_URL}/submit", json=payload)
print(f"Status: {res.status_code}")
result = res.json()

print(f"\nFull Response:")
import json
print(json.dumps(result, indent=2))

print(f"\nSandbox Output: '{result.get('sandbox_output')}'")
print(f"AI Assessment: {result.get('ai_assessment')}")
