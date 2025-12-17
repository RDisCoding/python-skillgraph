import requests

API_URL = "http://127.0.0.1:8000"

# Simulate exactly what the frontend does
print("Testing what the frontend sends...")

# Test 1: Exactly as frontend sends it
payload = {"concept": "Variables", "difficulty": "Easy"}
print(f"\nSending: {payload}")

res = requests.post(f"{API_URL}/get-question", json=payload)
print(f"Status: {res.status_code}")
print(f"Response: {res.json()}")

# Test 2: Different concept
payload = {"concept": "Loops", "difficulty": "Easy"}
print(f"\nSending: {payload}")

res = requests.post(f"{API_URL}/get-question", json=payload)
print(f"Status: {res.status_code}")
print(f"Response: {res.json()}")
