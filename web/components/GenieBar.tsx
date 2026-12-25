"use client";

import { useState } from "react";
import { useChat } from "@/lib/chat";
import { useVoice } from "@/lib/voice";
import { Icon } from "./Icons";

type Props = {
  placeholder: string;
  onSend: (text: string, isSpoken?: boolean) => void;
  /** Someone tapped the box and is about to write. */
  onOpen: () => void;
  /** Genie looks down at the box while someone types. */
  onTyping: (isTyping: boolean) => void;
};

/** The box for talking to Genie. It is under the moods and under the chat. */
export function GenieBar({ placeholder, onSend, onOpen, onTyping }: Props) {
  const { progress } = useChat();
  const [text, setText] = useState("");
  const voice = useVoice((said) => onSend(said, true));
  const isListening = voice.state === "listening";
  const voiceHint = { ready: placeholder, listening: "Listening, tap to finish", reading: "One moment" }[voice.state];

  function submit(event: React.FormEvent) {
    event.preventDefault();
    const message = text.trim();
    if (!message || progress) return;
    setText("");
    onTyping(false);
    onSend(message);
  }

  return (
    <>
      {voice.problem && (
        <p role="alert" className="px-4 text-center text-sm">
          {voice.problem}
        </p>
      )}
      <form onSubmit={submit} className="glass glass-blur flex items-center gap-1 rounded-full p-1.5 [view-transition-name:genie-bar] focus-within:border-white/50">
        <input
          aria-label="Message Genie"
          value={text}
          onChange={(event) => {
            setText(event.target.value);
            onTyping(event.target.value !== "");
          }}
          onFocus={onOpen}
          onBlur={() => onTyping(false)}
          placeholder={voiceHint}
          maxLength={500}
          autoComplete="off"
          // iPhones zoom the page in when a box has text under 16 pixels.
          className="h-10 min-w-0 flex-1 rounded-full bg-transparent px-4 text-[16px] outline-none md:h-11 placeholder:text-[#c4c4cf]"
        />
        {voice.canRecord && (
          <button
            type="button"
            aria-label={isListening ? "Finish speaking" : "Speak to Genie"}
            onClick={isListening ? voice.finish : voice.start}
            disabled={progress !== null || voice.state === "reading"}
            className={`grid size-10 shrink-0 place-items-center rounded-full disabled:opacity-60 md:size-11 ${
              isListening ? "animate-pulse bg-white text-[#17171a]" : "hover:bg-white/10"
            }`}
          >
            <Icon name={isListening ? "stop" : "mic"} size={20} />
          </button>
        )}
        <button
          type="submit"
          aria-label="Send"
          disabled={progress !== null}
          className="grid size-10 shrink-0 place-items-center rounded-full md:size-11 bg-brand text-white hover:bg-brand-dark disabled:opacity-60"
        >
          <Icon name="send" size={20} />
        </button>
      </form>
    </>
  );
}
