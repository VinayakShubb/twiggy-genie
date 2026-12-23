/** The six moods on the home screen. Each one changes Genie's shape, the colours and the ideas it offers. */

import type { Feeling } from "./genieFace";

/** Red, green and blue, each from 0 to 255. Numbers are easier to blend than "#6a3df0". */
export type Color = [number, number, number];

export type Mood = {
  name: string;
  title: string;
  picture: string;
  ideas: string[];
  feeling: Feeling;
  body: Color;
  background: [Color, Color, Color];
  /** How far Genie's edge is from its middle in each direction. 0 is straight up, and 1 is a plain circle. */
  shape: (angle: number) => number;
};

// The ideas name no meat or allergens, so they suit every diet.
export const MOODS: Mood[] = [
  {
    name: "Hungry",
    title: "What are you craving?",
    picture: "thali",
    ideas: ["Something filling under ₹300", "Surprise me with dinner"],
    feeling: "happy",
    body: [255, 176, 32],
    background: [[118, 48, 245], [62, 14, 150], [172, 52, 232]],
    shape: (angle) => 1 - 0.05 * Math.cos(2 * angle),
  },
  {
    name: "Spicy",
    title: "How much heat today?",
    picture: "meatcurry",
    ideas: ["Something spicy under ₹300", "The spiciest dish near me"],
    feeling: "fierce",
    body: [255, 107, 53],
    background: [[196, 24, 52], [110, 8, 48], [214, 74, 12]],
    shape: (angle) => 0.94 + 0.42 * Math.exp(-(((angle - 0.12) / 0.34) ** 2)),
  },
  {
    name: "Sweet",
    title: "Got a sweet tooth?",
    picture: "gulab",
    ideas: ["Show me desserts", "Something sweet under ₹200"],
    feeling: "cosy",
    body: [255, 158, 199],
    background: [[196, 30, 110], [104, 18, 110], [160, 40, 190]],
    shape: (angle) => 0.95 + 0.11 * Math.abs(Math.cos(3.5 * angle)),
  },
  {
    name: "Light",
    title: "Keeping it light?",
    picture: "salad",
    ideas: ["Something light for lunch", "Show me healthy bowls"],
    feeling: "calm",
    body: [168, 224, 95],
    background: [[10, 118, 84], [6, 62, 72], [40, 130, 50]],
    shape: (angle) => 1 - 0.19 * Math.cos(angle) + 0.05 * Math.cos(2 * angle),
  },
  {
    name: "Late night",
    title: "Still awake?",
    picture: "noodles",
    ideas: ["Something quick to eat", "A late night snack under ₹200"],
    feeling: "sleepy",
    body: [157, 187, 255],
    background: [[36, 52, 170], [18, 18, 84], [70, 50, 190]],
    shape: (angle) => 1 - 0.17 * Math.cos(2 * angle) - 0.05 * Math.cos(angle),
  },
  {
    name: "Friends",
    title: "Feeding the whole gang?",
    picture: "biryani",
    ideas: ["Dinner for four under ₹1500", "Biryani for three"],
    feeling: "excited",
    body: [255, 212, 59],
    background: [[176, 30, 124], [92, 24, 180], [200, 70, 24]],
    shape: (angle) => 0.98 + 0.12 * Math.cos(5 * angle),
  },
];

/** Late at night the app opens on the sleepy mood, and on the hungry one the rest of the day. */
export function getFirstMood(): number {
  const hour = new Date().getHours();
  return hour >= 22 || hour < 5 ? 4 : 0;
}
