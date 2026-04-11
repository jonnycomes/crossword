export interface PlacedWord {
  word: string;
  clue: string;
  row: number;
  col: number;
  direction: "across" | "down";
  number: number;
}

export interface CrosswordData {
  grid: (string | null)[][];
  words: PlacedWord[];
}
