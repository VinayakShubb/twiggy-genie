export type LegalSection = { id: string; title: string; content: React.ReactNode };

type Props = { title: string; intro: string; updated: string; sections: LegalSection[] };

/** The frame of the Privacy and Terms pages: a list of contents that stays in view, and the text next to it. */
export function LegalPage({ title, intro, updated, sections }: Props) {
  return (
    <div className="ambient site-width grid gap-8 py-10 lg:grid-cols-[17rem_1fr] lg:gap-14 lg:py-16">
      <header className="flex max-w-3xl flex-col gap-4 lg:col-span-2">
        <h1 className="font-display text-4xl leading-[1.1] font-bold tracking-tight sm:text-5xl lg:text-6xl">{title}</h1>
        <p className="text-lg leading-relaxed text-pretty text-ink/85">{intro}</p>
        <p className="text-[15px] text-muted">Last changed on {updated}</p>
      </header>
      <nav aria-label="On this page" className="lg:sticky lg:top-28 lg:self-start">
        <ul className="flex flex-wrap gap-2 lg:flex-col lg:gap-0">
          {sections.map(({ id, title: name }) => (
            <li key={id}>
              <a
                href={`#${id}`}
                className="inline-flex min-h-11 items-center rounded-xl border border-white/14 px-3.5 text-[15px] font-medium text-ink/80 transition-colors hover:text-warm lg:min-h-10 lg:border-0 lg:px-0"
              >
                {name}
              </a>
            </li>
          ))}
        </ul>
      </nav>
      <div className="glass flex max-w-[54rem] flex-col gap-10 rounded-[2.25rem] p-6 sm:p-10">
        {sections.map(({ id, title: name, content }) => (
          <section key={id} id={id} className="legal-text flex scroll-mt-28 flex-col gap-3">
            <h2 className="font-display text-xl font-semibold tracking-tight sm:text-2xl">{name}</h2>
            {content}
          </section>
        ))}
      </div>
    </div>
  );
}
