"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { ApiError, callApi, getErrorMessage } from "./api";
import type { Cart, DishSummary, Order } from "./types";

/** A message about the cart, with something the user can do about it. */
export type CartNotice = {
  message: string;
  alternatives: DishSummary[];
  /** Set when the cart holds another restaurant's food and the user may start a new cart. */
  startNewCart?: () => Promise<void>;
};

type CartTools = {
  cart: Cart;
  itemCount: number;
  isBusy: boolean;
  notice: CartNotice | null;
  dismissNotice: () => void;
  /** Used by the chat, because Genie changes the same cart. */
  showCart: (cart: Cart) => void;
  reload: () => Promise<void>;
  getQuantity: (dishId: string) => number;
  addDish: (dishId: string) => Promise<void>;
  changeQuantity: (dishId: string, quantity: number) => Promise<void>;
  /** Put an old order's dishes back in the cart. Returns false if a dish was refused. */
  orderAgain: (order: Order) => Promise<boolean>;
};

const EMPTY_CART: Cart = {
  restaurant_id: null,
  restaurant_name: null,
  items: [],
  subtotal: 0,
  eta_minutes: null,
  warnings: [],
};

const CartContext = createContext<CartTools | null>(null);

/** Keeps one copy of the cart for all screens. The backend owns the real one and checks every change. */
export function CartProvider({ hasPreferences, children }: { hasPreferences: boolean; children: React.ReactNode }) {
  const [cart, setCart] = useState(EMPTY_CART);
  const [isBusy, setIsBusy] = useState(false);
  const [notice, setNotice] = useState<CartNotice | null>(null);

  useEffect(() => {
    // The backend can't check a cart until it knows the user's diet and address.
    if (!hasPreferences) return;
    callApi<Cart>("/api/cart")
      .then(setCart)
      .catch((error) => setNotice({ message: getErrorMessage(error), alternatives: [] }));
  }, [hasPreferences]);

  /** Run one change, show the new cart, and explain a refusal. Returns whether it worked. */
  const change = useCallback(async (request: () => Promise<Cart>, retryInNewCart?: () => Promise<void>) => {
    setIsBusy(true);
    setNotice(null);
    try {
      setCart(await request());
      return true;
    } catch (error) {
      const isOtherRestaurant = error instanceof ApiError && error.code === "CART_HAS_OTHER_RESTAURANT";
      setNotice({
        message: getErrorMessage(error),
        alternatives: error instanceof ApiError ? error.alternatives : [],
        startNewCart: isOtherRestaurant ? retryInNewCart : undefined,
      });
      return false;
    } finally {
      setIsBusy(false);
    }
  }, []);

  const addDish = useCallback(
    async (dishId: string) => {
      const add = () => callApi<Cart>("/api/cart/items", "POST", { dish_id: dishId, quantity: 1 });
      const addToNewCart = async () => {
        await change(async () => {
          await callApi("/api/cart", "DELETE");
          return add();
        });
      };
      await change(add, addToNewCart);
    },
    [change],
  );

  const changeQuantity = useCallback(
    async (dishId: string, quantity: number) => {
      await change(() => callApi<Cart>(`/api/cart/items/${dishId}`, "PATCH", { quantity }));
    },
    [change],
  );

  const orderAgain = useCallback(
    (order: Order) =>
      change(async () => {
        let newCart = await callApi<Cart>("/api/cart", "DELETE");
        for (const { dish_id, quantity } of order.items) {
          newCart = await callApi<Cart>("/api/cart/items", "POST", { dish_id, quantity });
        }
        return newCart;
      }),
    [change],
  );

  const reload = useCallback(async () => {
    await change(() => callApi<Cart>("/api/cart"));
  }, [change]);

  const value = useMemo(
    () => ({
      cart,
      itemCount: cart.items.reduce((count, line) => count + line.quantity, 0),
      isBusy,
      notice,
      dismissNotice: () => setNotice(null),
      showCart: setCart,
      reload,
      getQuantity: (dishId: string) => cart.items.find((line) => line.dish_id === dishId)?.quantity ?? 0,
      addDish,
      changeQuantity,
      orderAgain,
    }),
    [cart, isBusy, notice, reload, addDish, changeQuantity, orderAgain],
  );
  return <CartContext value={value}>{children}</CartContext>;
}

export function useCart(): CartTools {
  const value = useContext(CartContext);
  if (!value) throw new Error("useCart needs a CartProvider above it.");
  return value;
}
