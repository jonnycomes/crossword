import { useState, FormEvent } from "react";

interface Props {
  onGenerate: (theme: string) => void;
  loading: boolean;
}

function ThemeInput({ onGenerate, loading }: Props) {
  const [theme, setTheme] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = theme.trim();
    if (trimmed) onGenerate(trimmed);
  };

  return (
    <form className="theme-input" onSubmit={handleSubmit}>
      <input
        type="text"
        placeholder="e.g. animals, space, music …"
        value={theme}
        onChange={(e) => setTheme(e.target.value)}
        disabled={loading}
      />
      <button type="submit" disabled={loading || !theme.trim()}>
        <span className="btn-label" style={{ visibility: loading ? "hidden" : "visible" }}>Generate</span>
        <span className="btn-label btn-label--loading" style={{ visibility: loading ? "visible" : "hidden" }}>Generating…</span>
      </button>
    </form>
  );
}

export default ThemeInput;
