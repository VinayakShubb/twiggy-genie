"use client";

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { getErrorMessage, sendAudio } from "./api";

/** Long enough for an order, short enough that a forgotten microphone closes itself. */
const MAX_MILLISECONDS = 20_000;

/** The microphone closes after this much quiet. */
const QUIET_MILLISECONDS = 1_800;
/** Speech moves the sound wave at least this far from its middle, out of 128. A quiet room stays below it. */
const SPEECH_LEVEL = 10;

export type VoiceState = "ready" | "listening" | "reading";

/** Old browsers can't record, so they get no microphone button. The server can't know, so it says no. */
function useCanRecord(): boolean {
  return useSyncExternalStore(
    () => () => {},
    () => typeof MediaRecorder !== "undefined" && Boolean(navigator.mediaDevices),
    () => false,
  );
}

/** Listen to the loudness. Calls `onQuiet` when the user has finished, and tells whether anyone spoke at all. */
function watchLoudness(stream: MediaStream, onQuiet: () => void) {
  const context = new AudioContext();
  const meter = context.createAnalyser();
  context.createMediaStreamSource(stream).connect(meter);
  const wave = new Uint8Array(meter.fftSize);
  let lastHeard = 0;
  const timer = setInterval(() => {
    meter.getByteTimeDomainData(wave);
    if (wave.some((point) => Math.abs(point - 128) > SPEECH_LEVEL)) lastHeard = Date.now();
    else if (lastHeard && Date.now() - lastHeard > QUIET_MILLISECONDS) onQuiet();
  }, 50);
  return {
    heardSpeech: () => lastHeard > 0,
    stop: () => {
      clearInterval(timer);
      context.close();
    },
  };
}

/** Records speech and turns it into text. Tap to start. It finishes by itself, or with another tap. */
export function useVoice(onText: (text: string) => void) {
  const canRecord = useCanRecord();
  const [state, setState] = useState<VoiceState>("ready");
  const [problem, setProblem] = useState<string | null>(null);
  const recorder = useRef<MediaRecorder | null>(null);

  // Leaving the page closes the microphone.
  useEffect(() => () => recorder.current?.stream.getTracks().forEach((track) => track.stop()), []);

  async function start() {
    stopSpeaking();
    setProblem(null);
    setState("listening");
    let stream: MediaStream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch {
      setProblem("Twiggy can't use the microphone. Allow it in your browser settings, or type instead.");
      setState("ready");
      return;
    }
    const pieces: Blob[] = [];
    const recording = new MediaRecorder(stream);
    recorder.current = recording;
    const loudness = watchLoudness(stream, finish);
    const timer = setTimeout(finish, MAX_MILLISECONDS);
    recording.ondataavailable = (event) => pieces.push(event.data);
    recording.onstop = () => {
      clearTimeout(timer);
      loudness.stop();
      stream.getTracks().forEach((track) => track.stop());
      if (!loudness.heardSpeech()) {
        // The model invents words for silence, so a silent recording is never sent.
        setProblem("I didn't hear anything. Tap the microphone and try again.");
        setState("ready");
        return;
      }
      readRecording(new Blob(pieces, { type: recording.mimeType }));
    };
    recording.start();
  }

  async function readRecording(audio: Blob) {
    setState("reading");
    try {
      onText(await sendAudio(audio));
    } catch (error) {
      setProblem(getErrorMessage(error));
    } finally {
      setState("ready");
    }
  }

  function finish() {
    if (recorder.current?.state === "recording") recorder.current.stop();
  }

  return { canRecord, state, problem, start, finish };
}

/** Read Genie's answer aloud with the browser's own voice, an Indian one if there is one. */
export function speak(text: string): void {
  if (!("speechSynthesis" in window)) return;
  stopSpeaking();
  const speech = new SpeechSynthesisUtterance(text.replace(/₹\s?(\d+)/g, "$1 rupees"));
  speech.lang = "en-IN";
  speech.voice = speechSynthesis.getVoices().find((voice) => voice.lang.replace("_", "-") === "en-IN") ?? null;
  speechSynthesis.speak(speech);
}

export function stopSpeaking(): void {
  if ("speechSynthesis" in window) speechSynthesis.cancel();
}
