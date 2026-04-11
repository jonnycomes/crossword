import { PlacedWord } from "../types";

interface Props {
  grid: (string | null)[][];
  words: PlacedWord[];
  selectedNumber: number | null;
  onSelectNumber: (n: number | null) => void;
}

function CrosswordGrid({ grid, words, selectedNumber, onSelectNumber }: Props) {
  const rows = grid.length;
  const cols = grid[0]?.length ?? 0;

  // Build a lookup: (row, col) → clue number (if a word starts there)
  const numberMap = new Map<string, number>();
  for (const w of words) {
    const key = `${w.row},${w.col}`;
    if (!numberMap.has(key)) {
      numberMap.set(key, w.number);
    }
  }

  // Build a set of highlighted cells for the selected clue
  const highlightedCells = new Set<string>();
  if (selectedNumber !== null) {
    for (const w of words) {
      if (w.number === selectedNumber) {
        for (let i = 0; i < w.word.length; i++) {
          const r = w.direction === "down" ? w.row + i : w.row;
          const c = w.direction === "across" ? w.col + i : w.col;
          highlightedCells.add(`${r},${c}`);
        }
      }
    }
  }

  const handleCellClick = (r: number, c: number) => {
    const key = `${r},${c}`;
    const num = numberMap.get(key);
    if (num !== undefined) {
      onSelectNumber(num === selectedNumber ? null : num);
    }
  };

  return (
    <div className="grid-wrapper">
      <div
        className="grid"
        style={{ gridTemplateColumns: `repeat(${cols}, 48px)` }}
      >
        {grid.map((row, r) =>
          row.map((cell, c) => {
            const key = `${r},${c}`;
            const num = numberMap.get(key);
            const isEmpty = cell === null;
            const isHighlighted = highlightedCells.has(key);

            return (
              <div
                key={key}
                className={[
                  "cell",
                  isEmpty && "empty",
                  isHighlighted && "highlighted",
                ]
                  .filter(Boolean)
                  .join(" ")}
                onClick={() => handleCellClick(r, c)}
              >
                {num !== undefined && <span className="cell-number">{num}</span>}
                {!isEmpty && cell}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

export default CrosswordGrid;
