import { useState } from "react";
import { CrosswordData } from "./types";
import { generateCrossword } from "./services/api";
import Header from "./components/Header";
import ThemeInput from "./components/ThemeInput";
import CrosswordGrid from "./components/CrosswordGrid";
import ClueList from "./components/ClueList";

function App() {
  const [crossword, setCrossword] = useState<CrosswordData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedNumber, setSelectedNumber] = useState<number | null>(null);

  const handleGenerate = async (theme: string) => {
    setLoading(true);
    setError(null);
    setCrossword(null);
    setSelectedNumber(null);

    try {
      const data = await generateCrossword(theme);
      setCrossword(data);
    } catch (err: any) {
      setError(err.message ?? "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <Header />
      <ThemeInput onGenerate={handleGenerate} loading={loading} />

      {error && <p className="error">{error}</p>}

      {crossword && (
        <div className="crossword-container">
          <CrosswordGrid
            grid={crossword.grid}
            words={crossword.words}
            selectedNumber={selectedNumber}
            onSelectNumber={setSelectedNumber}
          />
          <ClueList
            words={crossword.words}
            selectedNumber={selectedNumber}
            onSelectClue={setSelectedNumber}
          />
        </div>
      )}
    </div>
  );
}

export default App;
