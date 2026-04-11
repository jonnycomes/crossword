import { CrosswordData } from "../types";

const API_BASE = "/generate";

export async function checkThemeStatus(
  theme: string
): Promise<{ needs_refresh: boolean }> {
  const response = await fetch("/theme-status", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ theme }),
  });
  if (!response.ok) return { needs_refresh: false };
  return response.json();
}

export async function generateCrossword(theme: string): Promise<CrosswordData> {
  const response = await fetch(API_BASE, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ theme }),
  });

  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = body?.detail ?? `API error: ${response.status}`;
    throw new Error(detail);
  }

  return response.json();
}
