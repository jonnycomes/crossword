import json
import random

import vertexai
from vertexai.generative_models import GenerativeModel

# -----------------------------------------------------------------
# Vertex AI setup — initialized once at module load.
# -----------------------------------------------------------------
vertexai.init(project="crossword-493016", location="us-central1")
_model = GenerativeModel("gemini-2.5-flash-lite")

# -----------------------------------------------------------------
# In-memory cache: theme (lowercased) -> list of word/clue dicts.
# Avoids duplicate Vertex AI calls for the same theme within a
# single server session.
# -----------------------------------------------------------------
_cache: dict[str, list[dict]] = {}

_PROMPT_TEMPLATE = """\
Generate exactly {num_words} words based on the theme "{theme}" for use \
in a crossword puzzle.

Rules for the words:
- Each word must be a single word (no spaces or hyphens).
- Every word must be unique — do not repeat the same word with different clues.
- Words must be between 3 and 7 letters long.
- Include a good mix of 3, 4, 5, 6, and 7 letter words.
- All words must be clearly based on the theme.
- Each word needs a short, concise crossword-style clue (under 60 characters).
- Each clue should be in the context of the theme, not just a definition of the word.
- The clues need to be specific enough to be solvable. 
- There should not be multiple equally good answers for any clue.

Return ONLY a JSON array with no other text, where each element is an \
object with "word" and "clue" keys. Example:
[
  {{"word": "TIGER", "clue": "Striped big cat"}},
  {{"word": "OWL", "clue": "Nocturnal bird of prey"}}
]
"""


def generate_words_and_clues(theme: str, num_words: int = 50) -> list[dict]:
    """
    Call Vertex AI (Gemini) to generate crossword words + clues for a theme.
    Results are cached in memory so repeated requests for the same theme
    reuse the earlier response.
    """
    key = theme.strip().lower()

    if key in _cache:
        # Return a shuffled copy so each grid attempt gets variety.
        result = list(_cache[key])
        random.shuffle(result)
        return result

    prompt = _PROMPT_TEMPLATE.format(theme=theme.strip(), num_words=num_words)
    response = _model.generate_content(prompt)

    raw = response.text.strip()
    # Strip markdown code fences if the model wraps the JSON.
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]            # drop opening ```json
        raw = raw.rsplit("```", 1)[0].strip()  # drop closing ```

    words: list[dict] = json.loads(raw)

    # Normalize: uppercase words, trim clues, remove duplicates.
    seen: set[str] = set()
    cleaned: list[dict] = []
    for entry in words:
        word = entry.get("word", "").strip().upper()
        clue = entry.get("clue", "").strip()
        if word.isalpha() and 3 <= len(word) <= 7 and clue and word not in seen:
            seen.add(word)
            cleaned.append({"word": word, "clue": clue})

    _cache[key] = cleaned

    result = list(cleaned)
    random.shuffle(result)
    return result