import { formatPrice } from "@/lib/format";
import type { OrderLine } from "@/lib/types";

/** The dishes and the total, as on a bill. */
export function OrderLines({ lines, total }: { lines: OrderLine[]; total: number }) {
  return (
    <div className="flex flex-col gap-2">
      {lines.map((line) => (
        <div key={line.dish_id} className="flex justify-between gap-3">
          <span>
            {line.quantity} × {line.name}
          </span>
          <span>{formatPrice(line.line_total)}</span>
        </div>
      ))}
      <div className="flex justify-between gap-3 border-t border-line pt-2.5 text-lg font-bold">
        <span>Total</span>
        <span>{formatPrice(total)}</span>
      </div>
    </div>
  );
}
