import { CartPanel } from "@/components/CartPanel";

export default function CartPage() {
  return (
    <div className="mx-auto w-full max-w-lg px-4 pt-7">
      <h1 className="sr-only">Cart</h1>
      <CartPanel />
    </div>
  );
}
