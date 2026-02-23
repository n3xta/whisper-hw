# Speech to Meme

A minimalistic web app that auto-detects your speech, analyzes emotions via LLM, and responds with relevant memes.

## Setup

1. **Install FFmpeg** (required by Whisper):
   - Download from https://ffmpeg.org/download.html
   - Or use: `winget install ffmpeg` on Windows

2. Create a `.env` file with your API keys:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   GIPHY_API_KEY=your_giphy_api_key_here
   ```

3. Get your API keys:
   - **OpenAI API Key**: https://platform.openai.com/api-keys (for GPT emotion detection)
   - **Giphy API Key**: https://developers.giphy.com/ (free, create an app)

4. Activate the virtual environment:
   ```
   # Windows
   .\venv\Scripts\Activate.ps1
   
   # Linux/Mac
   source venv/bin/activate
   ```

5. Run the app:
   ```
   python app.py
   ```

6. Open http://localhost:5000 in your browser

## How it works

1. The app auto-detects when you start speaking
2. When you stop (1.5s silence), it processes your speech
3. Local Whisper model transcribes your speech
4. GPT-5-mini analyzes emotion and generates a meme search query
5. A relevant meme/gif from Tenor is displayed

## Requirements

- Python 3.8+
- FFmpeg installed on system
- Microphone access in browser
- OpenAI API key (for GPT emotion detection)
- Giphy API key (free)
