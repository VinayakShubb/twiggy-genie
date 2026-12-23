"use client";

import { useState } from "react";
import { useChat } from "@/lib/chat";
import { Icon } from "./Icons";

type Props = { placeholder: string; onSend?: () => void };

/** The box for talking to Genie. It is on the home screen and in the chat. */
export function GenieBar({ placeholder, onSend }: Props) {
  const { send, progress } = useChat();
  const [text, setText] = useState("");

  function submit(event: React.FormEvent) {
    event.preventDefault();
    const message = text.trim();
    if (!message || progress) return;
    setText("");
    send(message);
    onSend?.();
  }

  return (
    <form onSubmit={submit} className="flex items-center gap-1 rounded-2xl border border-edge bg-white p-1.5">
      <input
        aria-label="Message Genie"
        value={text}
        onChange={(event) => setText(event.target.value)}
        placeholder={placeholder}
        maxLength={500}
        autoComplete="off"
        className="h-11 min-w-0 flex-1 rounded-lg px-3 placeholder:text-muted"
      />
      <button
        type="submit"
        aria-label="Send"
        disabled={progress !== null}
        className="grid size-11 shrink-0 place-items-center rounded-xl bg-brand text-white hover:bg-brand-dark disabled:opacity-60"
      >
        <Icon name="send" />
      </button>
    </form>
  );
}
