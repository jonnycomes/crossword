import { CrosswordData } from "../types";

const API_BASE = "/generate";

export async function generateCrossword(theme: string): Promise<CrosswordData> {
  const response = await fetch(API_BASE, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ theme }),
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  return response.json();
}
