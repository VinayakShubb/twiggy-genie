"use client";

import { useEffect, useRef } from "react";

type Props = {
  children: React.ReactNode;
  /** The view moves to the newest message when this changes. */
  newest: string;
};

/** The part of the chat that scrolls. The message box is below it, so it never moves. */
export function ChatScroll({ children, newest }: Props) {
  const area = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const scrollToEnd = () => area.current?.scrollTo({ top: area.current.scrollHeight });
    scrollToEnd();
    // Phones make the page taller once their keyboard has closed, so check again when that is over.
    const timer = setTimeout(scrollToEnd, 350);
    return () => clearTimeout(timer);
  }, [newest]);

  return (
    <div ref={area} className="chat-scroll flex min-h-0 flex-1 flex-col overflow-y-auto overscroll-contain">
      <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-4 px-1 pt-3 pb-4">{children}</div>
    </div>
  );
}
