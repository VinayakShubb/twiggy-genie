import Link from "next/link";
import { LegalPage, type LegalSection } from "@/components/marketing/LegalPage";
import { buildMetadata } from "@/lib/site";

export const metadata = buildMetadata("Terms", "The rules for using Twiggy, in plain words. Orders are simulated: you never pay and no food is delivered.", "/terms");

const SECTIONS: LegalSection[] = [
  {
    id: "simulated",
    title: "Orders are simulated",
    content: (
      <p>
        The restaurants, menus, prices and deliveries on Twiggy are examples. <strong>You never pay anything, and no food will arrive.</strong> We never ask for a card or bank details, so please don’t enter any.
      </p>
    ),
  },
  {
    id: "account",
    title: "Your account",
    content: (
      <p>Use your own email address and keep your password to yourself. If you only want to look around, a demo account is enough.</p>
    ),
  },
  {
    id: "ordering",
    title: "How ordering works",
    content: (
      <ul>
        <li>Genie shows you the dishes and the total, and orders only after you say yes. Above ₹2,000 it asks a second time.</li>
        <li>Each order comes from one restaurant, and only while it is open.</li>
        <li>You can cancel until the kitchen starts to cook.</li>
      </ul>
    ),
  },
  {
    id: "allergies",
    title: "Allergies",
    content: (
      <p>
        Twiggy keeps dishes out of your cart when their listed allergens match yours. That list can be incomplete, and it says nothing about traces from the kitchen. Never rely on Twiggy alone if an allergy is dangerous for you.
      </p>
    ),
  },
  {
    id: "genie",
    title: "Genie can be wrong",
    content: (
      <p>
        Genie is a computer program and can misunderstand you. Please read the order before you say yes. Prices, totals and safety checks come from the menu itself and not from Genie’s own words.
      </p>
    ),
  },
  {
    id: "fair-use",
    title: "Fair use",
    content: (
      <p>
        Please don’t try to break Twiggy, get into the accounts of others or flood it with requests. We may close accounts that do.
      </p>
    ),
  },
  {
    id: "changes",
    title: "Changes",
    content: (
      <p>
        Twiggy is free and still growing. Parts of it can change, stop working for a while or go away. When these terms change, the date at the top changes too. Questions? <Link href="/contact">Write to us</Link>, and read our <Link href="/privacy">privacy page</Link> to see what happens to your data.
      </p>
    ),
  },
];

export default function TermsPage() {
  return <LegalPage title="Terms" intro="The rules for using Twiggy. They are short, so please read them." updated="26 December 2026" sections={SECTIONS} />;
}
