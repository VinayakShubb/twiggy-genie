/** Shown while a screen waits for the backend. */
export function Loading({ text = "Loading" }: { text?: string }) {
  return (
    <p role="status" className="page py-16 text-center text-muted">
      {text}…
    </p>
  );
}

/** Shown when loading failed, with a way to try again. */
export function Problem({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div role="alert" className="page flex flex-col items-center gap-4 py-16 text-center">
      <p>{message}</p>
      <button className="button-outline" onClick={onRetry}>
        Try again
      </button>
    </div>
  );
}
