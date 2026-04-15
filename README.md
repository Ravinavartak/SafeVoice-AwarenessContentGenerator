# SafeVoice AI

Transform any text or YouTube video into viral **Twitter threads**, **hooks**, **Instagram captions**, or stunning **awareness posters** — powered by Groq (LLaMA 3.3).

---

## Quick Start

### 1. Clone & enter the project
```bash
cd safevoice
```

### 2. Set up the backend

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` → `.env` and add your Groq key:
```
GROQ_API_KEY=your_key_here
```
Get a free key at https://console.groq.com

### 3. Start the backend

```bash
uvicorn main:app --reload --port 8000
```

### 4. Open the frontend

Just open `frontend/index.html` in your browser — no build step needed.

Or serve it with Python:
```bash
cd frontend
python -m http.server 3000
# then visit http://localhost:3000
```

---

## Features

| Feature | Description |
|---|---|
| 🧵 Thread | 7-tweet viral Twitter/X thread with hooks + CTA |
| 🪝 Hooks | 10 pattern-interrupt viral hooks |
| 📸 Captions | 3 Instagram captions with hashtags |
| 🎨 Poster | 1080×1080 awareness poster with mood-based gradient |
| ▶️ YouTube | Auto-fetches transcript from any YouTube URL |
| 🛡 Safety | Harmful/biased text is auto-reframed before generation |

---

## Architecture

```
frontend/index.html    → React SPA (no build step, CDN React)
backend/main.py        → FastAPI REST API
backend/ai_generator.py → Groq LLM + YouTube transcript
backend/poster_engine.py → Pillow image generation
```

---

## Poster Moods

The AI auto-picks a colour mood based on content:

| Mood | Palette |
|---|---|
| dark | Deep purple/magenta gradient |
| vibrant | Orange/red gradient |
| monochrome | Pure black/white |
| warm | Amber/brown tones |
| neon | Cyan/violet on near-black |

---

## YouTube Notes

- Works with any public video that has auto-generated or manual captions
- Private, age-restricted, or caption-disabled videos will return a clear error
- Transcripts > 8 000 chars are trimmed to fit the LLM context window

---

## Troubleshooting

**CORS error in browser?** Make sure the backend is running on `http://localhost:8000`.

**YouTube transcript fails?** The video likely has captions disabled. Try a different video.

**Poster fonts look different on Windows?** Install DejaVu fonts or Liberation fonts for best results. The engine falls back gracefully.
