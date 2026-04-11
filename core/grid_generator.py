"""
Crossword grid generator.

Takes a list of {"word": ..., "clue": ...} dicts and places as many as
possible into a grid of the requested size, favoring intersections.

Returns a dict ready to be serialized as JSON:
{
    "grid":   [[char | None, ...], ...],   # 2-D array (rows x cols)
    "words":  [                             # placed-word metadata
        {
            "word":      "TIGER",
            "clue":      "Striped big cat",
            "row":       0,
            "col":       2,
            "direction": "across",   # or "down"
            "number":    1,
        },
        ...
    ]
}
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass
class PlacedWord:
    word: str
    clue: str
    row: int
    col: int
    direction: str  # "across" | "down"
    number: int = 0


class GridBuilder:
    """Build a crossword grid by greedily placing words with max overlap."""

    def __init__(self, height: int, width: int) -> None:
        self.height = height
        self.width = width
        # None means empty; a letter means occupied
        self.cells: list[list[str | None]] = [
            [None] * width for _ in range(height)
        ]
        self.placed: list[PlacedWord] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def build(self, word_clues: list[dict]) -> dict:
        """Place words and return the serializable result dict."""
        # Sort longest-first so big words anchor the grid
        candidates = sorted(word_clues, key=lambda wc: len(wc["word"]), reverse=True)

        for wc in candidates:
            word = wc["word"].upper()
            clue = wc["clue"]

            # Skip words that simply cannot fit
            if len(word) > max(self.height, self.width):
                continue

            best = self._best_placement(word)
            if best is not None:
                row, col, direction = best
                self._place(word, clue, row, col, direction)

        self._assign_numbers()
        return self._serialize()

    # ------------------------------------------------------------------
    # Placement helpers
    # ------------------------------------------------------------------
    def _fits(self, word: str, row: int, col: int, dr: int, dc: int) -> int:
        """
        Return an overlap score ≥ 0 if *word* can be placed starting at
        (row, col) moving in direction (dr, dc).  Return -1 if it cannot.
        """
        length = len(word)
        end_r = row + dr * (length - 1)
        end_c = col + dc * (length - 1)

        # bounds check
        if end_r < 0 or end_r >= self.height or end_c < 0 or end_c >= self.width:
            return -1

        # Perpendicular direction for side-neighbor checks
        perp_dr, perp_dc = dc, dr  # swap: across->check up/down, down->check left/right

        overlap = 0
        for i, ch in enumerate(word):
            r = row + dr * i
            c = col + dc * i
            cell = self.cells[r][c]
            if cell is not None:
                if cell == ch:
                    overlap += 1  # valid intersection
                else:
                    return -1    # conflict
            else:
                # NEW: For each *new* letter (not an intersection), ensure
                # the two perpendicular neighbors are empty.  Without this
                # check, parallel words create phantom letter sequences
                # (e.g. three vertical words side-by-side form bogus rows).
                for sign in (-1, 1):
                    nr = r + perp_dr * sign
                    nc = c + perp_dc * sign
                    if 0 <= nr < self.height and 0 <= nc < self.width:
                        if self.cells[nr][nc] is not None:
                            return -1

        # Need at least one intersection if grid is not empty
        if self.placed and overlap == 0:
            return -1

        # Check that cells immediately before and after the word are empty
        before_r, before_c = row - dr, col - dc
        after_r, after_c = row + dr * length, col + dc * length
        if 0 <= before_r < self.height and 0 <= before_c < self.width:
            if self.cells[before_r][before_c] is not None:
                return -1
        if 0 <= after_r < self.height and 0 <= after_c < self.width:
            if self.cells[after_r][after_c] is not None:
                return -1

        return overlap

    def _best_placement(self, word: str) -> tuple[int, int, str] | None:
        """Find the best (row, col, direction) or None."""
        directions = [("across", 0, 1), ("down", 1, 0)]
        best_score = -1
        best_options: list[tuple[int, int, str]] = []

        for label, dr, dc in directions:
            for r in range(self.height):
                for c in range(self.width):
                    score = self._fits(word, r, c, dr, dc)
                    if score > best_score:
                        best_score = score
                        best_options = [(r, c, label)]
                    elif score == best_score and score >= 0:
                        best_options.append((r, c, label))

        # For the very first word, any valid position (score >= 0) is fine
        if not self.placed and best_score < 0:
            for label, dr, dc in directions:
                for r in range(self.height):
                    for c in range(self.width):
                        score = self._fits(word, r, c, dr, dc)
                        if score >= 0:
                            best_options.append((r, c, label))

        if not best_options:
            return None

        return random.choice(best_options)

    def _place(self, word: str, clue: str, row: int, col: int, direction: str) -> None:
        dr, dc = (0, 1) if direction == "across" else (1, 0)
        for i, ch in enumerate(word):
            self.cells[row + dr * i][col + dc * i] = ch
        self.placed.append(PlacedWord(word=word, clue=clue, row=row, col=col, direction=direction))

    # ------------------------------------------------------------------
    # Numbering & serialization
    # ------------------------------------------------------------------
    def _assign_numbers(self) -> None:
        """Assign standard crossword numbering (top-left -> bottom-right)."""
        # Collect every cell where at least one word starts
        start_positions: set[tuple[int, int]] = set()
        for pw in self.placed:
            start_positions.add((pw.row, pw.col))

        # Walk the grid in reading order and assign sequential numbers
        number_at: dict[tuple[int, int], int] = {}
        num = 1
        for r in range(self.height):
            for c in range(self.width):
                if (r, c) in start_positions:
                    number_at[(r, c)] = num
                    num += 1

        # Apply the number to every placed word
        for pw in self.placed:
            pw.number = number_at[(pw.row, pw.col)]

    def _serialize(self) -> dict:
        return {
            "grid": self.cells,
            "words": [
                {
                    "word": pw.word,
                    "clue": pw.clue,
                    "row": pw.row,
                    "col": pw.col,
                    "direction": pw.direction,
                    "number": pw.number,
                }
                for pw in sorted(self.placed, key=lambda p: p.number)
            ],
        }


# ------------------------------------------------------------------
# Quality scoring
# ------------------------------------------------------------------
def score_grid(result: dict, height: int, width: int) -> float:
    """
    Score a generated crossword from 0.0 (terrible) to 1.0 (perfect).

    Criteria (weighted):
      • fill_ratio      – fraction of cells that contain a letter        (30%)
      • word_count       – more placed words is better (up to a cap)     (25%)
      • direction_balance – penalty if across or down is missing          (25%)
      • intersection_ratio – letters shared between across & down words  (20%)
    """
    grid = result["grid"]
    words = result["words"]
    total_cells = height * width

    # --- fill ratio ---
    filled = sum(1 for row in grid for cell in row if cell is not None)
    fill_ratio = filled / total_cells

    # --- word count (normalize: 6+ words in a 7x7 is great) ---
    target_words = max(height, width)  # reasonable target
    word_count_score = min(len(words) / target_words, 1.0)

    # --- direction balance ---
    across_count = sum(1 for w in words if w["direction"] == "across")
    down_count = sum(1 for w in words if w["direction"] == "down")
    if across_count == 0 or down_count == 0:
        balance_score = 0.0
    else:
        ratio = min(across_count, down_count) / max(across_count, down_count)
        balance_score = ratio  # 1.0 when perfectly balanced

    # --- intersection ratio ---
    occupied_by: dict[tuple[int, int], list[str]] = {}
    for w in words:
        dr, dc = (0, 1) if w["direction"] == "across" else (1, 0)
        for i in range(len(w["word"])):
            pos = (w["row"] + dr * i, w["col"] + dc * i)
            occupied_by.setdefault(pos, []).append(w["direction"])
    intersections = sum(1 for dirs in occupied_by.values() if len(dirs) > 1)
    intersection_score = min(intersections / max(len(words), 1), 1.0)

    score = (
        0.30 * fill_ratio
        + 0.25 * word_count_score
        + 0.25 * balance_score
        + 0.20 * intersection_score
    )
    return score


def generate_grid(
    word_clues: list[dict],
    height: int,
    width: int,
    attempts: int = 20,
) -> dict:
    """
    Generate *attempts* candidate grids (shuffling word order each time)
    and return the one with the highest quality score.
    """
    best_result: dict | None = None
    best_score = -1.0

    for _ in range(attempts):
        shuffled = list(word_clues)
        random.shuffle(shuffled)
        builder = GridBuilder(height, width)
        result = builder.build(shuffled)
        s = score_grid(result, height, width)
        if s > best_score:
            best_score = s
            best_result = result

    assert best_result is not None
    return best_result
