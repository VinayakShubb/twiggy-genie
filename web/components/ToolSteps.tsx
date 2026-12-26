import type { ToolStep } from "@/lib/toolSteps";
import { Icon } from "./Icons";

/** Every tool Genie used for one answer, in order. It is closed until someone wants to look. */
export function ToolSteps({ steps }: { steps: ToolStep[] }) {
  return (
    <details className="group self-start sm:max-w-xl">
      <summary className="flex min-h-8 cursor-pointer list-none items-center gap-1.5 text-sm text-muted hover:text-ink [&::-webkit-details-marker]:hidden">
        What Genie did · {steps.length} {steps.length === 1 ? "step" : "steps"}
        <span className="transition-transform group-open:rotate-180">
          <Icon name="down" size={16} />
        </span>
      </summary>
      <ToolStepList steps={steps} />
    </details>
  );
}

/** The same list without a lid, for the answer that Genie is still working on. */
export function ToolStepList({ steps }: { steps: ToolStep[] }) {
  return (
    <ol aria-label="Tools Genie used" className="mt-1 flex flex-col gap-2 border-l border-line pl-3 text-sm">
      {steps.map((step) => (
        <li key={step.id} className="flex animate-[rise_.3s_both] flex-col">
          <span className="font-mono text-[13px] [overflow-wrap:anywhere]">
            {step.name}
            {step.input && <span className="text-muted"> {step.input}</span>}
          </span>
          <span className={step.isRefused ? "text-warm" : "text-muted"}>{step.result ?? "Working…"}</span>
        </li>
      ))}
    </ol>
  );
}
