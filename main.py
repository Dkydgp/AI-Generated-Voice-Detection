import os
import base64
import uuid
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import detector

load_dotenv()

app = FastAPI(title="AI Voice Detection API")

API_KEY = os.getenv("API_KEY")

class VoiceDetectionRequest(BaseModel):
    language: str
    audioFormat: str
    audioBase64: str

@app.post("/api/voice-detection")
async def voice_detection(
    request: VoiceDetectionRequest,
    x_api_key: str = Header(None)
):
    # API Key Validation
    if x_api_key != API_KEY:
        return JSONResponse(
            status_code=401,
            content={"status": "error", "message": "Invalid API key or malformed request"}
        )

    # Multi-language validation
    supported_languages = ["Tamil", "English", "Hindi", "Malayalam", "Telugu"]
    if request.language not in supported_languages:
         return JSONResponse(
            status_code=400,
            content={"status": "error", "message": f"Unsupported language. Supported: {supported_languages}"}
        )

    # Format validation
    if request.audioFormat.lower() != "mp3":
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": "Only MP3 format is supported"}
        )

    try:
        # Clean up Base64 string (remove potential Data URL prefix and whitespace)
        b64_str = request.audioBase64.strip()
        if "," in b64_str:
            b64_str = b64_str.split(",")[-1]
        
        # Add padding if missing
        missing_padding = len(b64_str) % 4
        if missing_padding:
            b64_str += "=" * (4 - missing_padding)

        # Decode Base64
        try:
            audio_data = base64.b64decode(b64_str)
        except Exception:
            return JSONResponse(
                status_code=400,
                content={"status": "error", "message": "The provided audioBase64 is not a valid Base64 string. Please ensure you are pasting the encoded text, not a command."}
            )
        
        # Save temporarily to a file for analysis (or process in memory)
        temp_filename = f"temp_{uuid.uuid4()}.mp3"
        with open(temp_filename, "wb") as f:
            f.write(audio_data)

        # Run detection
        result = detector.analyze_voice(temp_filename, request.language)
        
        # Clean up
        if os.path.exists(temp_filename):
            os.remove(temp_filename)

        return {
            "status": "success",
            "language": request.language,
            "classification": result["classification"],
            "confidenceScore": result["confidenceScore"],
            "explanation": result["explanation"]
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": str(e)}
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
