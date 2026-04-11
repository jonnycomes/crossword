import { PlacedWord } from "../types";

interface Props {
  words: PlacedWord[];
  selectedNumber: number | null;
  onSelectClue: (n: number) => void;
}

function ClueList({ words, selectedNumber, onSelectClue }: Props) {
  const across = words
    .filter((w) => w.direction === "across")
    .sort((a, b) => a.number - b.number);

  const down = words
    .filter((w) => w.direction === "down")
    .sort((a, b) => a.number - b.number);

  return (
    <div className="clues">
      <h2>Across</h2>
      <ul>
        {across.map((w) => (
          <li
            key={`a-${w.number}`}
            className={w.number === selectedNumber ? "active" : ""}
            onClick={() => onSelectClue(w.number)}
          >
            <span className="clue-number">{w.number}.</span>
            {w.clue}
          </li>
        ))}
      </ul>

      <h2>Down</h2>
      <ul>
        {down.map((w) => (
          <li
            key={`d-${w.number}`}
            className={w.number === selectedNumber ? "active" : ""}
            onClick={() => onSelectClue(w.number)}
          >
            <span className="clue-number">{w.number}.</span>
            {w.clue}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default ClueList;
