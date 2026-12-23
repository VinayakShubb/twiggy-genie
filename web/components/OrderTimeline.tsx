import { formatTime, STATUS_NAMES } from "@/lib/format";
import type { Order, OrderStatus } from "@/lib/types";

const NORMAL_STEPS: OrderStatus[] = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"];

/** The steps an order goes through, with the time each one was reached. */
export function OrderTimeline({ order }: { order: Order }) {
  const reachedAt = new Map(order.timeline.map(({ status, at }) => [status, at]));
  // A cancelled order never reaches the later steps, so it only shows what really happened.
  const steps = order.status === "CANCELLED" ? order.timeline.map(({ status }) => status) : NORMAL_STEPS;
  const currentStep = steps.indexOf(order.status);

  return (
    <ol>
      {steps.map((step, index) => {
        const time = reachedAt.get(step);
        const isReached = index <= currentStep;
        const isLast = index === steps.length - 1;
        return (
          <li
            key={step}
            aria-current={index === currentStep ? "step" : undefined}
            className="grid grid-cols-[20px_1fr] gap-x-4"
          >
            <span className="flex flex-col items-center">
              <span className={`mt-1 size-4 rounded-full border-2 ${getDotColor(index, currentStep, isLast)}`} />
              {!isLast && <span className={`w-0.5 flex-1 ${index < currentStep ? "bg-good" : "bg-line"}`} />}
            </span>
            <span className={isLast ? "" : "min-h-14 pb-2"}>
              <span className={index === currentStep ? "font-bold" : isReached ? "font-medium" : "text-muted"}>
                {STATUS_NAMES[step]}
              </span>
              {isReached && time && <span className="block text-[15px] text-muted">{formatTime(time)}</span>}
            </span>
          </li>
        );
      })}
    </ol>
  );
}

/** Green for finished steps, violet for the current one, empty for the rest. */
function getDotColor(index: number, currentStep: number, isLast: boolean): string {
  if (index === currentStep && !isLast) return "border-brand bg-brand";
  return index <= currentStep ? "border-good bg-good" : "border-edge bg-card";
}
