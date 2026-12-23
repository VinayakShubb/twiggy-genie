"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";
import { DeliveryMap } from "@/components/DeliveryMap";
import { Icon } from "@/components/Icons";
import { OrderLines } from "@/components/OrderLines";
import { OrderTimeline } from "@/components/OrderTimeline";
import { Loading, Problem } from "@/components/Status";
import { callApi, getErrorMessage } from "@/lib/api";
import type { Order } from "@/lib/types";
import { useLoad } from "@/lib/useLoad";

function isOnTheWay(order: Order): boolean {
  return order.status !== "DELIVERED" && order.status !== "CANCELLED";
}

function getHeading(order: Order): string {
  if (order.status === "DELIVERED") return "Delivered. Enjoy your meal!";
  if (order.status === "CANCELLED") return "Order cancelled";
  return `Arriving in about ${order.eta_remaining_minutes} min`;
}

/** One order, followed live until it is delivered or cancelled. */
export default function OrderPage() {
  const { id } = useParams<{ id: string }>();
  const { answer: order, problem, reload } = useLoad<Order>(`/api/orders/${id}`, isOnTheWay);
  if (!order) return problem ? <Problem message={problem} onRetry={reload} /> : <Loading text="Finding your order" />;

  return (
    <div className="page grid grid-cols-1 items-start gap-6 pt-6 lg:grid-cols-[minmax(0,1fr)_400px] lg:gap-10">
      <DeliveryMap status={order.status} restaurantName={order.restaurant_name} />
      <section className="flex flex-col gap-6">
        <Link href="/orders" className="inline-flex min-h-11 items-center gap-1 font-semibold">
          <Icon name="back" />
          All orders
        </Link>
        <div role="status">
          <h1 className="title">{getHeading(order)}</h1>
          <p className="text-muted">To {order.deliver_to}</p>
        </div>
        <OrderTimeline order={order} />
        <div className="flex flex-col gap-3 rounded-2xl border border-line p-5">
          <h2 className="font-semibold">{order.restaurant_name}</h2>
          <OrderLines lines={order.items} total={order.total} />
        </div>
        <CancelOrder order={order} onCancelled={reload} />
      </section>
    </div>
  );
}

/** Cancelling can't be undone, so it asks once more. The backend refuses it once cooking has started. */
function CancelOrder({ order, onCancelled }: { order: Order; onCancelled: () => void }) {
  const [isAsking, setIsAsking] = useState(false);
  const [problem, setProblem] = useState("");

  async function cancel() {
    setIsAsking(false);
    try {
      await callApi(`/api/orders/${order.id}/cancel`, "POST");
    } catch (error) {
      setProblem(getErrorMessage(error));
    }
    onCancelled();
  }

  if (!isOnTheWay(order)) return null;
  if (order.status !== "PLACED" && order.status !== "ACCEPTED") {
    return <p className="text-muted">The kitchen has started, so this order can&apos;t be cancelled now.</p>;
  }
  return (
    <div className="flex flex-col gap-3">
      {problem && <p role="alert">{problem}</p>}
      {isAsking ? (
        <>
          <p className="font-medium">Cancel this order?</p>
          <div className="flex gap-2">
            <button className="button flex-1" onClick={cancel}>
              Yes, cancel it
            </button>
            <button className="button-outline flex-1" onClick={() => setIsAsking(false)}>
              Keep order
            </button>
          </div>
        </>
      ) : (
        <button className="button-outline" onClick={() => setIsAsking(true)}>
          Cancel order
        </button>
      )}
    </div>
  );
}
