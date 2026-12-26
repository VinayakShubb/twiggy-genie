import { FoodPicture } from "@/components/FoodPicture";
import { Icon } from "@/components/Icons";
import { formatPrice } from "@/lib/format";

/** A real answer from Genie, for someone in Bengaluru who eats veg and is allergic to peanuts. */
const DISH = { name: "Mysore Masala Dosa", restaurant: "Sweet Corner 85", price: 272, rating: 4.7, minutes: 17 };

/** The chat has 7 moments, from 0 to 6. */
export const LAST_MOMENT = 6;

/**
 * An example chat. Every part has its place from the start and is only hidden, so the page never jumps.
 * The buttons are drawn and can't be pressed, because this is only an example.
 */
export function DemoChat({ moment }: { moment: number }) {
  return (
    <div role="group" aria-label="Example chat with Genie" className="glass flex w-full flex-col gap-3.5 rounded-[2rem] p-4 sm:p-6">
      <Part isShown={moment >= 0}>
        <Bubble>kuch spicy chahiye, under ₹300</Bubble>
      </Part>
      <div className="relative">
        {moment === 1 && <Typing />}
        <Part isShown={moment >= 2}>
          <p className="max-w-[92%]">
            I picked {DISH.name} from {DISH.restaurant}. It is rated {DISH.rating} and spicy.
          </p>
        </Part>
      </div>
      <Part isShown={moment >= 2}>
        <div className="glass flex items-center gap-3.5 rounded-2xl p-2.5">
          <FoodPicture src="/dishes/mysore-masala-dosa.webp" className="h-18 w-20 shrink-0 rounded-xl" />
          <div className="min-w-0 flex-1">
            <p className="font-semibold">{DISH.name}</p>
            <p className="text-[15px] text-muted">
              {formatPrice(DISH.price)}, {DISH.minutes} min
            </p>
          </div>
          {/* The tick appears when the dish is in the cart. */}
          <span className={`mr-1 grid size-10 shrink-0 place-items-center rounded-full bg-good text-white transition duration-500 ${moment >= 3 ? "" : "scale-50 opacity-0"}`}>
            <Icon name="check" size={20} />
          </span>
        </div>
      </Part>
      <Part isShown={moment >= 4}>
        <div className="glass flex flex-col gap-3 rounded-2xl p-4">
          <p className="font-semibold">Shall I place it?</p>
          <p className="flex justify-between text-[15px] text-muted">
            <span>1 x {DISH.name}</span>
            <span>{formatPrice(DISH.price)}</span>
          </p>
          <p className="flex justify-between border-t border-white/14 pt-3 font-bold">
            <span>Total</span>
            <span>{formatPrice(DISH.price)}</span>
          </p>
          <div aria-hidden="true" className="flex gap-2">
            <span className="flex min-h-11 flex-1 items-center justify-center rounded-xl bg-warm font-bold text-on-warm">Place order</span>
            <span className="glass flex min-h-11 items-center rounded-xl px-5 font-semibold">Change</span>
          </div>
        </div>
      </Part>
      <Part isShown={moment >= 5}>
        <Bubble>yes, place it</Bubble>
      </Part>
      <Part isShown={moment >= 6}>
        <p>Order placed! It should arrive in about {DISH.minutes} min. You can cancel until the kitchen starts cooking.</p>
      </Part>
    </div>
  );
}

function Part({ isShown, children }: { isShown: boolean; children: React.ReactNode }) {
  return (
    <div className={`transition duration-500 ease-out ${isShown ? "" : "invisible translate-y-4 opacity-0"}`}>{children}</div>
  );
}

/** What the visitor says stands on the right, as in the app. */
function Bubble({ children }: { children: React.ReactNode }) {
  return <p className="ml-auto w-fit max-w-[85%] rounded-2xl rounded-br-md bg-warm-soft px-4 py-2.5 ring-1 ring-warm/35">{children}</p>;
}

/** Three dots while Genie is thinking. */
function Typing() {
  return (
    <span aria-hidden="true" className="absolute top-2 left-0 flex gap-1.5">
      {[0, 1, 2].map((dot) => (
        <span key={dot} style={{ animationDelay: `${dot * 0.16}s` }} className="typing-dot size-2.5 rounded-full bg-warm" />
      ))}
    </span>
  );
}
