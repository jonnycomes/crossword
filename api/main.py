from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from core.crossword_build import build

app = FastAPI(title="Crossword Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GRID_HEIGHT = 7
GRID_WIDTH = 7


class GenerateRequest(BaseModel):
    theme: str


@app.post("/generate")
def generate_crossword(request: GenerateRequest):
    result = build(request.theme, GRID_HEIGHT, GRID_WIDTH)
    return result