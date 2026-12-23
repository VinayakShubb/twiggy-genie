"use client";

import { useRef, useState } from "react";
import { CartSidebar } from "@/components/CartPanel";
import { Conversation, getFeeling } from "@/components/Conversation";
import { FluidBackground } from "@/components/FluidBackground";
import { GenieBar } from "@/components/GenieBar";
import { GenieStatus } from "@/components/GenieStatus";
import { MoodButtons, MoodStage } from "@/components/MoodStage";
import { changeWithMotion } from "@/lib/changeWithMotion";
import { useChat } from "@/lib/chat";
import { getFirstMood, MOODS } from "@/lib/moods";

const REPLIES = ["Make it two", "Something less spicy", "Where is my order?"];
/** The background is dimmer behind the chat, where people read. */
const CHAT_GLOW = 0.42;

/**
 * The home screen is Genie. It opens on the moods. Tapping the message box slides them away, the big Genie shrinks
 * to a small one at the bottom, and the chat starts. The message box is the same one all along, so it keeps its focus.
 */
export default function HomePage() {
  const { messages, progress, send, startOver } = useChat();
  const [moodIndex, setMoodIndex] = useState(getFirstMood);
  const [isChatOpen, setIsChatOpen] = useState(messages.length > 0);
  const [isTyping, setIsTyping] = useState(false);
  const slides = useRef<HTMLDivElement>(null);
  const mood = MOODS[moodIndex];

  function showMood(index: number) {
    slides.current!.scrollTo({ left: index * slides.current!.clientWidth, behavior: "smooth" });
  }

  function openChat() {
    if (isChatOpen) return;
    changeWithMotion(() => {
      setIsChatOpen(true);
      window.scrollTo(0, 0);
    });
  }

  function closeChat() {
    changeWithMotion(() => {
      startOver();
      setIsChatOpen(false);
      window.scrollTo(0, 0);
    });
  }

  function sendIdea(idea: string) {
    openChat();
    send(idea);
  }

  const chips = isChatOpen && messages.length > 0 ? REPLIES : mood.ideas;
  const chipButtons = chips.map((text) => (
    <button key={text} className="chip" onClick={() => sendIdea(text)}>
      {text}
    </button>
  ));

  return (
    <>
      <FluidBackground colors={mood.background} strength={isChatOpen ? CHAT_GLOW : 1} />
      <div
        className={
          isChatOpen
            ? "page grid flex-1 grid-cols-1 gap-12 pt-4 lg:grid-cols-[minmax(0,1fr)_372px] lg:items-start"
            : "flex flex-1 flex-col"
        }
      >
        <section
          className={`flex flex-1 flex-col gap-4 ${
            isChatOpen
              ? "h-full min-h-[calc(100dvh-180px)] lg:min-h-[calc(100dvh-130px)]"
              : "justify-between pt-4 md:justify-center md:gap-6 md:pt-5"
          }`}
        >
          {isChatOpen ? (
            <Conversation onClose={closeChat} />
          ) : (
            <MoodStage slides={slides} moodIndex={moodIndex} onMoodChange={setMoodIndex} onShow={showMood} />
          )}
          <div className={`flex flex-col gap-2 ${isChatOpen ? "sticky bottom-22 z-10 pb-3 md:bottom-0" : "page max-w-3xl"}`}>
            {isChatOpen ? (
              <GenieStatus
                mood={mood}
                feeling={getFeeling(messages[messages.length - 1], isTyping)}
                pokes={messages.length}
                progress={progress}
              >
                {chipButtons}
              </GenieStatus>
            ) : (
              // The key replays the entrance when the ideas change.
              <div key={mood.name} className="flex animate-[rise_.45s_both] flex-wrap justify-center gap-2 pb-1">
                {chipButtons}
              </div>
            )}
            <GenieBar
              placeholder={isChatOpen ? "Message Genie" : "Tell Genie what you want"}
              onOpen={openChat}
              onTyping={setIsTyping}
            />
          </div>
          {!isChatOpen && <MoodButtons moodIndex={moodIndex} onShow={showMood} />}
        </section>
        {isChatOpen && <CartSidebar />}
      </div>
    </>
  );
}
