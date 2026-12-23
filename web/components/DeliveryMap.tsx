import type { OrderStatus } from "@/lib/types";

/** Where the rider is on the drawn route. The delivery is simulated, so there is no real position to show. */
const RIDER_PLACES: Record<OrderStatus, [number, number] | null> = {
  PLACED: [160, 210],
  ACCEPTED: [160, 210],
  PREPARING: [160, 210],
  OUT_FOR_DELIVERY: [430, 262],
  DELIVERED: [620, 330],
  CANCELLED: null,
};

const ROUTE = "M160 210H430V330H620";

/** A drawing of the way from the restaurant to the user. */
export function DeliveryMap({ status, restaurantName }: { status: OrderStatus; restaurantName: string }) {
  const rider = RIDER_PLACES[status];
  return (
    <svg
      viewBox="0 0 760 560"
      preserveAspectRatio="xMidYMid slice"
      role="img"
      aria-label={`Illustrated route from ${restaurantName} to your address`}
      className="h-72 w-full rounded-3xl lg:h-[560px]"
    >
      <rect width="760" height="560" fill="#15151B" />
      <path d="M-20 420Q180 380 300 470T800 500V600H-20z" fill="#14263A" />
      <rect x="60" y="60" width="150" height="110" rx="14" fill="#16281F" />
      <rect x="500" y="350" width="170" height="80" rx="14" fill="#16281F" />
      <g stroke="#2B2B35" fill="none" strokeLinejoin="round">
        <path
          strokeWidth="16"
          d="M-20 210H780M-20 330H780M250-20V400M430-20V460M620-20V480M100 180V400M-20 40L330 120L780 60"
        />
        <path strokeWidth="7" d="M340-20V340M520-20V330M-20 270H780M160-20V330" />
      </g>
      <path d={ROUTE} stroke="#B39DFF" strokeWidth="6" fill="none" strokeLinejoin="round" />
      <circle cx="160" cy="210" r="13" fill="#15151B" stroke="#B39DFF" strokeWidth="6" />
      <circle cx="620" cy="330" r="13" fill="#6A3DF0" stroke="#fff" strokeWidth="5" />
      <g fontSize="17" fontWeight="600" fill="#F5F5F7" stroke="#15151B" strokeWidth="5" paintOrder="stroke">
        <text x="160" y="252" textAnchor="middle">
          {restaurantName}
        </text>
        <text x="620" y="372" textAnchor="middle">
          You
        </text>
      </g>
      {rider && (
        <g style={{ transform: `translate(${rider[0]}px, ${rider[1]}px)`, transition: "transform 1.5s ease" }}>
          <circle r="25" fill="#6A3DF0" stroke="#fff" strokeWidth="4" />
          <g stroke="#fff" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="-9" cy="6" r="4" />
            <circle cx="10" cy="6" r="4" />
            <path d="M-5 6H4L8-7H3M-12 0H-3L0 6" />
          </g>
        </g>
      )}
    </svg>
  );
}
