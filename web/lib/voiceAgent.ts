"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { getErrorMessage, sendAudio, type Heard } from "./api";
import { useChat } from "./chat";
import { canTalkOver, play, startRecording, wakeSound, type Recording, type Speech } from "./sound";

export type VoicePhase = "off" | "listening" | "reading" | "thinking" | "speaking" | "paused";

type Said = { text: string; shownAs?: string; language?: Heard["language"]; original?: string | null };

/** One open conversation. Closing the voice screen ends it, and opening it again starts a new one. */
type Talk = {
  isOpen: boolean;
  /** A button the user tapped instead of talking. */
  tapped: Said | null;
  /** What a tap on Genie does right now. */
  onPress: () => void;
  /** Ends the current wait at once, because of a tapped button or because the screen closes. */
  leave: () => void;
  /** The microphone that was already open while Genie talked. */
  openRecording: Recording | null;
};

const nothing = () => {};

/**
 * Talks with the user without any tapping: listen, think, speak, and listen again. What was said goes through the same
 * chat as typed text. The microphone stays open while Genie talks, so the user can just talk over it.
 */
export function useVoiceAgent() {
  const { sendSpoken, setTakeOver } = useChat();
  const [phase, setPhase] = useState<VoicePhase>("off");
  const [problem, setProblem] = useState<string | null>(null);
  /** What Genie is saying in Hindi. The chat shows the same answer in English. */
  const [caption, setCaption] = useState<string | null>(null);
  const talk = useRef<Talk | null>(null);

  const close = useCallback(() => {
    if (!talk.current) return;
    talk.current.isOpen = false;
    talk.current.leave();
    talk.current = null;
    setTakeOver(null);
    setPhase("off");
    setCaption(null);
  }, [setTakeOver]);

  // Leaving the page closes the microphone.
  useEffect(() => close, [close]);

  /** Wait for the user. Null means there is nothing to send, so the conversation goes round once more. */
  async function listen(now: Talk): Promise<Said | null> {
    setPhase("listening");
    const recording = now.openRecording ?? (await startRecording());
    now.openRecording = null;
    now.onPress = recording.finish;
    now.leave = recording.cancel;
    // The screen may have closed while the browser asked for the microphone.
    if (!now.isOpen || now.tapped) recording.cancel();
    const sound = await recording.result;
    if (!now.isOpen || now.tapped) return null;
    if (!sound) {
      setPhase("paused");
      await new Promise<void>((resolve) => {
        now.onPress = now.leave = resolve;
      });
      return null;
    }
    now.onPress = now.leave = nothing;
    setProblem(null);
    setPhase("reading");
    try {
      const heard = await sendAudio(sound);
      return { text: heard.text, shownAs: heard.shown_as ?? undefined, language: heard.language, original: heard.original };
    } catch (error) {
      setProblem(getErrorMessage(error));
      return null;
    }
  }

  /** Say the answer. Returns whether the user heard all of it. */
  async function speak(now: Talk, speech: Speech): Promise<boolean> {
    const playback = await play(speech);
    now.onPress = now.leave = playback.stop;
    if (!now.isOpen || now.tapped) playback.stop();
    setPhase("speaking");
    setCaption(speech.spoken_language === "hi" ? speech.text : null);
    // The browser's own voice can't be told apart from the user's, so then only a tap interrupts.
    const canInterrupt = canTalkOver() && speech.audio && !speech.is_goodbye;
    const microphone = canInterrupt ? startRecording(playback.stop).catch(() => null) : null;
    const isHeard = await playback.finished;
    now.openRecording = await microphone;
    now.openRecording?.takeTurn();
    if (!now.isOpen || now.tapped) {
      now.openRecording?.cancel();
      now.openRecording = null;
    }
    setCaption(null);
    now.onPress = now.leave = nothing;
    return isHeard;
  }

  async function converse(now: Talk) {
    let language: Speech["language"] = "en";
    let hasHeardReply = true;
    while (now.isOpen) {
      const heard = now.tapped ? null : await listen(now);
      const said = now.tapped ?? heard;
      if (!now.isOpen) return;
      if (!said) continue;
      // A button shows the total on it, so tapping it is a full yes even if Genie was cut off.
      const voice = {
        last_language: language,
        spoken_language: said.language ?? null,
        original_words: said.original ?? null,
        heard_reply: hasHeardReply || now.tapped !== null,
      };
      now.tapped = null;
      setPhase("thinking");
      // The answer's sound comes a moment before the chat is saved, and Genie starts talking right then.
      let turn = Promise.resolve();
      const speech = await new Promise<Speech | null>((resolve) => {
        turn = sendSpoken(said.text, said.shownAs, voice, resolve).then(() => resolve(null));
      });
      if (!now.isOpen) return;
      hasHeardReply = speech ? await speak(now, speech) : true;
      if (speech) language = speech.language;
      await turn;
      if (speech?.is_goodbye && now.isOpen) return close();
    }
  }

  /** Call this from a tap, because phones only allow sound after one. */
  function open() {
    if (talk.current) return;
    wakeSound();
    setProblem(null);
    const now: Talk = { isOpen: true, tapped: null, onPress: nothing, leave: nothing, openRecording: null };
    talk.current = now;
    setTakeOver((text, shownAs) => {
      now.tapped = { text, shownAs };
      now.leave();
    });
    converse(now).catch(() => {
      if (!now.isOpen) return;
      setProblem("Twiggy can't use the microphone. Allow it in your browser settings, or type instead.");
      close();
    });
  }

  function press() {
    // Also wakes the sound again after a phone call or another app.
    wakeSound();
    talk.current?.onPress();
  }

  return { phase, problem, caption, open, close, press };
}

export type VoiceAgent = ReturnType<typeof useVoiceAgent>;
