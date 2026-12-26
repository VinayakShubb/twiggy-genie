export type LegalSection = { id: string; title: string; content: React.ReactNode };

type Props = { title: string; intro: string; updated: string; sections: LegalSection[] };

/** The frame of the Privacy and Terms pages: a list of contents that stays in view, and the text next to it. */
export function LegalPage({ title, intro, updated, sections }: Props) {
  return (
    <div className="site-width grid gap-10 pt-12 pb-24 lg:grid-cols-[17rem_1fr] lg:gap-x-20 lg:gap-y-16 lg:pt-20 lg:pb-32">
      <header className="flex max-w-3xl flex-col gap-6 lg:col-span-2">
        <h1 className="page-title">{title}</h1>
        <p className="text-lg leading-relaxed text-pretty text-ink/85">{intro}</p>
        <p className="text-[15px] text-muted">Last changed on {updated}</p>
      </header>
      <nav aria-label="On this page" className="lg:sticky lg:top-28 lg:self-start">
        <ul className="flex flex-wrap gap-x-5 lg:flex-col">
          {sections.map(({ id, title: name }) => (
            <li key={id}>
              <a
                href={`#${id}`}
                className="inline-flex min-h-11 items-center font-medium text-ink/80 underline decoration-white/30 underline-offset-4 transition-colors hover:text-warm lg:no-underline"
              >
                {name}
              </a>
            </li>
          ))}
        </ul>
      </nav>
      <div className="flex flex-col gap-14">
        {sections.map(({ id, title: name, content }) => (
          <section key={id} id={id} className="legal-text flex scroll-mt-28 flex-col gap-3">
            <h2 className="font-display text-2xl font-semibold tracking-tight sm:text-3xl">{name}</h2>
            {content}
          </section>
        ))}
      </div>
    </div>
  );
}
