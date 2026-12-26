"use client";

import { useEffect, useState } from "react";

/** The one word that matters for food. The server accepts only these, see Weather in schemas.py. */
export type WeatherKind = "rainy" | "hot" | "cool" | "pleasant";
type Weather = { city: string; kind: WeatherKind; temperature: number; askAgainAt: number };

/** The middle of each city. The weather service never gets the user's address. */
const CITY_CENTRES: Record<string, [latitude: number, longitude: number]> = {
  Bengaluru: [12.97, 77.59],
  Mumbai: [19.06, 72.88],
  Delhi: [28.62, 77.21],
  Hyderabad: [17.39, 78.48],
  Chennai: [13.07, 80.27],
  Pune: [18.51, 73.87],
};

const UPDATE_MILLISECONDS = 30 * 60 * 1000;
const RETRY_MILLISECONDS = 5 * 60 * 1000;
const MAX_WAIT_MILLISECONDS = 5000;

const HOT_FROM = 32;
const COOL_UP_TO = 20;

/** The last answer. Kept outside the screen, so coming back to Genie doesn't ask again. */
let saved: Weather | null = null;

/** The service describes the sky with a number. These mean drizzle, rain, showers and thunderstorms. */
function isRain(skyCode: number): boolean {
  return (skyCode >= 51 && skyCode <= 67) || (skyCode >= 80 && skyCode <= 82) || skyCode >= 95;
}

/** Ask Open-Meteo, a free weather service. The browser asks, because the service limits each internet address. */
async function askWeatherService(city: string): Promise<Weather> {
  const [latitude, longitude] = CITY_CENTRES[city];
  const response = await fetch(
    `https://api.open-meteo.com/v1/forecast?latitude=${latitude}&longitude=${longitude}&current=temperature_2m,weather_code`,
    { signal: AbortSignal.timeout(MAX_WAIT_MILLISECONDS), referrerPolicy: "no-referrer" },
  );
  if (!response.ok) throw new Error("The weather service gave no answer.");
  const { current } = (await response.json()) as { current: { temperature_2m: number; weather_code: number } };
  const temperature = Math.round(current.temperature_2m);
  let kind: WeatherKind = "pleasant";
  if (isRain(current.weather_code)) kind = "rainy";
  else if (temperature >= HOT_FROM) kind = "hot";
  else if (temperature <= COOL_UP_TO) kind = "cool";
  return { city, kind, temperature, askAgainAt: Date.now() + UPDATE_MILLISECONDS };
}

function describeWeather({ city, kind, temperature }: Weather): string {
  switch (kind) {
    case "rainy":
      return `Raining in ${city}, ${temperature}°. Something hot and crispy?`;
    case "hot":
      return `${temperature}° in ${city}. Something light and cool?`;
    case "cool":
      return `A cool ${temperature}° in ${city}. Something warm and filling?`;
    case "pleasant":
      return `${temperature}° in ${city}. Nice weather for any craving.`;
  }
}

/** The weather to send along with a message, so Genie can suggest food that suits it. */
export function getSavedWeather(): WeatherKind | undefined {
  return saved?.kind;
}

/** One line about the weather in the user's city. Null until it is known, and when it can't be found. */
export function useWeatherLine(city: string | undefined): string | null {
  const [weather, setWeather] = useState<Weather | null>(null);

  useEffect(() => {
    if (!city || !(city in CITY_CENTRES)) return;
    let isGone = false;
    let timer: ReturnType<typeof setTimeout>;
    async function update() {
      if (saved?.city !== city || saved!.askAgainAt <= Date.now()) {
        // Old weather could be wrong. Without any, the screen simply shows no line.
        saved = null;
        const answer = await askWeatherService(city!).catch(() => null);
        if (isGone) return;
        saved = answer;
      }
      setWeather(saved);
      timer = setTimeout(update, saved ? saved.askAgainAt - Date.now() : RETRY_MILLISECONDS);
    }
    update();
    return () => {
      isGone = true;
      clearTimeout(timer);
    };
  }, [city]);

  return weather && describeWeather(weather);
}
