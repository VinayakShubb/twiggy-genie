import Link from "next/link";
import { LegalPage, type LegalSection } from "@/components/marketing/LegalPage";
import { buildMetadata, SUPPORT_EMAIL } from "@/lib/site";

export const metadata = buildMetadata("Privacy", "What Twiggy keeps about you, who else sees it, and how to have it deleted. In plain words.", "/privacy");

/** Every sentence here describes what the app really does. Change this page whenever that changes. */
const SECTIONS: LegalSection[] = [
  {
    id: "what-we-keep",
    title: "What we keep",
    content: (
      <ul>
        <li>
          <strong>Your account:</strong> your name, your email address and your password. The password is scrambled before we save it, so nobody can read it, not even us.
        </li>
        <li>
          <strong>Your preferences:</strong> your city, delivery address, diet, allergies and usual budget.
        </li>
        <li>
          <strong>Your orders:</strong> what is in your cart, what you ordered, what it cost and where it was going.
        </li>
        <li>
          <strong>Your chat:</strong> the latest messages between you and Genie, so that it knows what “make it two” is about.
        </li>
        <li>
          <strong>Safety notes:</strong> when a dish is kept out of your cart, for example because of an allergy, we note which dish and why.
        </li>
      </ul>
    ),
  },
  {
    id: "why",
    title: "What we use it for",
    content: (
      <p>
        Only to run Twiggy: to find dishes that suit you, to keep unsafe ones out of your cart and to show you your orders. We don’t sell your data, we show no ads and we don’t follow you around the web.
      </p>
    ),
  },
  {
    id: "who-else",
    title: "Who else sees it",
    content: (
      <>
        <p>Genie needs help from two other companies to understand you and to speak:</p>
        <ul>
          <li>
            <strong>Groq</strong> receives your message and the few messages before it, to work out what you want. If Groq can’t answer, <strong>Google</strong> does this instead.
          </li>
          <li>
            <strong>Google</strong> receives your voice recording when you talk to Genie, and turns it into text. If Google can’t, Groq does it. Google also turns Genie’s answers into speech.
          </li>
        </ul>
        <p>
          Genie’s answers can contain your delivery address, for example when it asks if it should place your order. Your name, email address and password are not sent along, unless you type or say them yourself. So please don’t put private things into the chat.
        </p>
        <p>
          The weather comes from <a href="https://open-meteo.com/">Open-Meteo</a>. Your browser asks it about the middle of your city. Like any website, it can see your internet address, but it doesn’t get your name, account or delivery address.
        </p>
        <p>Our website, server and database run on computers of hosting companies, which store the data for us.</p>
      </>
    ),
  },
  {
    id: "voice",
    title: "Your voice",
    content: (
      <p>
        Twiggy only listens after you start a voice chat, and your browser asks for your permission first. We don’t save the recordings. The text of what you said becomes part of your chat.
      </p>
    ),
  },
  {
    id: "your-device",
    title: "What is on your device",
    content: (
      <p>
        We don’t use cookies. When you log in, your browser stores one key that keeps you logged in for 7 days. It is removed when you log out.
      </p>
    ),
  },
  {
    id: "demo",
    title: "Demo accounts",
    content: (
      <p>
        A demo account doesn’t ask for your name or email address. Each one is new and only you can see it. What you do in it is stored like in any other account.
      </p>
    ),
  },
  {
    id: "delete",
    title: "Changing and deleting",
    content: (
      <>
        <p>You can change your preferences at any time in your profile. We keep the rest for as long as you have an account.</p>
        <p>
          To delete your account and everything in it, write to <a href={`mailto:${SUPPORT_EMAIL}`}>{SUPPORT_EMAIL}</a> from the email address you signed up with. There is no button for this in the app yet.
        </p>
      </>
    ),
  },
  {
    id: "questions",
    title: "Questions",
    content: (
      <p>
        If anything here is unclear, please <Link href="/contact">write to us</Link>. When we change this page, we change the date at the top too.
      </p>
    ),
  },
];

export default function PrivacyPage() {
  return <LegalPage title="Privacy" intro="Genie can only pick a good dish if it knows a few things about you. Here is what those are and what happens to them." updated="26 December 2026" sections={SECTIONS} />;
}
