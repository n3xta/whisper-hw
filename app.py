import os
import io
import tempfile
import requests
import whisper
import numpy as np
import soundfile as sf
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Load local Whisper model (use "base" for speed, "medium" or "large" for accuracy)
print("Loading Whisper model...")
whisper_model = whisper.load_model("base")
print("Whisper model loaded!")

# OpenAI client for emotion detection via LLM
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
GIPHY_API_KEY = os.getenv("GIPHY_API_KEY")


def detect_emotion_and_topic(text):
    """Use LLM to detect emotion and extract a meme search query."""
    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": """Analyze the user's sentence. Return a JSON with:
1. "emotion": the primary emotion (e.g., happy, sad, angry, excited, confused, surprised, frustrated, sarcastic, etc.)
2. "meme_query": a short 2-4 word search query that would find a funny/relevant meme or gif reaction to this sentence. Be creative and think about what meme would be a good response.

Return ONLY valid JSON, no markdown."""
                },
                {"role": "user", "content": text}
            ],
            max_tokens=100,
            temperature=0.7
        )
        import json
        result = json.loads(response.choices[0].message.content)
        return result.get("emotion", "neutral"), result.get("meme_query", text)
    except Exception as e:
        print(f"LLM error: {e}")
        return "neutral", text


def search_meme(query):
    """Search for a meme/gif using Giphy API."""
    if not GIPHY_API_KEY:
        return None
    
    url = "https://api.giphy.com/v1/gifs/search"
    params = {
        "q": query,
        "api_key": GIPHY_API_KEY,
        "limit": 1,
        "rating": "pg-13",
    }
    
    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        if data.get("data"):
            result = data["data"][0]
            gif_url = result.get("images", {}).get("original", {}).get("url")
            return gif_url
    except Exception as e:
        print(f"Giphy API error: {e}")
    
    return None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/transcribe", methods=["POST"])
def transcribe():
    if "audio" not in request.files:
        return jsonify({"error": "No audio file"}), 400
    
    audio_file = request.files["audio"]
    
    try:
        # Save to temp file for whisper
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name
            # Read and convert audio
            audio_data = audio_file.read()
            audio_buffer = io.BytesIO(audio_data)
            
            # Try to read with soundfile, convert to wav
            try:
                data, samplerate = sf.read(audio_buffer)
                sf.write(tmp_path, data, samplerate)
            except Exception:
                # If soundfile can't read it, write raw and let whisper handle it
                with open(tmp_path, 'wb') as f:
                    f.write(audio_data)
        
        # Transcribe using local Whisper
        result = whisper_model.transcribe(tmp_path)
        text = result["text"].strip()
        
        # Clean up temp file
        os.unlink(tmp_path)
        
        if not text:
            return jsonify({"error": "No speech detected"}), 400
        
        # Use LLM to detect emotion and get meme query
        emotion, meme_query = detect_emotion_and_topic(text)
        
        # Search for a meme
        meme_url = search_meme(meme_query)
        
        return jsonify({
            "text": text,
            "emotion": emotion,
            "meme_query": meme_query,
            "meme_url": meme_url
        })
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
