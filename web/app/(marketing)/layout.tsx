import { MotionSetup } from "@/components/marketing/MotionSetup";
import { SiteFooter } from "@/components/marketing/SiteFooter";
import { SiteNav } from "@/components/marketing/SiteNav";

/** Every public page: the bar at the top, the page itself and the footer. No login is needed here. */
export default function MarketingLayout({ children }: { children: React.ReactNode }) {
  return (
    <MotionSetup>
      <div className="site flex min-h-dvh flex-col">
        <a href="#content" className="skip-link button-warm">
          Skip to the content
        </a>
        <SiteNav />
        <main id="content" className="flex flex-1 flex-col">
          {children}
        </main>
        <SiteFooter />
      </div>
    </MotionSetup>
  );
}
