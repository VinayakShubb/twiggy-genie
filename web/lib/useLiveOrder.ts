"use client";

import { useEffect, useState } from "react";
import { sendRequest } from "./api";
import { readEvents } from "./sse";
import type { Order } from "./types";

const SECONDS_BEFORE_RETRY = 5;

export function isFinished(order: Order): boolean {
  return order.status === "DELIVERED" || order.status === "CANCELLED";
}

/** Follow an order: the server pushes each new status until it is delivered or cancelled. */
export function useLiveOrder(order: Order, isFollowed: boolean): Order {
  const [latest, setLatest] = useState(order);
  const shouldListen = isFollowed && !isFinished(order);

  useEffect(() => {
    if (!shouldListen) return;
    const connection = new AbortController();
    let isStopped = false;

    async function listen() {
      while (!isStopped) {
        try {
          const response = await sendRequest(`/api/orders/${order.id}/events`, "GET", undefined, connection.signal);
          for await (const event of readEvents(response)) {
            if (isStopped) return;
            const news = event.details as Order;
            setLatest(news);
            if (isFinished(news)) return;
          }
        } catch {
          // The connection was cut. The last known status stays on the screen.
        }
        // A proxy may end a long connection, so connect again after a short rest.
        await new Promise((resolve) => setTimeout(resolve, SECONDS_BEFORE_RETRY * 1000));
      }
    }

    listen();
    return () => {
      isStopped = true;
      connection.abort();
    };
  }, [order.id, shouldListen]);

  return latest;
}
