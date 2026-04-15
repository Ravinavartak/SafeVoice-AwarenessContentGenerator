#!/bin/bash
# start.sh — starts the SafeVoice AI backend

set -e
cd "$(dirname "$0")/backend"

if [ ! -f .env ]; then
  echo "⚠  No .env found. Copying .env.example → .env"
  cp .env.example .env
  echo "❗ Edit backend/.env and add your GROQ_API_KEY, then re-run this script."
  exit 1
fi

if [ ! -d venv ]; then
  echo "📦 Creating virtual environment…"
  python3 -m venv venv
fi

source venv/bin/activate
echo "📦 Installing dependencies…"
pip install -q -r requirements.txt

echo ""
echo "🚀 Starting SafeVoice AI backend on http://localhost:8000"
echo "   Open frontend/index.html in your browser."
echo ""

uvicorn main:app --reload --host 0.0.0.0 --port 8000
