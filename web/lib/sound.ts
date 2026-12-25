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
  /** The user said thank you or bye, so the conversation ends after this. */
  is_goodbye?: boolean;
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
/** Stopping Genie takes clearer and longer speech, so that a cough, a noise or its own echo doesn't do it. */
const TALK_OVER_MILLISECONDS = 300;
const LOWEST_TALK_OVER_LEVEL = 0.03;
/** The browser removes most of Genie's voice from the microphone. What is left stays below this share of it. */
const ECHO_SHARE = 0.5;
/** How much sound from before the first loud moment is kept, so the first word isn't cut. */
const KEEP_BEFORE_MILLISECONDS = 500;
/** Genie's last question is about this long. Whoever answers during it has heard the total. */
const LAST_QUESTION_MILLISECONDS = 1_500;
/** Genie's voice is raised this much. The limiter then holds back the loudest parts, so it never crackles. */
const VOICE_BOOST = 3;
const AFTER_LIMITER = 0.95;

let audio: AudioContext | null = null;
let loudness = 0;
/** How loud Genie's own voice is. It falls slowly, because its echo arrives a little later. */
let genieLevel = 0;
let isGenieTalking = false;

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

/**
 * Phones turn the sound down while the microphone is on, as in a phone call. So there it stays closed while Genie
 * talks, and a tap interrupts Genie. A finger is the main pointer on phones and tablets, but not on laptops.
 */
export function canTalkOver(): boolean {
  return !("audioSession" in navigator) && !window.matchMedia("(pointer: coarse)").matches;
}

/** Makes a sound louder. Returns the end of the chain, so that its level can be measured. */
function playLouder(source: AudioNode, context: AudioContext): AudioNode {
  const boost = new GainNode(context, { gain: VOICE_BOOST });
  const limiter = new DynamicsCompressorNode(context, { threshold: -12, knee: 6, ratio: 20, attack: 0.002, release: 0.15 });
  const last = new GainNode(context, { gain: AFTER_LIMITER });
  source.connect(boost).connect(limiter).connect(last).connect(context.destination);
  return last;
}

/** Measure a sound many times a second. Returns the function that stops it. */
function measure(source: AudioNode, onLevel: (level: number) => void): () => void {
  const meter = wakeSound().createAnalyser();
  source.connect(meter);
  const wave = new Float32Array(meter.fftSize);
  const timer = setInterval(() => {
    meter.getFloatTimeDomainData(wave);
    const level = Math.sqrt(wave.reduce((sum, point) => sum + point * point, 0) / wave.length);
    onLevel(level);
  }, CHECK_MILLISECONDS);
  return () => {
    clearInterval(timer);
    source.disconnect(meter);
    loudness = 0;
  };
}

/** Speech is far below the maximum, so it is raised to use the whole range from 0 to 1. */
function showLoudness(level: number): void {
  loudness = Math.min(1, level * 5);
}

export type Recording = {
  /** What was recorded, or null when nobody spoke or it was cancelled. */
  result: Promise<Blob | null>;
  finish: () => void;
  cancel: () => void;
  /** Genie has finished, so from now on it is a normal recording. */
  takeTurn: () => void;
};

/**
 * Listen until the user stops talking. With `onTalkOver` it starts while Genie is still talking, and calls it as soon
 * as the user clearly talks over Genie.
 */
export async function startRecording(onTalkOver?: () => void): Promise<Recording> {
  tellPhone("play-and-record");
  const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
  let isUsersTurn = !onTalkOver;
  let recordedFor = 0;
  let room = LOWEST_SPEECH_LEVEL / LOUDER_THAN_ROOM;
  let talked = 0;
  let quiet = 0;
  let isCancelled = false;

  let pieces: Blob[] = [];
  let end = () => {};
  let timer: ReturnType<typeof setTimeout> | undefined;

  const startRecorder = () => {
    const next = new MediaRecorder(stream);
    // An older recorder that was replaced must not add its sound or end the recording.
    next.ondataavailable = (event) => next === recorder && pieces.push(event.data);
    next.onstop = () => next === recorder && end();
    next.start();
    return next;
  };
  let recorder: MediaRecorder;

  /** Forget the sound so far. A recording can't be cut later, so a fresh one replaces it. */
  const startAgain = () => {
    const old = recorder;
    recorder = startRecorder();
    pieces = [];
    recordedFor = 0;
    old.stop();
  };
  const finish = () => {
    if (recorder.state === "recording") recorder.stop();
  };
  const takeTurn = () => {
    if (isUsersTurn && timer) return;
    // Genie's last words may still echo in the recording, and must not be read as the user's.
    if (!isUsersTurn && talked === 0) startAgain();
    isUsersTurn = true;
    quiet = 0;
    timer = setTimeout(finish, LONGEST_RECORDING_MILLISECONDS);
  };
  /** While Genie talks: wait for clear speech, and keep only the last moment of sound. */
  const watchForTalkOver = (level: number) => {
    const needed = Math.max(LOWEST_TALK_OVER_LEVEL, room * LOUDER_THAN_ROOM, genieLevel * ECHO_SHARE);
    talked = Math.max(0, talked + (level > needed ? CHECK_MILLISECONDS : -CHECK_MILLISECONDS));
    recordedFor += CHECK_MILLISECONDS;
    if (talked >= TALK_OVER_MILLISECONDS) {
      takeTurn();
      onTalkOver?.();
    } else if (talked === 0 && recordedFor >= KEEP_BEFORE_MILLISECONDS) {
      startAgain();
    }
  };
  const stopMeasuring = measure(wakeSound().createMediaStreamSource(stream), (level) => {
    // The quietest moment tells how noisy the room is. It rises slowly, in case a fan is switched on.
    room = Math.min(level, room * 1.005);
    if (!isUsersTurn) return watchForTalkOver(level);
    if (!isGenieTalking) showLoudness(level);
    if (level > Math.max(LOWEST_SPEECH_LEVEL, room * LOUDER_THAN_ROOM)) {
      talked += CHECK_MILLISECONDS;
      quiet = 0;
    } else {
      quiet += CHECK_MILLISECONDS;
    }
    const hasSpoken = talked >= SHORTEST_SPEECH_MILLISECONDS;
    if (quiet >= (hasSpoken ? QUIET_MILLISECONDS : WAIT_FOR_SPEECH_MILLISECONDS)) finish();
  });

  const result = new Promise<Blob | null>((resolve) => {
    end = () => {
      clearTimeout(timer);
      stopMeasuring();
      stream.getTracks().forEach((track) => track.stop());
      // The model invents words for silence, so a silent recording is never sent.
      const isUseful = !isCancelled && talked >= SHORTEST_SPEECH_MILLISECONDS;
      resolve(isUseful ? new Blob(pieces, { type: recorder.mimeType }) : null);
    };
  });
  recorder = startRecorder();
  if (isUsersTurn) takeTurn();
  return {
    result,
    finish,
    takeTurn,
    cancel: () => {
      isCancelled = true;
      finish();
    },
  };
}

export type Playback = {
  /** True when it was played to the end or stopped during the last question, and false when it was stopped earlier. */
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
  const louder = playLouder(source, context);
  isGenieTalking = true;
  const stopMeasuring = measure(louder, (level) => {
    genieLevel = Math.max(level, genieLevel * 0.85);
    showLoudness(level);
  });
  return watchPlayback(source.buffer.duration * 1000, (onEnd) => {
    source.onended = () => {
      stopMeasuring();
      isGenieTalking = false;
      genieLevel = 0;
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
  const startedAt = performance.now();
  let isCutShort = false;
  let stopSound = () => {};
  const finished = new Promise<boolean>((resolve) => {
    const end = () => {
      clearTimeout(timer);
      resolve(!isCutShort);
    };
    // Browsers sometimes forget to say that a sound has ended, for example after a phone call.
    const timer = setTimeout(end, milliseconds + 3_000);
    stopSound = start(end);
  });
  return {
    finished,
    stop: () => {
      isCutShort = performance.now() - startedAt < milliseconds - LAST_QUESTION_MILLISECONDS;
      stopSound();
    },
  };
}
