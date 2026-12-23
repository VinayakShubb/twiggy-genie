"use client";

import { useCallback, useEffect, useState } from "react";
import { callApi, getErrorMessage } from "./api";

type Loaded<Answer> = { path: string; answer?: Answer; problem?: string };

const REFRESH_SECONDS = 5;

/**
 * Load something from the backend when a screen opens.
 * `shouldRefresh` looks at each answer and says whether to load it again in a few seconds.
 */
export function useLoad<Answer>(path: string, shouldRefresh?: (answer: Answer) => boolean) {
  const [loaded, setLoaded] = useState<Loaded<Answer>>();
  const [reloadCount, setReloadCount] = useState(0);

  useEffect(() => {
    // Set when the user has moved on, so a slow old answer can't replace a newer one.
    let isOutdated = false;
    let timer: ReturnType<typeof setTimeout> | undefined;

    async function load() {
      try {
        const answer = await callApi<Answer>(path);
        if (isOutdated) return;
        setLoaded({ path, answer });
        if (shouldRefresh?.(answer)) timer = setTimeout(load, REFRESH_SECONDS * 1000);
      } catch (error) {
        if (isOutdated) return;
        // Keep showing the last good answer if a later refresh fails.
        const problem = getErrorMessage(error);
        setLoaded((last) => (last?.path === path ? { ...last, problem } : { path, problem }));
        if (shouldRefresh) timer = setTimeout(load, REFRESH_SECONDS * 1000);
      }
    }

    load();
    return () => {
      isOutdated = true;
      clearTimeout(timer);
    };
  }, [path, shouldRefresh, reloadCount]);

  const reload = useCallback(() => setReloadCount((count) => count + 1), []);
  const isCurrent = loaded?.path === path;
  return { answer: isCurrent ? loaded.answer : undefined, problem: isCurrent ? loaded.problem : undefined, reload };
}
