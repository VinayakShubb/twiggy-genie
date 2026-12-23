/** Turns values into the words people read. */

import type { OrderStatus } from "./types";

export const STATUS_NAMES: Record<OrderStatus, string> = {
  PLACED: "Order placed",
  ACCEPTED: "Accepted",
  PREPARING: "Preparing",
  OUT_FOR_DELIVERY: "Out for delivery",
  DELIVERED: "Delivered",
  CANCELLED: "Cancelled",
};

const SPICE_NAMES = ["Not spicy", "Mild", "Mild", "Spicy", "Very spicy", "Extra spicy"];

export function formatPrice(rupees: number): string {
  return `₹${rupees.toLocaleString("en-IN")}`;
}

export function formatItemCount(count: number): string {
  return count === 1 ? "1 item" : `${count} items`;
}

export function getSpiceName(level: number): string {
  return SPICE_NAMES[level] ?? "Mild";
}

/** Times are always shown in India time, wherever the browser is. */
export function formatTime(time: string): string {
  return new Date(time).toLocaleTimeString("en-IN", { hour: "numeric", minute: "2-digit", timeZone: "Asia/Kolkata" });
}

export function formatDate(time: string): string {
  return new Date(time).toLocaleDateString("en-IN", { day: "numeric", month: "short", timeZone: "Asia/Kolkata" });
}
