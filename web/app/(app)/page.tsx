"use client";

import { useEffect, useState } from "react";
import { Conversation } from "@/components/Conversation";
import { FluidBackground } from "@/components/FluidBackground";
import { MoodStage } from "@/components/MoodStage";
import { useChat } from "@/lib/chat";
import { getFirstMood, MOODS } from "@/lib/moods";

/** The home screen is Genie. It shows the moods first, and the conversation once there is one. */
export default function HomePage() {
  const { messages } = useChat();
  const [moodIndex, setMoodIndex] = useState(getFirstMood);
  const mood = MOODS[moodIndex];
  const hasConversation = messages.length > 0;

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [hasConversation]);

  return (
    <>
      <FluidBackground colors={mood.background} />
      {hasConversation ? (
        <Conversation mood={mood} />
      ) : (
        <MoodStage moodIndex={moodIndex} onMoodChange={setMoodIndex} />
      )}
    </>
  );
}
