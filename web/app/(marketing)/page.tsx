import { GenieButton } from "@/components/marketing/GenieButton";
import { buildMetadata, TAGLINE } from "@/lib/site";

export const metadata = buildMetadata("Twiggy: tell Genie what you feel like eating", TAGLINE, "/");

export default function LandingPage() {
  return (
    <section className="site-width flex flex-col items-start gap-6 py-24">
      <h1 className="font-display text-4xl font-bold">Hungry? Just tell Genie.</h1>
      <GenieButton />
    </section>
  );
}
