import { preload } from "react-dom";
import { AccountFrame } from "@/components/marketing/AccountFrame";
import { MOODS } from "@/lib/moods";

export default function AccountLayout({ children }: { children: React.ReactNode }) {
  // Genie reacts to the form here, so everything it needs is fetched at once.
  preload(MOODS[0].body, { as: "image" });
  return <AccountFrame>{children}</AccountFrame>;
}
