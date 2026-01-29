import requests
import os
import time

# The URL of your deployed API
# You can set this env var in Render, or it defaults to your known URL
URL = os.getenv("TARGET_URL", "https://ai-generated-voice-detection-rcvd.onrender.com/docs")

def ping_server():
    print(f"Pinging {URL} to keep it alive...")
    try:
        response = requests.get(URL)
        print(f"Status Code: {response.status_code}")
    except Exception as e:
        print(f"Ping failed: {e}")

if __name__ == "__main__":
    ping_server()
