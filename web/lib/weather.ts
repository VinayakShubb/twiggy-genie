"use client";

import { useEffect, useState } from "react";
import { callApi } from "./api";

type Weather = { city: string; kind: "rainy" | "hot" | "cool" | "pleasant"; temperature: number };

/** The server keeps the weather for the same times, so asking more often would change nothing. */
const MINUTES_BETWEEN_UPDATES = 30;
const MINUTES_BEFORE_RETRY = 5;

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

/** One line about the weather in the user's city. Null until it is known, and when it can't be found. */
export function useWeatherLine(): string | null {
  const [line, setLine] = useState<string | null>(null);

  useEffect(() => {
    let isGone = false;
    let timer: ReturnType<typeof setTimeout>;
    async function update() {
      // Without the weather, the screen simply looks as it always did.
      const weather = await callApi<Weather | null>("/api/me/weather").catch(() => null);
      if (isGone) return;
      setLine(weather && describeWeather(weather));
      timer = setTimeout(update, (weather ? MINUTES_BETWEEN_UPDATES : MINUTES_BEFORE_RETRY) * 60 * 1000);
    }
    update();
    return () => {
      isGone = true;
      clearTimeout(timer);
    };
  }, []);

  return line;
}
