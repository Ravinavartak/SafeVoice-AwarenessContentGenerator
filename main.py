from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import base64, traceback

from ai_generator import (
    fetch_youtube_transcript,
    generate_thread,
    generate_hooks,
    generate_captions,
    generate_poster_content,
)
from poster_engine import create_poster

app = FastAPI(title="SafeVoice AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"status": "running", "service": "SafeVoice AI"}


@app.post("/generate")
def generate(req: dict):
    try:
        text = req.get("text", "").strip()
        yt   = req.get("youtube_url", "").strip()
        type_ = req.get("type")

        # ── YouTube transcript ──────────────────────────────────────
        if yt:
            result = fetch_youtube_transcript(yt)
            if result["ok"]:
                text = result["text"]
            else:
                return {"error": result["error"]}

        if not text:
            return {"error": "No input provided – add text or a valid YouTube URL."}

        # ── Dispatch ────────────────────────────────────────────────
        if type_ == "thread":
            return {"output": generate_thread(text), "type": "thread"}

        if type_ == "hooks":
            return {"output": generate_hooks(text), "type": "hooks"}

        if type_ == "captions":
            return {"output": generate_captions(text), "type": "captions"}

        if type_ == "poster":
            content = generate_poster_content(text)
            path    = create_poster(content)
            with open(path, "rb") as f:
                img_b64 = base64.b64encode(f.read()).decode()
            return {"poster_b64": img_b64, "content": content, "type": "poster"}

        return {"error": f"Unknown type: {type_}"}

    except Exception as e:
        return {"error": str(e), "trace": traceback.format_exc()}
