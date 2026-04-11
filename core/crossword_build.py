import os

from .grid_generator import generate_grid

# DEV_MODE=1 uses the mock word pool instead of calling Vertex AI.
if os.getenv("DEV_MODE", "").strip() in ("1", "true", "yes"):
    from .mock_ai import generate_words_and_clues
else:
    from .ai import generate_words_and_clues

# Words already placed in a grid for each theme (lowercase key).
_used_words: dict[str, set[str]] = {}

# When available words drops below this, clear the cache and re-call the LLM.
_REFRESH_THRESHOLD = 10


def _available_count(theme: str) -> int:
    """Return how many cached words have NOT been used yet."""
    key = theme.strip().lower()
    used = _used_words.get(key, set())
    # Peek at cached words without triggering an LLM call.
    if os.getenv("DEV_MODE", "").strip() in ("1", "true", "yes"):
        from .mock_ai import _cache
    else:
        from .ai import _cache
    cached = _cache.get(key, [])
    return sum(1 for wc in cached if wc["word"].upper() not in used)


def needs_refresh(theme: str) -> bool:
    """Check whether the next build will require a fresh LLM call."""
    return _available_count(theme) < _REFRESH_THRESHOLD


def _clear_cache(key: str) -> None:
    """Delete the AI cache entry for a theme so the next call hits the LLM."""
    if os.getenv("DEV_MODE", "").strip() in ("1", "true", "yes"):
        from .mock_ai import _cache
    else:
        from .ai import _cache
    _cache.pop(key, None)


def build(theme: str, grid_height: int, grid_width: int) -> dict:
    """
    End-to-end crossword builder:
    1. Generate (or mock) words + clues for the theme.
    2. Filter out words already used in previous grids for this theme.
    3. If too few remain, clear the cache and fetch a fresh batch.
    4. Place them into a grid.
    5. Record newly placed words so the next call won't reuse them.
    6. Return a JSON-ready dict.
    """
    key = theme.strip().lower()
    used = _used_words.setdefault(key, set())

    word_clues = generate_words_and_clues(theme)
    available = [wc for wc in word_clues if wc["word"].upper() not in used]

    if len(available) < _REFRESH_THRESHOLD:
        # Clear the cache and used words, then fetch a fresh batch.
        _clear_cache(key)
        used.clear()
        word_clues = generate_words_and_clues(theme)
        available = list(word_clues)

    result = generate_grid(available, grid_height, grid_width)

    # Record the words that were placed in this grid.
    for pw in result.get("words", []):
        used.add(pw["word"].upper())

    return result