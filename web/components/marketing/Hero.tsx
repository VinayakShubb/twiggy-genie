import { Suspense } from "react";
import { CurledJ, Underline } from "./Doodles";
import { GenieButton } from "./GenieButton";
import { HeroChat } from "./HeroChat";
import { Magnetic } from "./Magnetic";
import { MouseGlow } from "./MouseGlow";
import { ChatScreen, Phone } from "./Phone";

const WORDS = [
  <>
    Aa
    <CurledJ />
  </>,
  "kya",
  "khaoge?",
];

/** The first screen: one question in huge letters, and the app already answering it on a phone. */
export function Hero() {
  return (
    <section className="hero">
      <MouseGlow />
      {/* Every word waits behind its own edge and slides up, one after another. */}
      <h1 lang="hi-Latn" className="hero-title">
        {WORDS.map((word, index) => (
          <span key={index} className="relative">
            <span className="hero-word">
              <span style={{ animationDelay: `${index * 0.13}s` }}>{word}</span>
            </span>{" "}
            {index === WORDS.length - 1 && <Underline className="hero-underline" />}
          </span>
        ))}
      </h1>
      <Magnetic className="hero-button">
        <GenieButton className="min-h-15! px-8! text-lg" />
      </Magnetic>
      <div className="hero-phone">
        <Phone>
          <ChatScreen />
        </Phone>
        {/* On its own, so the button works before the moving parts are ready. */}
        <Suspense>
          <HeroChat />
        </Suspense>
      </div>
    </section>
  );
}
