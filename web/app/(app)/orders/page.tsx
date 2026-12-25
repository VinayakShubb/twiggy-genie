"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Receipt } from "@/components/Receipt";
import { Loading, Problem } from "@/components/Status";
import { useCart } from "@/lib/cart";
import type { Order } from "@/lib/types";
import { useLoad } from "@/lib/useLoad";

/** Everything the user has ordered as receipts, newest first. */
export default function OrdersPage() {
  const { answer: orders, problem, reload } = useLoad<Order[]>("/api/orders");
  if (!orders) return problem ? <Problem message={problem} onRetry={reload} /> : <Loading text="Finding your orders" />;

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-col gap-5 px-4 pt-7 sm:px-6">
      <h1 className="title">Your orders</h1>
      {orders.length === 0 && (
        <div className="flex flex-col items-start gap-4">
          <p className="text-muted">You haven&apos;t ordered anything yet.</p>
          <Link href="/restaurants" className="button">
            Browse restaurants
          </Link>
        </div>
      )}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {orders.map((order) => (
          <OrderReceipt key={order.id} order={order} />
        ))}
      </div>
    </div>
  );
}

function OrderReceipt({ order }: { order: Order }) {
  const router = useRouter();
  const { orderAgain, isBusy } = useCart();
  const isFinished = order.status === "DELIVERED" || order.status === "CANCELLED";

  async function repeat() {
    // If a dish was refused, the cart notice says why and the user stays here.
    if (await orderAgain(order)) router.push("/cart");
  }

  const button = "button w-full";
  return (
    <Receipt order={order}>
      {isFinished ? (
        <button className={button} disabled={isBusy} onClick={repeat}>
          Order again
        </button>
      ) : (
        <Link href={`/orders/${order.id}`} className={button}>
          Track order
        </Link>
      )}
    </Receipt>
  );
}
