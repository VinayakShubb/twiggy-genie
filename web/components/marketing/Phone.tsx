import { Icon } from "@/components/Icons";

/** A phone. Everything on it is a picture of the app, so nothing can be pressed and screen readers skip it. */
export function Phone({ children }: { children: React.ReactNode }) {
  return (
    <div aria-hidden="true" className="phone">
      <div className="phone-screen">
        {children}
        <div className="phone-status absolute inset-x-0 top-0 flex h-12 items-center justify-between px-7 text-sm font-semibold">
          <span>8:47</span>
          <span className="absolute top-2.5 left-1/2 h-7 w-24 -translate-x-1/2 rounded-full bg-black" />
          <span className="h-3 w-6 rounded-[4px] border-[1.5px] border-ink/60 p-[1.5px]">
            <span className="block h-full w-3/4 rounded-[1.5px] bg-ink" />
          </span>
        </div>
      </div>
    </div>
  );
}

/** The chat screen of the app: the buttons at the top, the messages and the box to write in. */
export function ChatScreen({ children, className = "" }: { children?: React.ReactNode; className?: string }) {
  return (
    <div className={`phone-chat absolute inset-0 flex flex-col px-4 pt-14 pb-5 ${className}`}>
      <div className="phone-buttons flex items-center justify-between">
        <span className="glass grid size-10 place-items-center rounded-full">
          <Icon name="back" size={18} />
        </span>
        <span className="glass flex min-h-9 items-center rounded-full px-3.5 text-sm font-medium">New chat</span>
      </div>
      <div className="min-h-0 flex-1 pt-5">{children}</div>
      <div className="phone-input glass flex items-center gap-1 rounded-full p-1.5">
        <span className="flex-1 px-4 text-[#c4c4cf]">Reply to Genie</span>
        <span className="grid size-10 place-items-center">
          <Icon name="mic" size={20} />
        </span>
        <span className="grid size-10 place-items-center rounded-full bg-brand text-white">
          <Icon name="send" size={20} />
        </span>
      </div>
    </div>
  );
}

/** What the user says, in the same bubble as in the app (see ChatMessage.tsx). */
export function UserBubble({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <p className={`ml-auto w-fit rounded-3xl bg-brand px-4 py-2.5 text-white ${className}`}>{children}</p>;
}

/** Three dots while Genie is thinking. */
export function TypingDots() {
  return (
    <span className="flex gap-1.5 py-2">
      {[0, 1, 2].map((dot) => (
        <span key={dot} style={{ animationDelay: `${dot * 0.16}s` }} className="typing-dot size-2.5 rounded-full bg-ink/70" />
      ))}
    </span>
  );
}
