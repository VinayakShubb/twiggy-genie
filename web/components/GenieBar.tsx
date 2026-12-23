"use client";

import { useState } from "react";
import { useChat } from "@/lib/chat";
import { Icon } from "./Icons";

type Props = { placeholder: string; /** Genie looks down at the box while someone types. */ onTyping: (isTyping: boolean) => void };

/** The box for talking to Genie. It is under the moods and under the chat. */
export function GenieBar({ placeholder, onTyping }: Props) {
  const { send, progress } = useChat();
  const [text, setText] = useState("");

  function submit(event: React.FormEvent) {
    event.preventDefault();
    const message = text.trim();
    if (!message || progress) return;
    setText("");
    onTyping(false);
    send(message);
  }

  return (
    <form onSubmit={submit} className="flex items-center gap-1 glass rounded-2xl p-1.5 focus-within:border-white/50">
      <input
        aria-label="Message Genie"
        value={text}
        onChange={(event) => {
          setText(event.target.value);
          onTyping(event.target.value !== "");
        }}
        onBlur={() => onTyping(false)}
        placeholder={placeholder}
        maxLength={500}
        autoComplete="off"
        className="h-11 min-w-0 flex-1 rounded-lg bg-transparent px-3 outline-none placeholder:text-[#c4c4cf]"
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
