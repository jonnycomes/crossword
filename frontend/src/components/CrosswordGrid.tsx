import { useRef, useEffect } from "react";
import { PlacedWord } from "../types";

interface Props {
  grid: (string | null)[][];
  words: PlacedWord[];
  userEntries: (string | null)[][];
  selectedCell: { row: number; col: number } | null;
  direction: "across" | "down";
  revealed: boolean;
  incorrectCells: Set<string>;
  onCellClick: (row: number, col: number) => void;
  onCellInput: (row: number, col: number, letter: string) => void;
  onBackspace: () => void;
  onArrowKey: (key: string) => void;
  onTabToNextWord: () => void;
  onToggleDirection: () => void;
}

function CrosswordGrid({
  grid,
  words,
  userEntries,
  selectedCell,
  direction,
  revealed,
  incorrectCells,
  onCellClick,
  onCellInput,
  onBackspace,
  onArrowKey,
  onTabToNextWord,
  onToggleDirection,
}: Props) {
  const gridRef = useRef<HTMLDivElement>(null);
  const cols = grid[0]?.length ?? 0;

  // Keep focus on the grid whenever a cell is selected
  useEffect(() => {
    if (selectedCell && gridRef.current) {
      gridRef.current.focus();
    }
  }, [selectedCell]);

  // Number map: (row,col) → clue number
  const numberMap = new Map<string, number>();
  for (const w of words) {
    const key = `${w.row},${w.col}`;
    if (!numberMap.has(key)) numberMap.set(key, w.number);
  }

  // Highlighted cells for the active word
  const highlightedCells = new Set<string>();
  if (selectedCell) {
    let active: PlacedWord | null = null;

    // Try current direction first, then the other
    for (const dir of [direction, direction === "across" ? "down" : "across"] as const) {
      for (const w of words) {
        if (w.direction !== dir) continue;
        const dr = dir === "down" ? 1 : 0;
        const dc = dir === "across" ? 1 : 0;
        for (let i = 0; i < w.word.length; i++) {
          if (
            w.row + dr * i === selectedCell.row &&
            w.col + dc * i === selectedCell.col
          ) {
            active = w;
            break;
          }
        }
        if (active) break;
      }
      if (active) break;
    }

    if (active) {
      const dr = active.direction === "down" ? 1 : 0;
      const dc = active.direction === "across" ? 1 : 0;
      for (let i = 0; i < active.word.length; i++) {
        highlightedCells.add(`${active.row + dr * i},${active.col + dc * i}`);
      }
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (!selectedCell) return;

    if (e.key === "Tab") {
      e.preventDefault();
      onTabToNextWord();
      return;
    }
    if (e.key === " ") {
      e.preventDefault();
      onToggleDirection();
      return;
    }
    if (e.key === "Backspace") {
      e.preventDefault();
      onBackspace();
      return;
    }
    if (e.key.startsWith("Arrow")) {
      e.preventDefault();
      onArrowKey(e.key);
      return;
    }
    if (/^[a-zA-Z]$/.test(e.key)) {
      e.preventDefault();
      onCellInput(selectedCell.row, selectedCell.col, e.key);
    }
  };

  return (
    <div className="grid-wrapper">
      <div className="direction-indicator">
        Typing:{" "}
        <strong>{direction === "across" ? "Across →" : "Down ↓"}</strong>
        <span className="direction-hint">(Space to switch · Tab for next word)</span>
      </div>

      <div
        ref={gridRef}
        className="grid"
        style={{ gridTemplateColumns: `repeat(${cols}, 48px)` }}
        tabIndex={0}
        onKeyDown={handleKeyDown}
      >
        {grid.map((row, r) =>
          row.map((cell, c) => {
            const key = `${r},${c}`;
            const num = numberMap.get(key);
            const isEmpty = cell === null;
            const isSelected =
              selectedCell?.row === r && selectedCell?.col === c;
            const isHighlighted = highlightedCells.has(key);
            const isIncorrect = incorrectCells.has(key);
            const userLetter = userEntries[r]?.[c] ?? "";
            const displayLetter = revealed ? cell : userLetter;

            return (
              <div
                key={key}
                className={[
                  "cell",
                  isEmpty && "empty",
                  isSelected && "selected",
                  isHighlighted && !isSelected && "highlighted",
                  isIncorrect && "incorrect",
                ]
                  .filter(Boolean)
                  .join(" ")}
                onClick={() => !isEmpty && onCellClick(r, c)}
              >
                {num !== undefined && (
                  <span className="cell-number">{num}</span>
                )}
                {!isEmpty && displayLetter}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

export default CrosswordGrid;
