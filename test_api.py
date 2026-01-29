import requests
import base64
import json
import sys
import os

def test_voice_detection(file_path, language="English"):
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        return

    url = "http://127.0.0.1:8003/api/voice-detection"
    headers = {
        "x-api-key": "sk_test_123456789",
        "Content-Type": "application/json"
    }
    
    # Read and encode real audio file
    print(f"Reading file: {file_path}")
    print(f"Detected language: {language}")
    with open(file_path, "rb") as f:
        audio_bytes = f.read()
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
    
    payload = {
        "language": language,
        "audioFormat": "mp3",
        "audioBase64": audio_base64
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        print(f"Status Code: {response.status_code}")
        print("Response JSON:")
        print(json.dumps(response.json(), indent=2))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_api.py <path_to_audio_file> [language]")
        print("Examples:")
        print("  python test_api.py \"voice.mp3\" Tamil")
        print("  python test_api.py \"voice.mp3\" Hindi")
    else:
        file_path = sys.argv[1]
        language = sys.argv[2] if len(sys.argv) > 2 else "English"
        test_voice_detection(file_path, language)
