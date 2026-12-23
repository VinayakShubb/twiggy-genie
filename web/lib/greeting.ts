/** What Genie says before the first message. It depends on the time of day. */

const GREETINGS = [
  { fromHour: 0, text: "Hello, night owl" },
  { fromHour: 5, text: "Good morning" },
  { fromHour: 11, text: "Lunch time?" },
  { fromHour: 16, text: "Chai o'clock" },
  { fromHour: 19, text: "What's for dinner?" },
  { fromHour: 23, text: "Hello, night owl" },
];

export function getGreeting(hour = new Date().getHours()): string {
  return GREETINGS.findLast(({ fromHour }) => hour >= fromHour)!.text;
}
