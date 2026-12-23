/**
 * Where a row of full-width slides is, counted in slides. 1.5 means halfway between the second and the third.
 * Phone screens are often a fraction of a pixel wide, such as 411.43. clientWidth rounds that, and the error grows with
 * every slide, so the exact width is used.
 */
export function getPlace(slides: HTMLElement): number {
  return slides.scrollLeft / slides.getBoundingClientRect().width;
}

/** Show one slide. "smooth" slides there, "instant" jumps. */
export function goToPlace(slides: HTMLElement, place: number, behavior: "smooth" | "instant") {
  slides.scrollTo({ left: place * slides.getBoundingClientRect().width, behavior });
}
