"use client";

/** The microphone and the speaker. Nothing here knows about Genie or orders. */

export type Speech = {
  /** The words, for the browser's own voice when there is no sound. */
  text: string;
  spoken_language: "en" | "hi";
  /** The language of the conversation. It goes back to the server with the next message. */
  language: "en" | "hi";
  /** An MP3 or WAV file in base64. */
  audio?: string;
};

const CHECK_MILLISECONDS = 50;
/** The recording ends after this much quiet. Shorter would cut people off while they think of a word. */
const QUIET_MILLISECONDS = 1_100;
/** A knock or a cough is shorter than this. */
const SHORTEST_SPEECH_MILLISECONDS = 150;
const WAIT_FOR_SPEECH_MILLISECONDS = 9_000;
const LONGEST_RECORDING_MILLISECONDS = 25_000;
/** Speech is this many times louder than the room, and never quieter than the lowest level. */
const LOUDER_THAN_ROOM = 3;
const LOWEST_SPEECH_LEVEL = 0.012;

let audio: AudioContext | null = null;
let loudness = 0;

/** How loud the microphone or Genie's voice is right now, from 0 to 1. The animation reads it for every frame. */
export function getLoudness(): number {
  return loudness;
}

/** Phones only allow sound that starts with a tap, so call this first when the user taps. */
export function wakeSound(): AudioContext {
  audio ??= new AudioContext();
  if (audio.state !== "running") void audio.resume();
  return audio;
}

export function canRecord(): boolean {
  return typeof MediaRecorder !== "undefined" && Boolean(navigator.mediaDevices);
}

/** iPhones play very quietly while they think the page is recording. Other phones don't have this setting. */
function tellPhone(use: "playback" | "play-and-record"): void {
  const { audioSession } = navigator as Navigator & { audioSession?: { type: string } };
  if (audioSession) audioSession.type = use;
}

/** Measure a sound many times a second. Returns the function that stops it. */
function measure(source: AudioNode, onLevel: (level: number) => void): () => void {
  const meter = wakeSound().createAnalyser();
  source.connect(meter);
  const wave = new Float32Array(meter.fftSize);
  const timer = setInterval(() => {
    meter.getFloatTimeDomainData(wave);
    const level = Math.sqrt(wave.reduce((sum, point) => sum + point * point, 0) / wave.length);
    // Speech is far below the maximum, so it is raised to use the whole range from 0 to 1.
    loudness = Math.min(1, level * 5);
    onLevel(level);
  }, CHECK_MILLISECONDS);
  return () => {
    clearInterval(timer);
    source.disconnect(meter);
    loudness = 0;
  };
}

export type Recording = {
  /** What was recorded, or null when nobody spoke or it was cancelled. */
  result: Promise<Blob | null>;
  finish: () => void;
  cancel: () => void;
};

/** Listen until the user stops talking. */
export async function startRecording(): Promise<Recording> {
  tellPhone("play-and-record");
  const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
  const recorder = new MediaRecorder(stream);
  const pieces: Blob[] = [];
  let room = LOWEST_SPEECH_LEVEL / LOUDER_THAN_ROOM;
  let talked = 0;
  let quiet = 0;
  let isCancelled = false;

  const finish = () => {
    if (recorder.state === "recording") recorder.stop();
  };
  const stopMeasuring = measure(wakeSound().createMediaStreamSource(stream), (level) => {
    // The quietest moment tells how noisy the room is. It rises slowly, in case a fan is switched on.
    room = Math.min(level, room * 1.005);
    if (level > Math.max(LOWEST_SPEECH_LEVEL, room * LOUDER_THAN_ROOM)) {
      talked += CHECK_MILLISECONDS;
      quiet = 0;
    } else {
      quiet += CHECK_MILLISECONDS;
    }
    const hasSpoken = talked >= SHORTEST_SPEECH_MILLISECONDS;
    if (quiet >= (hasSpoken ? QUIET_MILLISECONDS : WAIT_FOR_SPEECH_MILLISECONDS)) finish();
  });
  const timer = setTimeout(finish, LONGEST_RECORDING_MILLISECONDS);
  recorder.ondataavailable = (event) => pieces.push(event.data);

  const result = new Promise<Blob | null>((resolve) => {
    recorder.onstop = () => {
      clearTimeout(timer);
      stopMeasuring();
      stream.getTracks().forEach((track) => track.stop());
      // The model invents words for silence, so a silent recording is never sent.
      const isUseful = !isCancelled && talked >= SHORTEST_SPEECH_MILLISECONDS;
      resolve(isUseful ? new Blob(pieces, { type: recorder.mimeType }) : null);
    };
  });
  recorder.start();
  return {
    result,
    finish,
    cancel: () => {
      isCancelled = true;
      finish();
    },
  };
}

export type Playback = {
  /** True when it was played to the end, and false when it was stopped. */
  finished: Promise<boolean>;
  stop: () => void;
};

/** Say something with Genie's voice, or with the browser's voice when no sound came. */
export async function play(speech: Speech): Promise<Playback> {
  tellPhone("playback");
  if (speech.audio) {
    try {
      return await playFile(speech.audio);
    } catch {
      // The file could not be read, so the browser says it instead.
    }
  }
  return playWithBrowser(speech);
}

async function playFile(base64: string): Promise<Playback> {
  const context = wakeSound();
  const bytes = Uint8Array.from(atob(base64), (letter) => letter.charCodeAt(0));
  const source = context.createBufferSource();
  source.buffer = await context.decodeAudioData(bytes.buffer);
  source.connect(context.destination);
  const stopMeasuring = measure(source, () => {});
  return watchPlayback(source.buffer.duration * 1000, (onEnd) => {
    source.onended = () => {
      stopMeasuring();
      onEnd();
    };
    source.start();
    return () => source.stop();
  });
}

function playWithBrowser({ text, spoken_language }: Speech): Playback {
  const locale = spoken_language === "hi" ? "hi-IN" : "en-IN";
  const guess = 1_500 + text.length * 90;
  return watchPlayback(guess, (onEnd) => {
    if (!("speechSynthesis" in window)) {
      onEnd();
      return () => {};
    }
    const words = new SpeechSynthesisUtterance(text);
    words.lang = locale;
    words.voice = speechSynthesis.getVoices().find((voice) => voice.lang.replace("_", "-") === locale) ?? null;
    words.onend = words.onerror = onEnd;
    speechSynthesis.speak(words);
    return () => speechSynthesis.cancel();
  });
}

/** Start a sound and find out how it ended. */
function watchPlayback(milliseconds: number, start: (onEnd: () => void) => () => void): Playback {
  let isStopped = false;
  let stopSound = () => {};
  const finished = new Promise<boolean>((resolve) => {
    const end = () => {
      clearTimeout(timer);
      resolve(!isStopped);
    };
    // Browsers sometimes forget to say that a sound has ended, for example after a phone call.
    const timer = setTimeout(end, milliseconds + 3_000);
    stopSound = start(end);
  });
  return {
    finished,
    stop: () => {
      isStopped = true;
      stopSound();
    },
  };
}
