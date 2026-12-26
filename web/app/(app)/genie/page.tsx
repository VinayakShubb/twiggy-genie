"use client";

import { useRef, useState } from "react";
import { CartSidebar } from "@/components/CartPanel";
import { ChatGreeting } from "@/components/ChatGreeting";
import { ChatScroll } from "@/components/ChatScroll";
import { Conversation, getFeeling } from "@/components/Conversation";
import { FluidBackground, READING_GLOW } from "@/components/FluidBackground";
import { GenieBar } from "@/components/GenieBar";
import { GenieStatus } from "@/components/GenieStatus";
import { Icon } from "@/components/Icons";
import { MoodButtons, MoodStage } from "@/components/MoodStage";
import { VoicePanel } from "@/components/VoicePanel";
import { changeWithMotion } from "@/lib/changeWithMotion";
import { useChat } from "@/lib/chat";
import { useMood } from "@/lib/mood";
import { getReadingBackground, getSteps } from "@/lib/moods";
import { useSession } from "@/lib/session";
import { getPlace, goToPlace } from "@/lib/slides";
import { useVoiceAgent } from "@/lib/voiceAgent";
import { useWeatherLine } from "@/lib/weather";

/**
 * The main screen is Genie. It opens on the moods. Tapping the message box slides them away and leaves a short hello
 * in the middle. The first message sends Genie to the end of the chat, where it stays.
 * The message box is the same one all along, so it keeps its focus.
 */
export default function GeniePage() {
  const { messages, progress, steps, send, startOver } = useChat();
  const { session } = useSession();
  const { mood, moodIndex, setMoodIndex } = useMood();
  const [isChatOpen, setIsChatOpen] = useState(messages.length > 0);
  const [isTyping, setIsTyping] = useState(false);
  const voice = useVoiceAgent();
  const weatherLine = useWeatherLine(session.status === "logged-in" ? session.me.profile?.city : undefined);
  const isTalking = voice.phase !== "off";
  const slides = useRef<HTMLDivElement>(null);
  const hasMessages = messages.length > 0;
  const feeling = getFeeling(messages[messages.length - 1], isTyping);

  function showMood(index: number) {
    const place = Math.round(getPlace(slides.current!));
    goToPlace(slides.current!, place + getSteps(place, index), "smooth");
  }

  function openChat() {
    if (isChatOpen) return;
    changeWithMotion(() => {
      setIsChatOpen(true);
      window.scrollTo(0, 0);
    });
  }

  function startTalking() {
    voice.open();
    openChat();
  }

  function closeChat() {
    voice.close();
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

  return (
    <>
      <FluidBackground
        colors={isChatOpen ? getReadingBackground(mood) : mood.background}
        strength={isChatOpen ? READING_GLOW : 1}
      />
      <div
        className={
          isChatOpen
            ? "chat-screen page grid min-h-0 flex-1 grid-cols-1 grid-rows-[minmax(0,1fr)] gap-12 pt-3 md:pt-4 lg:grid-cols-[minmax(0,1fr)_372px]"
            : "flex flex-1 flex-col"
        }
      >
        <section
          className={`flex flex-1 flex-col ${
            isChatOpen
              ? "min-h-0 gap-2"
              : "justify-between gap-4 pt-4 md:justify-center md:gap-6 md:pt-5"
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
              {hasMessages ? (
                <ChatScroll newest={`${messages.length} ${progress} ${steps.length} ${isTalking}`}>
                  <Conversation />
                  {/* Genie stands after the last message and scrolls with it, so it never covers a button. */}
                  {!isTalking && <GenieStatus mood={mood} feeling={feeling} pokes={messages.length} progress={progress} />}
                </ChatScroll>
              ) : (
                !isTalking && <ChatGreeting mood={mood} feeling={feeling} weatherLine={weatherLine} />
              )}
            </>
          ) : (
            <MoodStage slides={slides} moodIndex={moodIndex} onMoodChange={setMoodIndex} onShow={showMood} />
          )}
          <div className={`flex flex-col gap-2 ${isChatOpen ? "mx-auto w-full max-w-3xl" : "page max-w-3xl"} ${isTalking && !hasMessages ? "flex-1" : ""}`}>
            {!isChatOpen && (
              // Its height is always there, so nothing jumps when the weather arrives.
              <p className="-mt-3 h-5 text-center text-[13px] leading-5 text-ink/80 sm:text-sm">
                {weatherLine && <span className="inline-block animate-[rise_.45s_both]">{weatherLine}</span>}
              </p>
            )}
            {!isChatOpen && (
              // The key replays the entrance when the ideas change.
              <div key={mood.name} className="flex animate-[rise_.45s_both] flex-wrap justify-center gap-2 pb-1">
                {mood.ideas.map((text) => (
                  <button key={text} className="chip" onClick={() => sendMessage(text)}>
                    {text}
                  </button>
                ))}
              </div>
            )}
            {isTalking ? (
              <VoicePanel voice={voice} mood={mood} feeling={feeling} progress={progress} isAlone={!hasMessages} />
            ) : (
              <>
                {voice.problem && (
                  <p role="alert" className="px-4 text-center text-sm">
                    {voice.problem}
                  </p>
                )}
                <GenieBar
                  placeholder={hasMessages ? "Reply to Genie" : "Tell Genie what you want"}
                  onSend={sendMessage}
                  onTalk={startTalking}
                  onOpen={openChat}
                  onTyping={setIsTyping}
                />
              </>
            )}
          </div>
          {!isChatOpen && <MoodButtons slides={slides} moodIndex={moodIndex} onShow={showMood} />}
        </section>
        {isChatOpen && <CartSidebar />}
      </div>
    </>
  );
}
