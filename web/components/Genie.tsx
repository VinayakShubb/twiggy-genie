"use client";

import { useEffect, useId, useRef } from "react";
import { FACES, type Face, type Feeling } from "@/lib/genieFace";
import { MOODS, type Mood } from "@/lib/moods";
import { getLoudness } from "@/lib/sound";
import { moveTowards, useAnimation } from "@/lib/useAnimation";

const CENTER = 150;
/** The line the body stands on. */
const GROUND = 250;
const BLINK_EVERY_SECONDS = 3.7;
const BLINK_SECONDS = 0.13;
const FACE_PARTS = Object.keys(FACES.calm) as (keyof Face)[];

type Props = { mood: Mood; feeling: Feeling; /** Change this number to make Genie wobble. */ pokes?: number; /** The mouth moves with the sound. */ isTalking?: boolean; className?: string };

/**
 * Genie. The body is a picture that depends on the mood, and the face is drawn by code so that it is always moving.
 * React draws it once. After that each frame changes the drawing directly, because 60 React updates a second would be slow.
 */
export function Genie({ mood, feeling, pokes = 0, isTalking = false, className }: Props) {
  const id = useId();
  const drawing = useRef<SVGSVGElement>(null);
  const pointer = useRef({ x: 0, y: 0 });
  // What is on screen right now. Every frame moves it a little towards the current mood and feeling.
  const shown = useRef({
    face: { ...FACES[feeling] } as Face,
    // How visible each mood's body is, from 0 to 1.
    bodies: MOODS.map((other) => Number(other.name === mood.name)),
    place: { ...mood.face },
    look: { x: 0, y: 0 },
    squash: 0,
    squashSpeed: 0,
  });

  // A push makes the body squash and spring back.
  useEffect(() => {
    shown.current.squashSpeed = 5;
  }, [mood, pokes]);

  // Genie watches the mouse or finger.
  useEffect(() => {
    function follow(event: PointerEvent) {
      if (!drawing.current) return;
      const box = drawing.current.getBoundingClientRect();
      const x = (event.clientX - box.x - box.width / 2) / (window.innerWidth / 2);
      const y = (event.clientY - box.y - box.height / 2) / (window.innerHeight / 2);
      pointer.current = { x: Math.max(-1, Math.min(1, x)), y: Math.max(-1, Math.min(1, y)) };
    }
    window.addEventListener("pointermove", follow);
    window.addEventListener("pointerdown", follow);
    return () => {
      window.removeEventListener("pointermove", follow);
      window.removeEventListener("pointerdown", follow);
    };
  }, []);

  useAnimation((time, step) => {
    const now = shown.current;
    const target = FACES[feeling];
    for (const part of FACE_PARTS) now.face[part] = moveTowards(now.face[part], target[part], 9, step);
    if (isTalking) now.face.mouthOpen = moveTowards(now.face.mouthOpen, getLoudness(), 22, step);
    now.bodies = now.bodies.map((shown, index) => moveTowards(shown, Number(MOODS[index].name === mood.name), 45, step));
    now.place.y = moveTowards(now.place.y, mood.face.y, 10, step);
    now.place.scale = moveTowards(now.place.scale, mood.face.scale, 10, step);
    now.look.x = moveTowards(now.look.x, pointer.current.x, 7, step);
    now.look.y = moveTowards(now.look.y, target.lookY || pointer.current.y, 7, step);
    // A spring: pulled back to 0, and slowed down a little all the time.
    now.squashSpeed += (-190 * now.squash - 9 * now.squashSpeed) * step;
    now.squash += now.squashSpeed * step;

    const { face, look } = now;
    const part = (name: string) => drawing.current!.querySelector(`[data-part="${name}"]`)!;
    const hop = Math.abs(Math.sin(time * 5)) * 16 * face.hop;
    const stretch = now.squash * 0.7 + Math.sin(time * 2) * 0.018;
    MOODS.forEach(({ name }, index) => {
      const opacity = now.bodies[index];
      part(name).setAttribute("opacity", opacity.toFixed(3));
      // Hidden pictures are left out completely, so the browser doesn't spend time on them.
      part(name).setAttribute("display", opacity < 0.01 ? "none" : "inline");
    });
    part("whole").setAttribute(
      "transform",
      `translate(${CENTER} ${GROUND - hop}) rotate(${look.x * 4 + Math.sin(time * 1.3) * 2}) scale(${1 + stretch} ${1 - stretch}) translate(${-CENTER} ${-GROUND})`,
    );
    // The higher the hop, the smaller and fainter the shadow.
    part("shadow").setAttribute("rx", String(112 - hop * 2));
    part("shadow").setAttribute("opacity", String(1 - hop / 28));

    // The face slides further than the body turns, which makes the body look round.
    part("face").setAttribute("transform", `translate(${CENTER + look.x * 18} ${now.place.y + look.y * 11}) scale(${now.place.scale})`);
    const isBlinking = time % BLINK_EVERY_SECONDS > BLINK_EVERY_SECONDS - BLINK_SECONDS;
    const eye = buildEye(isBlinking ? 1 : face.eyeHeight, face.eyeArch);
    // An open eye is a thick dot, and a closed one a thinner line.
    const thickness = 13 - 5 * Math.abs(face.eyeArch);
    part("eyes").setAttribute("stroke-width", String(thickness));
    part("eyeShadow").setAttribute("stroke-width", String(thickness + 1));
    part("softEyeShadow").setAttribute("stroke-width", String(thickness + 6));
    part("leftEye").setAttribute("d", eye);
    part("rightEye").setAttribute("d", eye);
    part("leftEye").setAttribute("transform", `translate(-27 0) rotate(${-face.eyeTilt})`);
    part("rightEye").setAttribute("transform", `translate(27 0) rotate(${face.eyeTilt})`);
    // The spark of light fades when the eyes close.
    part("sparks").setAttribute("opacity", String(isBlinking ? 0 : 1 - Math.abs(face.eyeArch)));
    part("sparks").setAttribute("transform", `translate(0 ${-face.eyeHeight * 0.55})`);
    part("mouth").setAttribute("d", buildMouth(face.smile, face.mouthOpen));
    part("cheeks").setAttribute("opacity", String(face.blush * 0.55));
  });

  return (
    <svg ref={drawing} viewBox="0 0 300 270" role="img" aria-label={`Genie looks ${feeling}`} className={className} style={{ color: mood.tint, overflow: "visible", transition: "color 600ms" }}>
      <defs>
        <radialGradient id={`${id}shadow`}>
          <stop offset="0" stopColor="#000" stopOpacity="0.95" />
          <stop offset="0.55" stopColor="#000" stopOpacity="0.6" />
          <stop offset="1" stopColor="#000" stopOpacity="0" />
        </radialGradient>
        <radialGradient id={`${id}floor`}>
          <stop offset="0" stopColor="currentColor" stopOpacity="0.5" />
          <stop offset="0.6" stopColor="currentColor" stopOpacity="0.16" />
          <stop offset="1" stopColor="currentColor" stopOpacity="0" />
        </radialGradient>
        <radialGradient id={`${id}cheek`}>
          <stop offset="0.2" stopColor="#ff3d70" />
          <stop offset="1" stopColor="#ff3d70" stopOpacity="0" />
        </radialGradient>
        {/* Lighter at the top, so the eyes look like shiny beads. */}
        <linearGradient id={`${id}bead`} gradientUnits="userSpaceOnUse" x1="0" y1="-20" x2="0" y2="16">
          <stop offset="0" stopColor="#5a4a6b" />
          <stop offset="0.5" stopColor="#1f1228" />
          <stop offset="1" stopColor="#0c0610" />
        </linearGradient>
        <linearGradient id={`${id}insideMouth`} gradientUnits="userSpaceOnUse" x1="0" y1="32" x2="0" y2="58">
          <stop offset="0" stopColor="#3a0618" />
          <stop offset="1" stopColor="#d2466b" />
        </linearGradient>
      </defs>
      {/* The page is almost black, so a pool of light on the floor is what makes the shadow visible. */}
      <ellipse cx={CENTER} cy={GROUND + 4} rx="165" ry="24" fill={`url(#${id}floor)`} />
      <ellipse data-part="shadow" cx={CENTER + 6} cy={GROUND + 1} ry="13" fill={`url(#${id}shadow)`} />
      <g data-part="whole">
        {MOODS.map(({ name, body }) => (
          <image key={name} data-part={name} href={body} width="300" height="270" />
        ))}
        <g data-part="face">
          <g data-part="cheeks" fill={`url(#${id}cheek)`}>
            <ellipse cx="-46" cy="17" rx="17" ry="12" />
            <ellipse cx="46" cy="17" rx="17" ry="12" />
          </g>
          {/* The light comes from the upper left, so the eyes throw a shadow to the lower right. */}
          <g stroke="#1a0a14" strokeLinecap="round" fill="none">
            <g data-part="softEyeShadow" transform="translate(2.5 4)" opacity="0.14">
              <use href={`#${id}leftEye`} />
              <use href={`#${id}rightEye`} />
            </g>
            <g data-part="eyeShadow" transform="translate(1.5 2.5)" opacity="0.3">
              <use href={`#${id}leftEye`} />
              <use href={`#${id}rightEye`} />
            </g>
          </g>
          <g data-part="eyes" stroke={`url(#${id}bead)`} strokeLinecap="round" fill="none">
            <path id={`${id}leftEye`} data-part="leftEye" />
            <path id={`${id}rightEye`} data-part="rightEye" />
          </g>
          <g data-part="sparks" fill="#fff">
            <circle cx="-29" r="2.8" />
            <circle cx="25" r="2.8" />
          </g>
          {/* The mouth is pressed into the clay: its lower edge catches the light. */}
          <g transform="translate(0.8 2.2)" opacity="0.4" fill="none" stroke="#fff" strokeWidth="5" strokeLinejoin="round">
            <use href={`#${id}mouth`} />
          </g>
          <g fill={`url(#${id}insideMouth)`} stroke="#1d1026" strokeWidth="4.5" strokeLinejoin="round">
            <path id={`${id}mouth`} data-part="mouth" />
          </g>
        </g>
      </g>
    </svg>
  );
}

/** One eye as a thick curved line: upright when open, and an arch when happy or asleep. */
function buildEye(height: number, arch: number): string {
  const bend = Math.abs(arch);
  const width = 11 * bend;
  const openHeight = height * (1 - bend);
  // A sleepy lid is flatter than a happy arch.
  const depth = arch > 0 ? 13 : 5;
  return `M${-width} ${-openHeight + 4 * arch}Q0 ${-depth * arch} ${width} ${openHeight + 4 * arch}`;
}

/** The mouth is two curves between the same corners. Pulling the lower one down opens it. */
function buildMouth(smile: number, open: number): string {
  const upper = 32 + smile * 11;
  return `M-16 32Q0 ${upper} 16 32Q0 ${upper + open * 28} -16 32Z`;
}
