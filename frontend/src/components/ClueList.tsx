import { PlacedWord } from "../types";

interface Props {
  words: PlacedWord[];
  activeWord: PlacedWord | null;
  onSelectClue: (word: PlacedWord) => void;
}

function ClueList({ words, activeWord, onSelectClue }: Props) {
  const across = words
    .filter((w) => w.direction === "across")
    .sort((a, b) => a.number - b.number);

  const down = words
    .filter((w) => w.direction === "down")
    .sort((a, b) => a.number - b.number);

  const isActive = (w: PlacedWord) =>
    activeWord !== null &&
    w.number === activeWord.number &&
    w.direction === activeWord.direction;

  return (
    <div className="clues">
      <h2>Across</h2>
      <ul>
        {across.map((w) => (
          <li
            key={`a-${w.number}`}
            className={isActive(w) ? "active" : ""}
            onClick={() => onSelectClue(w)}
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
            className={isActive(w) ? "active" : ""}
            onClick={() => onSelectClue(w)}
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
