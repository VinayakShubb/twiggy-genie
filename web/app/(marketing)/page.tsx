import { preload } from "react-dom";
import { Cities } from "@/components/marketing/Cities";
import { Faq } from "@/components/marketing/Faq";
import { FinalCall } from "@/components/marketing/FinalCall";
import { Hero } from "@/components/marketing/Hero";
import { HowItWorks } from "@/components/marketing/HowItWorks";
import { LaterSection } from "@/components/marketing/LaterSection";
import { MenuInNumbers } from "@/components/marketing/MenuInNumbers";
import { PeopleAsk } from "@/components/marketing/PeopleAsk";
import { SafetyPromise } from "@/components/marketing/SafetyPromise";
import { SmoothScroll } from "@/components/marketing/SmoothScroll";
import { Specialities } from "@/components/marketing/Specialities";
import { VoiceShowcase } from "@/components/marketing/VoiceShowcase";
import { getStillPicture, MOODS } from "@/lib/moods";
import { buildMetadata } from "@/lib/site";

const TITLE = "Twiggy: tell Genie what you feel like eating";

export const metadata = {
  ...buildMetadata(
    TITLE,
    "Say what you feel like, in your own words. Genie finds dishes that fit your taste, diet and budget, and orders once you say yes.",
    "/",
  ),
  // The name is already in this title, so the layout must not add it again.
  title: { absolute: TITLE },
};

/** The home page of the public site. People who are logged in see it too, with a button that takes them back to Genie. */
export default function LandingPage() {
  preload(getStillPicture(MOODS[0]), { as: "image", fetchPriority: "high" });
  return (
    <>
      <Hero />
      <LaterSection>
        <MenuInNumbers />
      </LaterSection>
      <LaterSection>
        <HowItWorks />
      </LaterSection>
      <LaterSection>
        <Specialities />
      </LaterSection>
      <LaterSection>
        <VoiceShowcase />
      </LaterSection>
      <LaterSection>
        <SafetyPromise />
      </LaterSection>
      <LaterSection>
        <PeopleAsk />
      </LaterSection>
      <LaterSection>
        <Cities />
      </LaterSection>
      <LaterSection>
        <Faq />
      </LaterSection>
      <LaterSection>
        <FinalCall />
      </LaterSection>
      <SmoothScroll />
    </>
  );
}
