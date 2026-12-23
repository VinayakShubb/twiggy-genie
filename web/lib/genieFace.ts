/** Genie's feelings, written as numbers. Moving smoothly from one set to another is what makes the face feel alive. */

export type Face = {
  /** Half the height of an open eye. */
  eyeHeight: number;
  /** 0 is an open eye, 1 is a happy arch, and -1 is a sleepy lid. */
  eyeArch: number;
  /** Degrees. Above 0 the eyes lean in and look fierce, below 0 they look worried. */
  eyeTilt: number;
  /** From -1, sad, to 1, happy. */
  smile: number;
  /** From 0, closed, to 1, wide open. */
  mouthOpen: number;
  /** Where the eyes look. Above 0 is down. */
  lookY: number;
  /** How pink the cheeks are, from 0 to 1. */
  blush: number;
  /** How much the body hops, from 0 to 1. */
  hop: number;
};

const CALM: Face = { eyeHeight: 13, eyeArch: 0, eyeTilt: 0, smile: 0.6, mouthOpen: 0, lookY: 0, blush: 0, hop: 0 };

/** Each feeling only lists what differs from a calm face. */
export const FACES = {
  calm: CALM,
  happy: { ...CALM, smile: 0.9, mouthOpen: 0.45 },
  fierce: { ...CALM, eyeHeight: 11, eyeTilt: 20, smile: 0.8, mouthOpen: 0.35 },
  cosy: { ...CALM, eyeArch: 1, smile: 0.9, mouthOpen: 0.2, blush: 1 },
  sleepy: { ...CALM, eyeArch: -1, smile: 0.35, mouthOpen: 0.15 },
  excited: { ...CALM, eyeHeight: 17, smile: 1, mouthOpen: 1, hop: 0.6 },
  listening: { ...CALM, eyeHeight: 16, smile: 0.5, lookY: 0.9 },
  thinking: { ...CALM, eyeHeight: 12, smile: -0.1, lookY: -1 },
  proud: { ...CALM, eyeArch: 1, smile: 1, mouthOpen: 0.6 },
  overjoyed: { ...CALM, eyeArch: 1, smile: 1, mouthOpen: 1, blush: 1, hop: 1 },
  worried: { ...CALM, eyeTilt: -20, smile: -0.8, lookY: 0.2 },
  surprised: { ...CALM, eyeHeight: 21, smile: -0.35, mouthOpen: 0.9 },
} satisfies Record<string, Face>;

export type Feeling = keyof typeof FACES;
