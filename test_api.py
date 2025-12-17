import requests

API_URL = "http://127.0.0.1:8000"

print("Testing /get-question endpoint...")
print("\nTest 1: Variables, Easy")
response = requests.post(
    f"{API_URL}/get-question",
    json={"concept": "Variables", "difficulty": "Easy"}
)
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")

print("\n\nTest 2: Loops, Easy")
response = requests.post(
    f"{API_URL}/get-question",
    json={"concept": "Loops", "difficulty": "Easy"}
)
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")

print("\n\nTest 3: Nonexistent combo (should 404)")
response = requests.post(
    f"{API_URL}/get-question",
    json={"concept": "Variables", "difficulty": "Hard"}
)
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
