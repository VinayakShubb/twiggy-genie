import { preload } from "react-dom";
import { AllergyMoment } from "@/components/marketing/AllergyMoment";
import { Cities } from "@/components/marketing/Cities";
import { Faq } from "@/components/marketing/Faq";
import { FinalCall } from "@/components/marketing/FinalCall";
import { Hero } from "@/components/marketing/Hero";
import { Moods } from "@/components/marketing/Moods";
import { OrderStory } from "@/components/marketing/OrderStory";
import { SmoothScroll } from "@/components/marketing/SmoothScroll";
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
  // The first chat in the hero is a spicy one.
  preload(getStillPicture(MOODS[1]), { as: "image", fetchPriority: "high" });
  return (
    <>
      <Hero />
      <OrderStory />
      <Moods />
      <AllergyMoment />
      <Cities />
      <Faq />
      <FinalCall />
      <SmoothScroll />
    </>
  );
}
