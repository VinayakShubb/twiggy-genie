/** The six moods on the home screen. Each one changes Genie's body, the colours and the ideas it offers. */

import type { Feeling } from "./genieFace";

/** Red, green and blue, each from 0 to 255. Numbers are easier to blend than "#6a3df0". */
export type Color = [number, number, number];

/** The background's bands of colour, from the outer edge to the middle. */
export type Background = [Color, Color, Color, Color];

export type Mood = {
  name: string;
  title: string;
  /** The dish on the mood's button. */
  picture: string;
  ideas: string[];
  feeling: Feeling;
  /** The picture of Genie's body. All bodies stand on the same line in a frame of 300 by 270. */
  body: string;
  /** Where the face goes on that body, and how big it is. */
  face: { y: number; scale: number };
  /** The colour of the big heading. */
  tint: string;
  background: Background;
  /** Genie's own colour, dark enough for white text. It is the glow on screens where people read. */
  glow: Color;
};

// The ideas name no meat or allergens, so they suit every diet.
export const MOODS: Mood[] = [
  {
    name: "Hungry",
    title: "What are you craving?",
    picture: "/dishes/veg-thali-coastal.webp",
    ideas: ["Something filling under ₹300", "Surprise me with dinner"],
    feeling: "happy",
    body: "/genie/hungry.webp",
    face: { y: 160, scale: 1 },
    tint: "#ffd27a",
    background: [[92, 40, 200], [240, 84, 60], [255, 178, 40], [255, 236, 170]],
    glow: [176, 80, 14],
  },
  {
    name: "Spicy",
    title: "How much heat today?",
    picture: "/dishes/kadai-paneer.webp",
    ideas: ["Something spicy under ₹300", "The spiciest dish near me"],
    feeling: "fierce",
    body: "/genie/spicy.webp",
    face: { y: 184, scale: 0.88 },
    tint: "#ffab8f",
    background: [[120, 14, 70], [232, 40, 44], [255, 122, 40], [255, 214, 120]],
    glow: [176, 30, 28],
  },
  {
    name: "Sweet",
    title: "Got a sweet tooth?",
    picture: "/dishes/gulab-jamun.webp",
    ideas: ["Show me desserts", "Something sweet under ₹200"],
    feeling: "cosy",
    body: "/genie/sweet.webp",
    face: { y: 172, scale: 0.95 },
    tint: "#ffb8dc",
    background: [[96, 50, 220], [226, 52, 140], [255, 140, 190], [190, 236, 255]],
    glow: [176, 48, 108],
  },
  {
    name: "Light",
    title: "Keeping it light?",
    picture: "/dishes/quinoa-salad.webp",
    ideas: ["Something light for lunch", "Show me healthy bowls"],
    feeling: "calm",
    body: "/genie/light.webp",
    face: { y: 182, scale: 0.88 },
    tint: "#cdf07c",
    background: [[20, 92, 60], [84, 160, 30], [70, 206, 190], [214, 250, 210]],
    glow: [62, 118, 24],
  },
  {
    name: "Late night",
    title: "Still awake?",
    picture: "/dishes/veg-hakka-noodles.webp",
    ideas: ["Something quick to eat", "A late night snack under ₹200"],
    feeling: "sleepy",
    body: "/genie/late-night.webp",
    face: { y: 172, scale: 1 },
    tint: "#b3b0ff",
    background: [[60, 44, 190], [96, 84, 240], [120, 190, 250], [96, 130, 40]],
    glow: [66, 84, 196],
  },
  {
    name: "Friends",
    title: "Feeding the whole gang?",
    picture: "/dishes/veg-dum-biryani.webp",
    ideas: ["Dinner for four under ₹1500", "Biryani for three"],
    feeling: "excited",
    body: "/genie/friends.webp",
    face: { y: 162, scale: 0.86 },
    tint: "#ffe066",
    background: [[150, 104, 10], [240, 96, 66], [255, 204, 64], [150, 130, 250]],
    glow: [146, 106, 12],
  },
];

/** The background for screens with text. A dim glow only shows the outer band, so all bands get Genie's colour. */
export function getReadingBackground({ glow }: Mood): Background {
  return [glow, glow, glow, glow];
}

/** Late at night the app opens on the sleepy mood, and on the hungry one the rest of the day. */
export function getFirstMood(): number {
  const hour = new Date().getHours();
  return hour >= 22 || hour < 5 ? 4 : 0;
}

/**
 * The moods three times in a row, so swiping past the last one shows the first one again. People are always in the
 * middle set. When they stop in another set, the screen jumps to the same mood in the middle, which nobody can see.
 */
export const MOOD_LOOP: Mood[] = [...MOODS, ...MOODS, ...MOODS];

/** Whether a place in the loop belongs to the first or last set, which only repeat the middle one. */
export function isCopy(place: number): boolean {
  return place < MOODS.length || place >= 2 * MOODS.length;
}

/** Steps from one place in the loop to another mood, going the shorter way round. Negative means to the left. */
export function getSteps(from: number, to: number): number {
  const count = MOODS.length;
  const stepsRight = (((to - from) % count) + count) % count;
  return stepsRight > count / 2 ? stepsRight - count : stepsRight;
}

/** A photo of Genie in this mood, face included. The pictures of the body alone are what the living Genie is drawn with. */
export function getStillPicture(mood: Mood): string {
  return mood.body.replace("/genie/", "/genie/still/");
}
