/** Receives Genie's answer to one message, and repairs the connection when it drops. */

import { ApiError, sendRequest } from "./api";
import { readEvents, type StreamEvent } from "./sse";

/** The server sends a ping every 3 seconds, so this much silence means that the connection is dead. */
const MAX_SILENCE_MILLISECONDS = 10_000;
/** The server ends a stuck answer after 45 seconds. */
const MAX_TURN_MILLISECONDS = 60_000;
const PAUSE_MILLISECONDS = 1000;
const NO_ANSWER_TEXT = "Genie took too long to answer. Please check your cart and orders, then try again.";

/**
 * Hand out every event exactly once. After a lost connection it asks again with the same id. The server then sends the
 * same answer from the beginning instead of doing the work twice, and the events we already have are skipped.
 */
export async function* receiveTurn(request: object): AsyncGenerator<StreamEvent> {
  const body = { ...request, turn_id: crypto.randomUUID() };
  const endsAt = Date.now() + MAX_TURN_MILLISECONDS;
  let received = 0;
  while (true) {
    const connection = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    const restartTimer = () => {
      clearTimeout(timer);
      timer = setTimeout(() => connection.abort(), MAX_SILENCE_MILLISECONDS);
    };
    let problem: unknown;
    restartTimer();
    try {
      const response = await sendRequest("/api/chat", "POST", body, connection.signal);
      let position = 0;
      for await (const event of readEvents(response)) {
        restartTimer();
        if (event.name === "ping") continue;
        position += 1;
        if (position <= received) continue;
        received = position;
        yield event;
        if (event.name === "done") return;
      }
    } catch (error) {
      problem = error;
    } finally {
      clearTimeout(timer!);
    }
    // The server understood the request and refused it, so asking again won't help.
    if (problem instanceof ApiError && problem.status >= 400 && problem.status < 500) throw problem;
    if (!navigator.onLine || Date.now() >= endsAt) {
      // Once an answer has started, something may already have changed in the cart.
      throw received === 0 && problem instanceof ApiError ? problem : new ApiError(0, "NO_ANSWER", NO_ANSWER_TEXT);
    }
    await new Promise((resume) => setTimeout(resume, PAUSE_MILLISECONDS));
  }
}
