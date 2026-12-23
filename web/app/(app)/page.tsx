"use client";

import { useRef, useState } from "react";
import { CartSidebar } from "@/components/CartPanel";
import { ChatGreeting } from "@/components/ChatGreeting";
import { Conversation, getFeeling } from "@/components/Conversation";
import { FluidBackground } from "@/components/FluidBackground";
import { GenieBar } from "@/components/GenieBar";
import { GenieStatus } from "@/components/GenieStatus";
import { Icon } from "@/components/Icons";
import { MoodButtons, MoodStage } from "@/components/MoodStage";
import { changeWithMotion } from "@/lib/changeWithMotion";
import { useChat } from "@/lib/chat";
import { getFirstMood, getSteps, MOODS } from "@/lib/moods";

const REPLIES = ["Make it two", "Something less spicy", "Where is my order?"];
/** The background is dimmer behind the chat, where people read. */
const CHAT_GLOW = 0.42;

/**
 * The home screen is Genie. It opens on the moods. Tapping the message box slides them away and leaves a short hello
 * in the middle. The first message sends Genie down to the message box, where it stays during the chat.
 * The message box is the same one all along, so it keeps its focus.
 */
export default function HomePage() {
  const { messages, progress, send, startOver } = useChat();
  const [moodIndex, setMoodIndex] = useState(getFirstMood);
  const [isChatOpen, setIsChatOpen] = useState(messages.length > 0);
  const [isTyping, setIsTyping] = useState(false);
  const slides = useRef<HTMLDivElement>(null);
  const mood = MOODS[moodIndex];
  const hasMessages = messages.length > 0;
  const feeling = getFeeling(messages[messages.length - 1], isTyping);

  function showMood(index: number) {
    const { scrollLeft, clientWidth } = slides.current!;
    const place = Math.round(scrollLeft / clientWidth);
    slides.current!.scrollTo({ left: (place + getSteps(place, index)) * clientWidth, behavior: "smooth" });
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
      setIsChatOpen(false);
      window.scrollTo(0, 0);
    });
  }

  function sendMessage(text: string) {
    if (hasMessages && isChatOpen) {
      send(text);
      return;
    }
    // The first message moves Genie from the middle to the bottom.
    changeWithMotion(() => {
      setIsChatOpen(true);
      send(text);
    });
  }

  const chips = isChatOpen ? REPLIES : mood.ideas;
  const chipButtons = chips.map((text) => (
    <button key={text} className="chip" onClick={() => sendMessage(text)}>
      {text}
    </button>
  ));

  return (
    <>
      <FluidBackground colors={mood.background} strength={isChatOpen ? CHAT_GLOW : 1} />
      <div
        className={
          isChatOpen
            ? "page grid flex-1 grid-cols-1 gap-12 pt-3 md:pt-4 lg:grid-cols-[minmax(0,1fr)_372px] lg:items-start"
            : "flex flex-1 flex-col"
        }
      >
        <section
          className={`flex flex-1 flex-col gap-4 ${
            isChatOpen
              ? "h-full lg:min-h-[calc(100dvh-130px)]"
              : "justify-between pt-4 md:justify-center md:gap-6 md:pt-5"
          }`}
        >
          {isChatOpen ? (
            <>
              <div className="flex min-h-10 items-center justify-between">
                <button aria-label="Back to moods" onClick={closeChat} className="glass grid size-10 place-items-center rounded-full">
                  <Icon name="back" size={18} />
                </button>
                {hasMessages && (
                  <button className="chip" onClick={startOver} disabled={progress !== null}>
                    New chat
                  </button>
                )}
              </div>
              {hasMessages ? <Conversation /> : <ChatGreeting mood={mood} feeling={feeling} />}
            </>
          ) : (
            <MoodStage slides={slides} moodIndex={moodIndex} onMoodChange={setMoodIndex} onShow={showMood} />
          )}
          <div className={`flex flex-col gap-2 ${isChatOpen ? "sticky bottom-19 z-10 mx-auto w-full max-w-3xl pb-2 md:bottom-0 md:pb-3" : "page max-w-3xl"}`}>
            {isChatOpen && hasMessages && (
              <GenieStatus mood={mood} feeling={feeling} pokes={messages.length} progress={progress}>
                {chipButtons}
              </GenieStatus>
            )}
            {!isChatOpen && (
              // The key replays the entrance when the ideas change.
              <div key={mood.name} className="flex animate-[rise_.45s_both] flex-wrap justify-center gap-2 pb-1">
                {chipButtons}
              </div>
            )}
            <GenieBar
              placeholder={hasMessages ? "Reply to Genie" : "Tell Genie what you want"}
              onSend={sendMessage}
              onOpen={openChat}
              onTyping={setIsTyping}
            />
          </div>
          {!isChatOpen && <MoodButtons slides={slides} moodIndex={moodIndex} onShow={showMood} />}
        </section>
        {isChatOpen && <CartSidebar />}
      </div>
    </>
  );
}
