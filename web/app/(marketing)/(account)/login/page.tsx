import { AuthForm } from "@/components/marketing/AuthForm";
import { buildMetadata } from "@/lib/site";

export const metadata = buildMetadata("Log in", "Log in to Twiggy and tell Genie what you feel like eating, or try a demo account.", "/login");

export default function LoginPage() {
  return <AuthForm />;
}
