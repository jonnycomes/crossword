import random

# -----------------------------------------------------------------
# Mock word bank — keyed by theme, with a fallback pool.
# Each entry: {"word": ..., "clue": ...}
# This is a temporary hardcoded stand-in for the planned 
# AI‑generated word/clue pairs.
# -----------------------------------------------------------------

_WORD_POOLS: dict[str, list[dict]] = {
    "animals": [
        {"word": "APE", "clue": "Primate without a tail"},
        {"word": "BAT", "clue": "Flying mammal active at night"},
        {"word": "EEL", "clue": "Snake-like fish"},
        {"word": "OWL", "clue": "Nocturnal bird of prey"},
        {"word": "YAK", "clue": "Hairy Himalayan ox"},
        {"word": "BEAR", "clue": "Large forest mammal"},
        {"word": "CRAB", "clue": "Sideways-walking crustacean"},
        {"word": "DEER", "clue": "Antlered woodland animal"},
        {"word": "FROG", "clue": "Amphibian that ribbits"},
        {"word": "GOAT", "clue": "Mountain-climbing farm animal"},
        {"word": "HAWK", "clue": "Keen-eyed bird of prey"},
        {"word": "LION", "clue": "King of the jungle"},
        {"word": "MOLE", "clue": "Burrowing garden mammal"},
        {"word": "NEWT", "clue": "Small aquatic salamander"},
        {"word": "TOAD", "clue": "Warty amphibian"},
        {"word": "WOLF", "clue": "Pack-hunting canine"},
        {"word": "WORM", "clue": "Legless soil creature"},
        {"word": "TIGER", "clue": "Striped big cat"},
        {"word": "EAGLE", "clue": "Bird of prey with sharp talons"},
        {"word": "WHALE", "clue": "Largest mammal in the ocean"},
        {"word": "COBRA", "clue": "Venomous hooded snake"},
        {"word": "HORSE", "clue": "Animal ridden by cowboys"},
        {"word": "MOUSE", "clue": "Small rodent found in houses"},
        {"word": "CRANE", "clue": "Tall wading bird"},
        {"word": "BISON", "clue": "North American buffalo"},
        {"word": "SHARK", "clue": "Ocean predator with rows of teeth"},
        {"word": "FINCH", "clue": "Small seed-eating songbird"},
        {"word": "OTTER", "clue": "Playful river mammal"},
        {"word": "RAVEN", "clue": "Large black bird"},
        {"word": "LLAMA", "clue": "South American pack animal"},
        {"word": "GECKO", "clue": "Small wall-climbing lizard"},
        {"word": "SNAIL", "clue": "Slow creature with a shell"},
        {"word": "PARROT", "clue": "Colourful talking bird"},
        {"word": "DONKEY", "clue": "Stubborn farm equine"},
        {"word": "BADGER", "clue": "Striped burrowing mammal"},
        {"word": "JAGUAR", "clue": "Spotted jungle cat"},
        {"word": "SALMON", "clue": "Fish that swims upstream to spawn"},
        {"word": "CONDOR", "clue": "Large Andean vulture"},
        {"word": "MANTIS", "clue": "Praying insect predator"},
        {"word": "OSPREY", "clue": "Fish-catching raptor"},
    ],
    "space": [
        {"word": "SUN", "clue": "Our nearest star"},
        {"word": "ION", "clue": "Charged particle in solar wind"},
        {"word": "ARC", "clue": "Curved path through the sky"},
        {"word": "MARS", "clue": "The Red Planet"},
        {"word": "MOON", "clue": "Earth's natural satellite"},
        {"word": "VOID", "clue": "Empty region of space"},
        {"word": "RING", "clue": "Saturn's famous feature"},
        {"word": "NOVA", "clue": "Sudden stellar explosion"},
        {"word": "DUST", "clue": "Cosmic particles between stars"},
        {"word": "CORE", "clue": "Centre of a planet or star"},
        {"word": "AXIS", "clue": "Line a planet spins around"},
        {"word": "COMET", "clue": "Icy body with a glowing tail"},
        {"word": "ORBIT", "clue": "Path around a planet"},
        {"word": "SOLAR", "clue": "Relating to the sun"},
        {"word": "LUNAR", "clue": "Relating to the moon"},
        {"word": "STARS", "clue": "Twinkling lights in the night sky"},
        {"word": "VENUS", "clue": "Second planet from the sun"},
        {"word": "EARTH", "clue": "Our home planet"},
        {"word": "PLUTO", "clue": "Dwarf planet beyond Neptune"},
        {"word": "ROVER", "clue": "Vehicle that explores Mars"},
        {"word": "PROBE", "clue": "Spacecraft sent to collect data"},
        {"word": "FLARE", "clue": "Sudden burst of solar energy"},
        {"word": "TITAN", "clue": "Largest moon of Saturn"},
        {"word": "GAMMA", "clue": "High-energy radiation type"},
        {"word": "NEBULA", "clue": "Cloud of gas in space"},
        {"word": "QUASAR", "clue": "Extremely luminous galactic core"},
        {"word": "PULSAR", "clue": "Rapidly spinning neutron star"},
        {"word": "GALAXY", "clue": "Vast system of billions of stars"},
        {"word": "METEOR", "clue": "Shooting star streak"},
        {"word": "CORONA", "clue": "Sun's outer atmosphere"},
    ],
}

_DEFAULT_POOL: list[dict] = [
    {"word": "ART", "clue": "Creative expression"},
    {"word": "CUP", "clue": "Vessel for drinking"},
    {"word": "FOG", "clue": "Thick low-lying mist"},
    {"word": "GEM", "clue": "Precious stone"},
    {"word": "INK", "clue": "Liquid for writing"},
    {"word": "JAM", "clue": "Fruit preserve for toast"},
    {"word": "OAK", "clue": "Strong hardwood tree"},
    {"word": "BOLT", "clue": "Lightning flash or metal fastener"},
    {"word": "CAVE", "clue": "Natural underground chamber"},
    {"word": "DRUM", "clue": "Percussion instrument"},
    {"word": "FLAG", "clue": "National banner"},
    {"word": "GLOW", "clue": "Soft steady light"},
    {"word": "HIKE", "clue": "Long walk in nature"},
    {"word": "KITE", "clue": "Toy that flies on a string"},
    {"word": "LAMP", "clue": "Device that gives light"},
    {"word": "MAZE", "clue": "Complex network of paths"},
    {"word": "NEST", "clue": "Bird's home"},
    {"word": "ROPE", "clue": "Thick twisted cord"},
    {"word": "BRAIN", "clue": "Organ responsible for thought"},
    {"word": "CLOUD", "clue": "White mass floating in the sky"},
    {"word": "FLAME", "clue": "Visible part of fire"},
    {"word": "GRAPE", "clue": "Small round fruit used in wine"},
    {"word": "JUICE", "clue": "Liquid squeezed from fruit"},
    {"word": "KNOTS", "clue": "Tied loops in a rope"},
    {"word": "LEMON", "clue": "Sour yellow citrus fruit"},
    {"word": "PAINT", "clue": "Coloured liquid for walls"},
    {"word": "STORM", "clue": "Severe weather event"},
    {"word": "TOWER", "clue": "Tall narrow building"},
    {"word": "ZEBRA", "clue": "Black and white striped animal"},
    {"word": "RIVER", "clue": "Large natural stream of water"},
    {"word": "PIANO", "clue": "Keyboard musical instrument"},
    {"word": "GLOBE", "clue": "Spherical model of the Earth"},
    {"word": "NOVEL", "clue": "Long work of fiction"},
    {"word": "CHESS", "clue": "Strategy board game with kings"},
    {"word": "OCEAN", "clue": "Vast body of salt water"},
    {"word": "BRIDGE", "clue": "Structure spanning a river"},
    {"word": "CANDLE", "clue": "Wax stick with a wick"},
    {"word": "FOREST", "clue": "Large area covered in trees"},
    {"word": "GARDEN", "clue": "Plot for growing flowers"},
    {"word": "BREEZE", "clue": "Gentle wind"},
]


def generate_words_and_clues(theme: str, num_words: int = 50) -> list[dict]:
    """
    Return a list of {"word": ..., "clue": ...} dicts.
    """
    # For now, just return a random selection from the appropriate pool.
    pool = _WORD_POOLS.get(theme.lower(), _DEFAULT_POOL)
    selected = random.sample(pool, min(num_words, len(pool)))
    random.shuffle(selected)
    return selected