import type { Draft } from "./store";

const BASE = "http://localhost:8000";

export interface ChatResponse {
  reply: string;
  draft: Draft;
  suggestions: string[];
  saved_id: number | null;
}

export async function postChat(sessionId: string, message: string): Promise<ChatResponse> {
  const res = await fetch(`${BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, message }),
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`Chat error ${res.status}: ${detail}`);
  }
  return res.json();
}
