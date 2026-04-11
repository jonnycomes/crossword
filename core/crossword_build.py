import os

from .grid_generator import generate_grid

# DEV_MODE=1 uses the mock word pool instead of calling Vertex AI.
if os.getenv("DEV_MODE", "").strip() in ("1", "true", "yes"):
    from .mock_ai import generate_words_and_clues
else:
    from .ai import generate_words_and_clues


def build(theme: str, grid_height: int, grid_width: int) -> dict:
    """
    End‑to‑end crossword builder:
    1. Generate (or mock) words + clues for the theme.
    2. Place them into a grid.
    3. Return a JSON‑ready dict.
    """
    word_clues = generate_words_and_clues(theme)
    result = generate_grid(word_clues, grid_height, grid_width)
    return result