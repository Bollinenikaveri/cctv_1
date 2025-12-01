import requests
import json

url = "http://localhost:8000/api/v1/ai/chat"
payload = {"message": "test"}
headers = {"Content-Type": "application/json"}

# Login first
login_url = "http://localhost:8000/api/v1/auth/login"
login_payload = {"email": "test@example.com", "password": "password123"} # Replace with valid creds if known, or create one
# Actually, I'll create a user first to be sure
import time
unique_email = f"test_chat_{int(time.time())}@example.com"
signup_url = "http://localhost:8000/api/v1/auth/signup"
signup_payload = {"name": "Test User", "email": unique_email, "password": "password123"}

try:
    # Signup (ignore if exists)
    signup_res = requests.post(signup_url, json=signup_payload)
    print(f"Signup Status: {signup_res.status_code}")
    
    # Login
    login_res = requests.post(login_url, json={"email": unique_email, "password": "password123"})
    print(f"Login Status: {login_res.status_code}")
    print(f"Login Response: {login_res.text}")
    
    if login_res.status_code == 200:
        token = login_res.json().get("access_token")
        if token:
            print(f"Token: {token[:10]}...")
            
            # Chat
            headers["Authorization"] = f"Bearer {token}"
            response = requests.post(url, json=payload, headers=headers)
            print(f"Chat Status: {response.status_code}")
            print(f"Chat Response: {response.text}")
        else:
            print("No access token found")
    else:
        print("Login failed")

except Exception as e:
    print(f"Error: {e}")
