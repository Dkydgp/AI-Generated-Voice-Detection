import librosa
import numpy as np
import os
import json
from google import genai
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = None
if GEMINI_API_KEY:
    client = genai.Client(api_key=GEMINI_API_KEY)
else:
    client = None

def analyze_voice_heuristics(y, sr):
    """
    Fallback heuristic analysis using librosa.
    """
    # 1. Spectral Centroid
    spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
    centroid_var = np.var(spectral_centroids)
    
    # 2. Spectral Flatness
    flatness = librosa.feature.spectral_flatness(y=y)[0]
    avg_flatness = np.mean(flatness)
    
    # 3. Fundamental Frequency (F0) Analysis
    f0, voiced_flag, voiced_probs = librosa.pyin(y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C7'))
    valid_f0 = f0[~np.isnan(f0)]
    
    pitch_variability = 0
    if len(valid_f0) > 0:
        pitch_variability = np.std(valid_f0)
    
    ai_score = 0
    if pitch_variability < 15: ai_score += 0.4
    elif pitch_variability < 25: ai_score += 0.2
    if avg_flatness < 0.01: ai_score += 0.3
    if centroid_var < 500000: ai_score += 0.2
    
    ai_score = min(ai_score, 0.95)
    
    if ai_score > 0.5:
        return "AI_GENERATED", round(float(ai_score), 2), "Heuristic: Detected unusual pitch consistency and high spectral purity."
    else:
        return "HUMAN", round(float(1.0 - ai_score), 2), "Heuristic: Natural vocal variations detected."

def analyze_voice(file_path, language):
    """
    Analyzes an audio file using Gemini 1.5 Flash (primary) and heuristics (fallback).
    """
    try:
        # Try Gemini first if client is available
        if client:
            prompt = (
                f"Analyze this audio recording in {language}. "
                "Determine if the voice is AI-GENERATED or HUMAN. "
                "Look for synthetic artifacts, unnatural prosody, or vocoder patterns. "
                "Respond in JSON format with exactly three fields: "
                "'classification' (either 'AI_GENERATED' or 'HUMAN'), "
                "'confidenceScore' (0.0 to 1.0), and "
                "'explanation' (a short reason)."
            )
            
            # Read file bytes
            with open(file_path, "rb") as f:
                audio_bytes = f.read()
            
            # Create content with bytes
            from google.genai import types
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=[
                    prompt,
                    types.Part.from_bytes(data=audio_bytes, mime_type="audio/mp3")
                ]
            )
            
            # Parse response
            res_text = response.text.strip()
            # simple extraction
            if "```json" in res_text:
                res_text = res_text.split("```json")[1].split("```")[0].strip()
            elif "{" in res_text:
                res_text = res_text[res_text.find("{"):res_text.rfind("}")+1]
            
            result = json.loads(res_text)
            return {
                "classification": result.get("classification", "HUMAN"),
                "confidenceScore": float(result.get("confidenceScore", 0.5)),
                "explanation": result.get("explanation", "Gemini analysis performed.")
            }

    except Exception as e:
        print(f"Gemini analysis failed: {e}. Falling back to heuristics.")

    # Fallback to heuristics
    try:
        y, sr = librosa.load(file_path, sr=None)
        classification, confidence, explanation = analyze_voice_heuristics(y, sr)
        return {
            "classification": classification,
            "confidenceScore": confidence,
            "explanation": explanation
        }
    except Exception as e:
        return {
            "classification": "HUMAN",
            "confidenceScore": 0.5,
            "explanation": f"Error during analysis: {str(e)}"
        }
