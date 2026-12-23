import { Icon } from "./Icons";

type Props = { etaMinutes: number | null; address: string; warnings: string[] };

/** When and where the food arrives, plus anything to know first. */
export function DeliveryFacts({ etaMinutes, address, warnings }: Props) {
  return (
    <div className="flex flex-col gap-2 text-[15px]">
      {etaMinutes !== null && (
        <span className="flex gap-2">
          <Icon name="clock" size={18} />
          Arrives in about {etaMinutes} min
        </span>
      )}
      <span className="flex gap-2">
        <Icon name="pin" size={18} />
        {address}
      </span>
      {warnings.map((warning) => (
        <p key={warning} className="mt-1 rounded-xl bg-notice px-3.5 py-2.5">
          {warning}
        </p>
      ))}
    </div>
  );
}
