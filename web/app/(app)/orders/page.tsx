"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FoodPicture } from "@/components/FoodPicture";
import { Loading, Problem } from "@/components/Status";
import { useCart } from "@/lib/cart";
import { getDishPicture } from "@/lib/food";
import { formatDate, formatPrice, formatTime, STATUS_NAMES } from "@/lib/format";
import type { Order } from "@/lib/types";
import { useLoad } from "@/lib/useLoad";

/** Everything the user has ordered, newest first. */
export default function OrdersPage() {
  const { answer: orders, problem, reload } = useLoad<Order[]>("/api/orders");
  if (!orders) return problem ? <Problem message={problem} onRetry={reload} /> : <Loading text="Finding your orders" />;

  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-4 px-4 pt-7">
      <h1 className="title">Your orders</h1>
      {orders.length === 0 && (
        <div className="flex flex-col items-start gap-4">
          <p className="text-muted">You haven&apos;t ordered anything yet.</p>
          <Link href="/restaurants" className="button">
            Browse restaurants
          </Link>
        </div>
      )}
      {orders.map((order) => (
        <OrderRow key={order.id} order={order} />
      ))}
    </div>
  );
}

function OrderRow({ order }: { order: Order }) {
  const router = useRouter();
  const { orderAgain, isBusy } = useCart();
  const isFinished = order.status === "DELIVERED" || order.status === "CANCELLED";

  async function repeat() {
    // If a dish was refused, the cart notice says why and the user stays here.
    if (await orderAgain(order)) router.push("/cart");
  }

  return (
    <article className="flex flex-wrap items-center gap-4 rounded-2xl border border-line p-4">
      <FoodPicture src={getDishPicture(order.items[0].name)} className="size-20 rounded-xl" />
      <Link href={`/orders/${order.id}`} className="min-w-0 flex-1 basis-52">
        <h2 className="text-lg font-semibold">{order.restaurant_name}</h2>
        <p>{order.items.map((line) => `${line.quantity} × ${line.name}`).join(", ")}</p>
        <p className="text-[15px] text-muted">
          {STATUS_NAMES[order.status]} · {formatDate(order.placed_at)}, {formatTime(order.placed_at)} ·{" "}
          {formatPrice(order.total)}
        </p>
      </Link>
      {isFinished ? (
        <button className="button-outline" disabled={isBusy} onClick={repeat}>
          Order again
        </button>
      ) : (
        <Link href={`/orders/${order.id}`} className="button">
          Track order
        </Link>
      )}
    </article>
  );
}
