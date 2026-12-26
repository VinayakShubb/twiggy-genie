import { useId } from "react";

type Props = {
  label: string;
  /** What is wrong with the answer. Shown in red instead of the hint. */
  problem?: string;
  hint?: string;
  /** Draws the input. The id and the other values connect it to its label and message for screen readers. */
  children: (connection: { id: string; "aria-describedby": string; "aria-invalid": boolean; className: string }) => React.ReactNode;
};

/** A label, a field and one line below it for a hint or a problem. */
export function FormField({ label, problem, hint, children }: Props) {
  const id = useId();
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="font-semibold">
        {label}
      </label>
      {children({
        id,
        "aria-describedby": `${id}-note`,
        "aria-invalid": Boolean(problem),
        className: "field transition-colors focus:border-warm aria-invalid:border-alert",
      })}
      {/* This line is always there, so a new message never pushes the button away from under the mouse. */}
      <p id={`${id}-note`} aria-live="polite" className={`min-h-6 text-[15px] ${problem ? "font-medium text-alert" : "text-muted"}`}>
        {problem || hint}
      </p>
    </div>
  );
}
