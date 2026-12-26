import { AuthForm } from "@/components/marketing/AuthForm";
import { buildMetadata } from "@/lib/site";

export const metadata = buildMetadata("Sign up", "Create a Twiggy account, tell Genie what you can’t eat, and order in one conversation.", "/signup");

export default function SignupPage() {
  return <AuthForm isNewAccount />;
}
