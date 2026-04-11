import random

# -----------------------------------------------------------------
# Mock word pool — used in dev mode to avoid Vertex AI calls.
#   Launch with:  DEV_MODE=1 .venv/bin/python -m uvicorn api.main:app --reload
# -----------------------------------------------------------------

_MOCK_POOL: list[dict] = [
    {"word": "APE", "clue": "Primate without a tail"},
    {"word": "BAT", "clue": "Flying mammal active at night"},
    {"word": "OWL", "clue": "Nocturnal bird of prey"},
    {"word": "YAK", "clue": "Hairy Himalayan ox"},
    {"word": "EEL", "clue": "Snake-like fish"},
    {"word": "ART", "clue": "Creative expression"},
    {"word": "INK", "clue": "Liquid for writing"},
    {"word": "FOG", "clue": "Thick low-lying mist"},
    {"word": "BEAR", "clue": "Large forest mammal"},
    {"word": "CRAB", "clue": "Sideways-walking crustacean"},
    {"word": "DEER", "clue": "Antlered woodland animal"},
    {"word": "FROG", "clue": "Amphibian that ribbits"},
    {"word": "GOAT", "clue": "Mountain-climbing farm animal"},
    {"word": "HAWK", "clue": "Keen-eyed bird of prey"},
    {"word": "LION", "clue": "King of the jungle"},
    {"word": "MOLE", "clue": "Burrowing garden mammal"},
    {"word": "BOLT", "clue": "Lightning flash or metal fastener"},
    {"word": "DRUM", "clue": "Percussion instrument"},
    {"word": "FLAG", "clue": "National banner"},
    {"word": "HIKE", "clue": "Long walk in nature"},
    {"word": "KITE", "clue": "Toy that flies on a string"},
    {"word": "LAMP", "clue": "Device that gives light"},
    {"word": "MAZE", "clue": "Complex network of paths"},
    {"word": "TIGER", "clue": "Striped big cat"},
    {"word": "EAGLE", "clue": "Bird of prey with sharp talons"},
    {"word": "WHALE", "clue": "Largest mammal in the ocean"},
    {"word": "COBRA", "clue": "Venomous hooded snake"},
    {"word": "HORSE", "clue": "Animal ridden by cowboys"},
    {"word": "CRANE", "clue": "Tall wading bird"},
    {"word": "BRAIN", "clue": "Organ responsible for thought"},
    {"word": "CLOUD", "clue": "White mass floating in the sky"},
    {"word": "FLAME", "clue": "Visible part of fire"},
    {"word": "GRAPE", "clue": "Small round fruit used in wine"},
    {"word": "LEMON", "clue": "Sour yellow citrus fruit"},
    {"word": "STORM", "clue": "Severe weather event"},
    {"word": "TOWER", "clue": "Tall narrow building"},
    {"word": "RIVER", "clue": "Large natural stream of water"},
    {"word": "PIANO", "clue": "Keyboard musical instrument"},
    {"word": "BRIDGE", "clue": "Structure spanning a river"},
    {"word": "CANDLE", "clue": "Wax stick with a wick"},
    {"word": "FOREST", "clue": "Large area covered in trees"},
    {"word": "GARDEN", "clue": "Plot for growing flowers"},
    {"word": "BREEZE", "clue": "Gentle wind"},
    {"word": "SALMON", "clue": "Fish that swims upstream to spawn"},
    {"word": "PARROT", "clue": "Colourful talking bird"},
]

_cache: dict[str, list[dict]] = {}


def generate_words_and_clues(theme: str, num_words: int = 50) -> list[dict]:
    """Return mock words for dev/testing — no AI calls."""
    key = theme.strip().lower()

    if key in _cache:
        result = list(_cache[key])
        random.shuffle(result)
        return result

    selected = random.sample(_MOCK_POOL, min(num_words, len(_MOCK_POOL)))
    random.shuffle(selected)
    _cache[key] = selected
    return list(selected)
