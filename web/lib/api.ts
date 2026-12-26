/** Talks to the backend. Every request in the app goes through here. */

import type { DishSummary } from "./types";

const TOKEN_KEY = "twiggy-token";

/** An error the backend explained, with safe dishes to offer instead when it has some. */
export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public alternatives: DishSummary[] = [],
  ) {
    super(message);
  }
}

export function readToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function saveToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function forgetToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

/** Send a request and return the raw response. The chat needs it raw, because its answer arrives in pieces. */
export async function sendRequest(path: string, method = "GET", body?: unknown, signal?: AbortSignal): Promise<Response> {
  // A recording is sent as it is, and everything else as JSON.
  const isRecording = body instanceof Blob;
  const headers: Record<string, string> = { "Content-Type": isRecording ? body.type : "application/json" };
  const token = readToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  let response: Response;
  try {
    response = await fetch(path, { method, headers, body: isRecording ? body : JSON.stringify(body), signal });
  } catch {
    throw new ApiError(0, "OFFLINE", "We can't reach Twiggy right now. Check your connection and try again.");
  }
  if (!response.ok) throw await readError(response);
  return response;
}

/** Send a request and return its JSON answer. */
export async function callApi<Answer>(path: string, method = "GET", body?: unknown): Promise<Answer> {
  const response = await sendRequest(path, method, body);
  return response.json();
}

export type Heard = {
  text: string;
  /** Null when it was too short to tell. */
  language: "en" | "hi" | "hinglish" | null;
  /** The user's own words, when the text is a translation of them. */
  shown_as: string | null;
  /** Everything that was said, in the user's own language. */
  original: string | null;
};

/** Send a recording and return what was said. */
export function sendAudio(audio: Blob): Promise<Heard> {
  return callApi<Heard>("/api/voice", "POST", audio);
}

/** Turn a failed response into an ApiError. A sleeping server answers with a web page instead of JSON. */
async function readError(response: Response): Promise<ApiError> {
  try {
    const { error } = await response.json();
    return new ApiError(response.status, error.code, error.message, error.alternatives);
  } catch {
    return new ApiError(response.status, "SERVER_ERROR", "Twiggy is not responding. Wait a few seconds and try again.");
  }
}

/** The sentence to show for any error. */
export function getErrorMessage(error: unknown): string {
  return error instanceof ApiError ? error.message : "Something went wrong. Please try again.";
}
