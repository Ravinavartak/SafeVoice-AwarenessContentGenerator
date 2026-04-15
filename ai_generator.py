import os, re
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL    = "llama-3.3-70b-versatile"   # upgraded model for better quality


# ── Helpers ──────────────────────────────────────────────────────────────────

def groq_call(system_prompt: str, user_prompt: str, temperature: float = 0.75) -> str:
    """Single Groq API call with system + user messages."""
    api_key = os.getenv("GROQ_API_KEY", "")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set in your .env file.")

    res = requests.post(
        GROQ_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt},
            ],
            "temperature": temperature,
        },
        timeout=60,
    )
    res.raise_for_status()
    return res.json()["choices"][0]["message"]["content"].strip()


def awareness_transform(text: str) -> str:
    """
    If the text contains harmful or biased language, transform it into an
    awareness-oriented message before generation.  Neutral text is passed through.
    """
    system = (
        "You are a content safety assistant. "
        "Your job is to reframe any harmful, discriminatory, or biased text into "
        "a constructive awareness message that educates, promotes equality, and "
        "highlights impact without repeating harmful language. "
        "If the input is already neutral or positive, return it unchanged."
    )
    user = (
        f"Original text:\n{text}\n\n"
        "Return ONLY the reframed awareness message, nothing else."
    )
    return groq_call(system, user, temperature=0.4)


# ── YouTube ───────────────────────────────────────────────────────────────────

def fetch_youtube_transcript(url: str) -> dict:
    """
    Returns {"ok": True, "text": "..."} or {"ok": False, "error": "..."}.
    Tries multiple strategies so it actually works.
    """
    try:
        from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
    except ImportError:
        return {"ok": False, "error": "youtube_transcript_api is not installed. Run: pip install youtube-transcript-api"}

    # Extract video ID
    match = re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([\w-]{11})", url)
    if not match:
        return {"ok": False, "error": "Could not parse a YouTube video ID from that URL."}

    video_id = match.group(1)

    try:
        api = YouTubeTranscriptApi()

        # Try English first, then any available language
        try:
            transcript_list = api.fetch(video_id, languages=["en", "en-US", "en-GB"])
        except Exception:
            # Fall back to any transcript
            available = api.list(video_id)
            transcript_obj = next(iter(available))
            transcript_list = transcript_obj.fetch()

        text = " ".join(item.text for item in transcript_list).strip()

        if not text:
            return {"ok": False, "error": "Transcript is empty for this video."}

        # Truncate very long transcripts to ~8 000 chars to stay within LLM context
        if len(text) > 8000:
            text = text[:8000] + "…"

        return {"ok": True, "text": text}

    except TranscriptsDisabled:
        return {"ok": False, "error": "Transcripts are disabled for this video."}
    except NoTranscriptFound:
        return {"ok": False, "error": "No transcript found for this video (it may have no captions)."}
    except Exception as e:
        return {"ok": False, "error": f"YouTube transcript error: {str(e)}"}


# ── Thread ────────────────────────────────────────────────────────────────────

THREAD_SYSTEM = """You are a viral social-media strategist.
Write compelling Twitter/X threads that educate, provoke thought, and drive engagement.
Rules:
- Exactly 7 tweets numbered 1/ through 7/
- Tweet 1 must be a jaw-dropping hook (no hashtags here)
- Tweets 2-6 deliver insight, data, or story beats
- Tweet 7 is a powerful CTA or call to reflection
- Each tweet ≤ 280 characters
- Use line breaks for readability
- Add 2-3 relevant hashtags only in tweet 7
Output ONLY the tweets, nothing else."""


def generate_thread(text: str) -> str:
    safe = awareness_transform(text)
    return groq_call(THREAD_SYSTEM, f"Topic:\n{safe}")


# ── Hooks ─────────────────────────────────────────────────────────────────────

HOOKS_SYSTEM = """You are a top-tier copywriter specialising in viral social media hooks.
Generate 10 hooks for the given topic.
Format: numbered list 1. … 10.
Each hook must:
- Be ≤ 15 words
- Start with a pattern-interrupt (number, question, bold claim, or "Nobody talks about")
- Be immediately shareable
Output ONLY the numbered hooks."""


def generate_hooks(text: str) -> str:
    safe = awareness_transform(text)
    return groq_call(HOOKS_SYSTEM, f"Topic:\n{safe}")


# ── Captions ──────────────────────────────────────────────────────────────────

CAPTIONS_SYSTEM = """You are an Instagram growth expert.
Create 3 Instagram captions for the given topic.
For each caption:
- A captivating opening line (no emoji)
- 3-5 sentences of value / story
- Emotional close
- A line break then 5-8 relevant hashtags
Label them: CAPTION 1:, CAPTION 2:, CAPTION 3:
Output ONLY the captions."""


def generate_captions(text: str) -> str:
    safe = awareness_transform(text)
    return groq_call(CAPTIONS_SYSTEM, f"Topic:\n{safe}")


# ── Poster ────────────────────────────────────────────────────────────────────

POSTER_SYSTEM = """You are a creative director generating impactful poster copy.
Output EXACTLY this format (no extra text):
TITLE: <6 words max, punchy headline>
TAGLINE: <one sentence, 12 words max>
MESSAGE: <two sentences of context, 25 words max>
IMPACT: <one stat or striking fact, ≤ 15 words>
CTA: <action phrase, 5 words max>
COLOR_MOOD: <one word: dark / vibrant / monochrome / warm / neon>"""


def generate_poster_content(text: str) -> dict:
    safe   = awareness_transform(text)
    output = groq_call(POSTER_SYSTEM, f"Topic:\n{safe}", temperature=0.6)

    def extract(label: str) -> str:
        m = re.search(label + r":\s*(.*?)(?=\n[A-Z_]+:|$)", output, re.S)
        return m.group(1).strip() if m else ""

    return {
        "title":      extract("TITLE")      or "Awareness Matters",
        "tagline":    extract("TAGLINE")    or "",
        "message":    extract("MESSAGE")    or text[:120],
        "impact":     extract("IMPACT")     or "This affects real lives.",
        "cta":        extract("CTA")        or "Take Action Now",
        "color_mood": extract("COLOR_MOOD") or "dark",
    }
