/** Facts about the public website, kept in one place so they are easy to change. */

import type { Metadata } from "next";

/** PLACEHOLDER: ".example" addresses can never receive mail. Put the real support address here before launch. */
export const SUPPORT_EMAIL = "support@twiggygenie.example";
/** PLACEHOLDER: change this to the hours when someone really answers. */
export const SUPPORT_HOURS = "Monday to Saturday, 10 am to 7 pm IST";

export const SITE_URL = "https://twiggy-genie-tawny.vercel.app";
export const TAGLINE = "Say what you feel like eating. Genie does the rest.";

/** Counted from the restaurant and dish data that the app uses. */
export const CITIES = ["Bengaluru", "Chennai", "Delhi", "Hyderabad", "Mumbai", "Pune"];
export const RESTAURANT_COUNT = 120;
export const DISH_COUNT = 3000;
export const CUISINES = [
  { name: "South Indian", picture: "/dishes/mysore-masala-dosa.webp" },
  { name: "Biryani", picture: "/dishes/veg-dum-biryani.webp" },
  { name: "Street Food", picture: "/dishes/pani-puri.webp" },
  { name: "North Indian", picture: "/dishes/paneer-butter-masala.webp" },
  { name: "Chinese", picture: "/dishes/veg-manchurian.webp" },
  { name: "Healthy", picture: "/dishes/paneer-tikka-salad.webp" },
  { name: "Seafood", picture: "/dishes/prawn-curry.webp" },
  { name: "Desserts", picture: "/dishes/chocolate-brownie.webp" },
];

export const NAV_LINKS = [
  { href: "/", text: "Home" },
  { href: "/#how-it-works", text: "How it works" },
  { href: "/about", text: "About" },
  { href: "/#faq", text: "FAQ" },
  { href: "/contact", text: "Contact" },
];

/** The title, description and link preview of one public page. */
export function buildMetadata(title: string, description: string, path: string): Metadata {
  return {
    title,
    description,
    alternates: { canonical: path },
    openGraph: {
      title,
      description,
      url: path,
      siteName: "Twiggy",
      locale: "en_IN",
      type: "website",
      images: [{ url: "/share.jpg", width: 1200, height: 630, alt: "Genie from Twiggy, surrounded by Indian dishes" }],
    },
    twitter: { card: "summary_large_image" },
  };
}
