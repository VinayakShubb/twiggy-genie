import { formatDate, formatPrice, formatTime, STATUS_NAMES } from "@/lib/format";
import type { Order } from "@/lib/types";

/** An order as a printed bill. Buttons go in as children, at the bottom. */
export function Receipt({ order, children }: { order: Order; children?: React.ReactNode }) {
  const isCancelled = order.status === "CANCELLED";
  return (
    // The shadow is on the outside, because the torn edge cuts off everything the paper itself draws.
    <article className="drop-shadow-[0_18px_22px_rgb(0_0_0/0.45)]">
      <div className="receipt flex h-full flex-col gap-4 px-5 pt-8 pb-9 sm:px-6">
        <header className="text-center">
          <h2 className="font-display text-lg font-semibold text-balance">{order.restaurant_name}</h2>
          <p className="mt-1 font-mono text-xs">
            Order {order.id.slice(0, 8).toUpperCase()}
            <br />
            {formatDate(order.placed_at)}, {formatTime(order.placed_at)}
          </p>
        </header>
        <ul className="receipt-line flex flex-col gap-2 pt-4 font-mono text-sm">
          {order.items.map((line) => (
            <li key={line.dish_id} className="flex justify-between gap-4">
              <span>
                {line.quantity} x {line.name}
              </span>
              <span>{formatPrice(line.line_total)}</span>
            </li>
          ))}
        </ul>
        <p className="receipt-line flex justify-between gap-4 pt-3 font-mono text-lg font-bold">
          <span>Total</span>
          <span className={isCancelled ? "line-through" : ""}>{formatPrice(order.total)}</span>
        </p>
        <footer className="receipt-line mt-auto flex flex-col gap-4 pt-4">
          <div className="flex items-center justify-between gap-4">
            <p className="font-mono text-xs">
              Deliver to
              <br />
              {order.deliver_to}
            </p>
            {/* The status looks like a rubber stamp. */}
            <p
              className={`shrink-0 -rotate-6 rounded-md border-2 px-2 py-1 text-xs font-bold uppercase ${
                isCancelled ? "border-[#a32d22] text-[#a32d22]" : order.status === "DELIVERED" ? "border-good text-good" : "border-brand-dark text-brand-dark"
              }`}
            >
              {STATUS_NAMES[order.status]}
            </p>
          </div>
          {children}
        </footer>
      </div>
    </article>
  );
}
