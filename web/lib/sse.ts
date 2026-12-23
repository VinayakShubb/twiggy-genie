/** Reads a server-sent event stream. The browser's own EventSource can't send a login token or a POST. */

export type StreamEvent = { name: string; details: unknown };

/** Turn "event: message\ndata: {...}" into an object. */
function parseEvent(block: string): StreamEvent | null {
  const lines = block.split("\n");
  const name = lines.find((line) => line.startsWith("event: "))?.slice("event: ".length);
  const data = lines.find((line) => line.startsWith("data: "))?.slice("data: ".length);
  return name && data ? { name, details: JSON.parse(data) } : null;
}

/** Hand out events one by one, as soon as each has fully arrived. */
export async function* readEvents(response: Response): AsyncGenerator<StreamEvent> {
  if (!response.body) return;
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let unread = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) return;
    unread += value;
    // An empty line ends an event. The last block may still be incomplete, so it waits for more text.
    const blocks = unread.split("\n\n");
    unread = blocks.pop() ?? "";
    for (const block of blocks) {
      const event = parseEvent(block);
      if (event) yield event;
    }
  }
}
