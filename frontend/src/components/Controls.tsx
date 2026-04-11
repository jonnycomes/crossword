interface Props {
  onReveal: () => void;
  onCheck: () => void;
  onRevealLetter: () => void;
  onRevealWord: () => void;
  revealed: boolean;
  solved: boolean;
  hasSelection: boolean;
}

function Controls({
  onReveal,
  onCheck,
  onRevealLetter,
  onRevealWord,
  revealed,
  solved,
  hasSelection,
}: Props) {
  return (
    <div className="controls">
      <button onClick={onCheck} disabled={revealed || solved}>
        Check Letters
      </button>
      <button
        onClick={onRevealLetter}
        disabled={revealed || solved || !hasSelection}
      >
        Reveal Letter
      </button>
      <button
        onClick={onRevealWord}
        disabled={revealed || solved || !hasSelection}
      >
        Reveal Word
      </button>
      <button onClick={onReveal} disabled={revealed || solved}>
        Reveal Solution
      </button>
    </div>
  );
}

export default Controls;
