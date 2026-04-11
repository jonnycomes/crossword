# Crossword

A crossword puzzle generator and player. Enter a theme, and the app uses Google's Vertex AI (Gemini) to generate themed words and clues, then assembles them into a playable 7×7 crossword grid.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![React](https://img.shields.io/badge/React-18-61dafb)
![Vertex AI](https://img.shields.io/badge/Vertex%20AI-Gemini%202.5-orange)

## How It Works

1. **Theme → Words & Clues** — Vertex AI generates a collection of words with crossword-style clues relating to the theme
2. **Grid Algorithm** — A greedy placement engine builds a 7×7 grid, scoring candidates on fill ratio, word count, direction balance, and intersections
3. **Play** — Interactive grid with keyboard navigation, clue highlighting, and answer checking

## Quick Start

```bash
# Backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Frontend
cd frontend && npm install && cd ..

# Run both servers
chmod +x start.sh
./start.sh          # production (Vertex AI)
./start.sh --dev    # dev mode (mock words, no API calls)
```

The app runs at **http://localhost:5173**.

## Project Structure

```
api/
  main.py              # FastAPI server — POST /generate
core/
  ai.py                # Vertex AI word/clue generation
  mock_ai.py           # Hardcoded word pool for dev mode
  crossword_build.py   # Orchestrator — selects AI module, wires to grid
  grid_generator.py    # Grid placement algorithm + quality scoring
frontend/
  src/
    App.tsx             # Game state, keyboard handlers, play logic
    components/         # Header, ThemeInput, CrosswordGrid, ClueList, Controls
    services/api.ts     # API client
    types/index.ts      # PlacedWord, CrosswordData interfaces
start.sh               # Launches backend + frontend
```

## Controls

| Key / Action | Effect |
|---|---|
| Click cell | Select cell (click again to toggle direction) |
| Type a letter | Fill cell and advance cursor |
| Backspace | Clear cell or step back |
| Arrow keys | Navigate grid |
| Tab | Jump to next word |
| Space | Toggle typing direction (Across ↔ Down) |
| Click clue | Jump to that word |

## GCP Setup

The app expects a Google Cloud project with Vertex AI enabled:

- **Project:** configured in `core/ai.py`
- **Model:** Gemini 2.5 Flash Lite
- **Auth:** Application Default Credentials (`gcloud auth application-default login`)

Set `DEV_MODE=1` (or use `./start.sh --dev`) to skip Vertex AI entirely and use a built-in mock word pool.

## Tech Stack

- **Backend:** Python 3.13, FastAPI, Uvicorn
- **Frontend:** React 18, TypeScript, Vite
- **AI:** Google Vertex AI (Gemini 2.5 Flash Lite)
- **Fonts:** Playfair Display + Lora (newspaper theme)
