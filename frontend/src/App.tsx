import { useState, useCallback } from "react";
import { CrosswordData, PlacedWord } from "./types";
import { generateCrossword, checkThemeStatus } from "./services/api";
import Header from "./components/Header";
import ThemeInput from "./components/ThemeInput";
import CrosswordGrid from "./components/CrosswordGrid";
import ClueList from "./components/ClueList";
import Controls from "./components/Controls";

function App() {
  const [crossword, setCrossword] = useState<CrosswordData | null>(null);
  const [loading, setLoading] = useState(false);
  const [loadingMessage, setLoadingMessage] = useState("Generating...");
  const [error, setError] = useState<string | null>(null);

  /* ── Play state ─────────────────────────────────── */
  const [userEntries, setUserEntries] = useState<(string | null)[][]>([]);
  const [selectedCell, setSelectedCell] = useState<{
    row: number;
    col: number;
  } | null>(null);
  const [direction, setDirection] = useState<"across" | "down">("across");
  const [revealed, setRevealed] = useState(false);
  const [incorrectCells, setIncorrectCells] = useState<Set<string>>(
    new Set()
  );

  /* ── Generate ───────────────────────────────────── */
  const handleGenerate = async (theme: string) => {
    setLoading(true);
    setLoadingMessage("Generating...");
    setError(null);
    setCrossword(null);
    setSelectedCell(null);
    setDirection("across");
    setRevealed(false);
    setIncorrectCells(new Set());

    try {
      const status = await checkThemeStatus(theme);
      if (status.needs_refresh) {
        setLoadingMessage("Generating a new batch of clues...");
      }
      const data = await generateCrossword(theme);
      setCrossword(data);
      setUserEntries(
        data.grid.map((row) => row.map((cell) => (cell === null ? null : "")))
      );
    } catch (err: any) {
      setError(err.message ?? "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  /* ── Word lookup: find the word at (row,col) in a given direction ── */
  const findWord = useCallback(
    (row: number, col: number, dir: "across" | "down"): PlacedWord | null => {
      if (!crossword) return null;
      for (const w of crossword.words) {
        if (w.direction !== dir) continue;
        const dr = dir === "down" ? 1 : 0;
        const dc = dir === "across" ? 1 : 0;
        for (let i = 0; i < w.word.length; i++) {
          if (w.row + dr * i === row && w.col + dc * i === col) return w;
        }
      }
      return null;
    },
    [crossword]
  );

  /* ── Solved check ───────────────────────────────── */
  const isSolved = (() => {
    if (!crossword || revealed) return false;
    const { grid } = crossword;
    for (let r = 0; r < grid.length; r++) {
      for (let c = 0; c < grid[0].length; c++) {
        const answer = grid[r][c];
        if (answer === null) continue;
        if (userEntries[r]?.[c] !== answer) return false;
      }
    }
    return true;
  })();

  /* ── Derived: active word for highlighting ───────── */
  const otherDir = direction === "across" ? "down" : "across";
  const activeWord = selectedCell
    ? findWord(selectedCell.row, selectedCell.col, direction) ??
      findWord(selectedCell.row, selectedCell.col, otherDir)
    : null;

  /* ── Cell click ─────────────────────────────────── */
  const handleCellClick = (row: number, col: number) => {
    if (revealed || isSolved) return;

    if (selectedCell?.row === row && selectedCell?.col === col) {
      // Same cell → toggle direction (if a word exists in the other dir)
      if (findWord(row, col, otherDir)) setDirection(otherDir);
    } else {
      setSelectedCell({ row, col });
      // Auto-switch direction if current direction has no word here
      if (!findWord(row, col, direction) && findWord(row, col, otherDir)) {
        setDirection(otherDir);
      }
    }
    setIncorrectCells(new Set());
  };

  /* ── Typing ─────────────────────────────────────── */
  const handleCellInput = (row: number, col: number, letter: string) => {
    if (revealed || isSolved || !crossword) return;

    setUserEntries((prev) => {
      const next = prev.map((r) => [...r]);
      next[row][col] = letter.toUpperCase();
      return next;
    });
    setIncorrectCells(new Set());
    advanceCursor(row, col);
  };

  /** Move cursor to the next white cell in the typing direction. */
  const advanceCursor = (row: number, col: number) => {
    if (!crossword) return;
    const dr = direction === "down" ? 1 : 0;
    const dc = direction === "across" ? 1 : 0;
    const nr = row + dr;
    const nc = col + dc;
    const { grid } = crossword;
    if (
      nr >= 0 && nr < grid.length &&
      nc >= 0 && nc < grid[0].length &&
      grid[nr][nc] !== null
    ) {
      setSelectedCell({ row: nr, col: nc });
    }
  };

  /* ── Backspace ──────────────────────────────────── */
  const handleBackspace = () => {
    if (!selectedCell || revealed || isSolved || !crossword) return;
    const { row, col } = selectedCell;

    if (userEntries[row]?.[col]) {
      // Clear current cell
      setUserEntries((prev) => {
        const next = prev.map((r) => [...r]);
        next[row][col] = "";
        return next;
      });
    } else {
      // Move back one cell and clear it
      const dr = direction === "down" ? -1 : 0;
      const dc = direction === "across" ? -1 : 0;
      const nr = row + dr;
      const nc = col + dc;
      if (
        nr >= 0 && nr < crossword.grid.length &&
        nc >= 0 && nc < crossword.grid[0].length &&
        crossword.grid[nr][nc] !== null
      ) {
        setSelectedCell({ row: nr, col: nc });
        setUserEntries((prev) => {
          const next = prev.map((r) => [...r]);
          next[nr][nc] = "";
          return next;
        });
      }
    }
    setIncorrectCells(new Set());
  };

  /* ── Arrow keys ─────────────────────────────────── */
  const handleArrowKey = (key: string) => {
    if (!selectedCell || !crossword) return;
    const { row, col } = selectedCell;
    let nr = row, nc = col;
    if (key === "ArrowUp") nr--;
    if (key === "ArrowDown") nr++;
    if (key === "ArrowLeft") nc--;
    if (key === "ArrowRight") nc++;

    if (
      nr >= 0 && nr < crossword.grid.length &&
      nc >= 0 && nc < crossword.grid[0].length &&
      crossword.grid[nr][nc] !== null
    ) {
      setSelectedCell({ row: nr, col: nc });
      const arrowDir: "across" | "down" =
        key === "ArrowLeft" || key === "ArrowRight" ? "across" : "down";
      if (findWord(nr, nc, arrowDir)) {
        setDirection(arrowDir);
      }
    }
  };

  /* ── Tab to next word ───────────────────────────── */
  const handleTabToNextWord = () => {
    if (!crossword || !selectedCell) return;

    // Build a sorted list of words in the current direction
    const wordsInDir = crossword.words
      .filter((w) => w.direction === direction)
      .sort((a, b) => a.number - b.number);

    if (wordsInDir.length === 0) return;

    // Find which word the cursor is currently in
    const currentWord = findWord(selectedCell.row, selectedCell.col, direction);
    let nextIdx = 0;
    if (currentWord) {
      const curIdx = wordsInDir.findIndex(
        (w) => w.number === currentWord.number
      );
      nextIdx = (curIdx + 1) % wordsInDir.length;
    }

    const next = wordsInDir[nextIdx];
    setSelectedCell({ row: next.row, col: next.col });
    setIncorrectCells(new Set());
  };

  /* ── Clue click ─────────────────────────────────── */
  const handleSelectClue = (word: PlacedWord) => {
    setSelectedCell({ row: word.row, col: word.col });
    setDirection(word.direction);
    setIncorrectCells(new Set());
  };

  /* ── Controls ───────────────────────────────────── */
  const handleRevealLetter = () => {
    if (!selectedCell || !crossword || revealed || isSolved) return;
    const { row, col } = selectedCell;
    const answer = crossword.grid[row][col];
    if (answer === null) return;
    setUserEntries((prev) => {
      const next = prev.map((r) => [...r]);
      next[row][col] = answer;
      return next;
    });
    setIncorrectCells((prev) => {
      const next = new Set(prev);
      next.delete(`${row},${col}`);
      return next;
    });
    advanceCursor(row, col);
  };

  const handleRevealWord = () => {
    if (!activeWord || !crossword || revealed || isSolved) return;
    const dr = activeWord.direction === "down" ? 1 : 0;
    const dc = activeWord.direction === "across" ? 1 : 0;
    setUserEntries((prev) => {
      const next = prev.map((r) => [...r]);
      for (let i = 0; i < activeWord.word.length; i++) {
        const r = activeWord.row + dr * i;
        const c = activeWord.col + dc * i;
        next[r][c] = activeWord.word[i];
      }
      return next;
    });
    setIncorrectCells((prev) => {
      const next = new Set(prev);
      for (let i = 0; i < activeWord.word.length; i++) {
        next.delete(`${activeWord.row + dr * i},${activeWord.col + dc * i}`);
      }
      return next;
    });
  };

  const handleReveal = () => {
    setRevealed(true);
    setSelectedCell(null);
    setIncorrectCells(new Set());
  };

  const handleCheck = () => {
    if (!crossword) return;
    const wrong = new Set<string>();
    for (let r = 0; r < crossword.grid.length; r++) {
      for (let c = 0; c < crossword.grid[0].length; c++) {
        const user = userEntries[r]?.[c];
        const answer = crossword.grid[r][c];
        if (user && answer && user !== answer) {
          wrong.add(`${r},${c}`);
        }
      }
    }
    setIncorrectCells(wrong);
  };

  return (
    <div className="app">
      <Header />
      <ThemeInput onGenerate={handleGenerate} loading={loading} loadingMessage={loadingMessage} />

      {error && <p className="error">{error}</p>}

      {crossword && (
        <>
          <div className="crossword-container">
            <div className="grid-column">
              <CrosswordGrid
                grid={crossword.grid}
                words={crossword.words}
                userEntries={userEntries}
                selectedCell={selectedCell}
                direction={direction}
                revealed={revealed}
                incorrectCells={incorrectCells}
                onCellClick={handleCellClick}
                onCellInput={handleCellInput}
                onBackspace={handleBackspace}
                onArrowKey={handleArrowKey}
                onTabToNextWord={handleTabToNextWord}
                onToggleDirection={() =>
                  setDirection((d) => (d === "across" ? "down" : "across"))
                }
              />
              {isSolved && <p className="solved-banner">Solved!</p>}
            </div>
            <div className="clue-column">
              <ClueList
                words={crossword.words}
                activeWord={activeWord}
                onSelectClue={handleSelectClue}
              />
              <Controls
                onReveal={handleReveal}
                onCheck={handleCheck}
                onRevealLetter={handleRevealLetter}
                onRevealWord={handleRevealWord}
                revealed={revealed}
                solved={isSolved}
                hasSelection={selectedCell !== null}
              />
            </div>
          </div>
        </>
      )}
    </div>
  );
}

export default App;
