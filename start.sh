#!/bin/bash

# Kill anything already on our ports
lsof -ti :8000 | xargs kill -9 2>/dev/null
lsof -ti :5173 | xargs kill -9 2>/dev/null

# Load nvm so npm is available
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"

# Parse args
MODE="prod"
if [[ "$1" == "--dev" || "$1" == "-d" ]]; then
  MODE="dev"
fi

echo ""
if [[ "$MODE" == "dev" ]]; then
  echo "🔧 Starting in DEV mode (mock AI — no Vertex AI calls)"
  export DEV_MODE=1
else
  echo "🚀 Starting in PROD mode (Vertex AI enabled)"
  unset DEV_MODE
fi
echo ""

# Start backend
echo "▸ Starting backend on http://localhost:8000"
cd "$(dirname "$0")"
.venv/bin/python -m uvicorn api.main:app --reload --port 8000 &
BACKEND_PID=$!

# Start frontend
echo "▸ Starting frontend on http://localhost:5173"
cd frontend
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✓ App is running!"
echo "  Frontend: http://localhost:5173"
echo "  Backend:  http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop both servers."
echo ""

# Ctrl+C kills both
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM

# Wait for either to exit
wait
