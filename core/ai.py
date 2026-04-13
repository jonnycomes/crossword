import json
import random

from google import genai
from google.genai import types

# -----------------------------------------------------------------
# Google Gen AI client — initialized once at module load.
# -----------------------------------------------------------------
_client = genai.Client(
    vertexai=True,
    project="crossword-493016",
    location="us-central1",
)

_MODEL = "gemini-2.5-flash-lite"

_GENERATE_CONFIG = types.GenerateContentConfig(
    response_mime_type="application/json",
    temperature=0.6,
    max_output_tokens=4096,
)

# -----------------------------------------------------------------
# In-memory cache: theme (lowercased) -> list of word/clue dicts.
# Avoids duplicate Vertex AI calls for the same theme within a
# single server session.
# -----------------------------------------------------------------
_cache: dict[str, list[dict]] = {}

_PROMPT_TEMPLATE = """\
Generate up to {num_words} words based on the theme "{theme}" for use \
in a crossword puzzle.

Make sure there are no mistakes: a clue that doesn't actually describe the word, a word that doesn't fit the theme, a misspelled word, etc. The quality of the words and clues is more important than quantity, so if you can't come up with enough good ones, it's better to give fewer than {num_words} than to include bad ones.

Rules for the words:
- Each word must be a single word (no spaces or hyphens).
- Every word must be unique — do not repeat the same word with different clues.
- Words must be between 3 and 7 letters long.
- Include a good mix of 3, 4, 5, 6, and 7 letter words.
- All words must be clearly based on the theme -- if applicable, use words from a wikipedia page related to the theme.
- Do not include words that appear in the theme itself (e.g. if the theme is "harry potter", don't include "harry" or "potter" as words).
- Words should vary within the scope of the theme - don't give 30 different types of "flower" for a gardening theme, for example.

Rules for the clues:
- Each word needs a short, concise crossword-style clue (under 60 characters).
- Each clue should be in the context of the theme, not just a definition of the word.
- If using a wikipedia page as a source for the word, make sure the clue is based on the context of that page, not just a dictionary definition of the word.
- The clues need to be specific enough to be solvable. 
- There should not be multiple equally good answers for any clue.
- Do not use fill-in-the-blank style clues (e.g. "A ___ of water").
- A clue for a word must NEVER contain the word itself.

Return ONLY a JSON array with no other text, where each element is an \
object with "word" and "clue" keys. Example:
[
  {{"word": "TIGER", "clue": "Striped big cat"}},
  {{"word": "OWL", "clue": "Nocturnal bird of prey"}}
]
"""

def generate_words_and_clues(theme: str, num_words: int = 100) -> list[dict]:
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
    response = _client.models.generate_content(
        model=_MODEL, contents=prompt, config=_GENERATE_CONFIG,
    )

    raw = response.text.strip()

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