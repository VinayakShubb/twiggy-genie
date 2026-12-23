"use client";

import { useEffect, useId, useRef } from "react";
import { FACES, type Face, type Feeling } from "@/lib/genieFace";
import type { Color, Mood } from "@/lib/moods";
import { moveTowards, useAnimation } from "@/lib/useAnimation";

const CENTER = 150;
const BODY_RADIUS = 88;
/** Enough points for a smooth edge, and few enough to redraw 60 times a second. */
const POINTS = 72;
const BLINK_EVERY_SECONDS = 3.7;
const BLINK_SECONDS = 0.13;
const FACE_PARTS = Object.keys(FACES.calm) as (keyof Face)[];

type Props = { mood: Mood; feeling: Feeling; /** Change this number to make Genie wobble. */ pokes?: number; className?: string };

/**
 * Genie, drawn by code so that it is always moving. The mood gives the shape and colour, and the feeling gives the face.
 * React draws it once. After that each frame changes the drawing directly, because 60 React updates a second would be slow.
 */
export function Genie({ mood, feeling, pokes = 0, className }: Props) {
  const id = useId();
  const drawing = useRef<SVGSVGElement>(null);
  const pointer = useRef({ x: 0, y: 0 });
  // What is on screen right now. Every frame moves it a little towards the current mood and feeling.
  const shown = useRef({
    face: { ...FACES[feeling] } as Face,
    color: [...mood.body] as Color,
    radii: Array.from({ length: POINTS }, () => 0.6),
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
    now.color = now.color.map((value, index) => moveTowards(value, mood.body[index], 6, step)) as Color;
    now.radii = now.radii.map((radius, index) => moveTowards(radius, mood.shape(getAngle(index)), 7, step));
    now.look.x = moveTowards(now.look.x, pointer.current.x, 7, step);
    now.look.y = moveTowards(now.look.y, target.lookY || pointer.current.y, 7, step);
    // A spring: pulled back to 0, and slowed down a little all the time.
    now.squashSpeed += (-190 * now.squash - 9 * now.squashSpeed) * step;
    now.squash += now.squashSpeed * step;

    const { face, look } = now;
    const part = (name: string) => drawing.current!.querySelector(`[data-part="${name}"]`)!;
    const hop = Math.abs(Math.sin(time * 5)) * 16 * face.hop;
    const stretch = now.squash * 0.7 + Math.sin(time * 2) * 0.012;
    const body = buildBody(now.radii, time);
    part("body").setAttribute("d", body);
    part("outline").setAttribute("d", body);
    part("whole").setAttribute(
      "transform",
      `translate(${CENTER} ${236 - hop}) rotate(${look.x * 4 + Math.sin(time * 1.3) * 1.5}) scale(${1 + stretch} ${1 - stretch}) translate(${-CENTER} -236)`,
    );
    part("shadow").setAttribute("rx", String(66 - hop));
    part("light").setAttribute("stop-color", mix(now.color, [255, 255, 255], 0.55));
    part("middle").setAttribute("stop-color", mix(now.color, [255, 255, 255], 0));
    part("dark").setAttribute("stop-color", mix(now.color, [50, 0, 60], 0.45));

    // The face slides further than the body turns, which makes the body look round.
    part("face").setAttribute("transform", `translate(${CENTER + look.x * 20} ${156 + look.y * 13})`);
    const isBlinking = time % BLINK_EVERY_SECONDS > BLINK_EVERY_SECONDS - BLINK_SECONDS;
    const eye = buildEye(isBlinking ? 1 : face.eyeHeight, face.eyeArch);
    // An open eye is a thick dot, and a closed one a thinner line.
    part("eyes").setAttribute("stroke-width", String(13 - 5 * Math.abs(face.eyeArch)));
    part("leftEye").setAttribute("d", eye);
    part("rightEye").setAttribute("d", eye);
    part("leftEye").setAttribute("transform", `translate(-27 0) rotate(${-face.eyeTilt})`);
    part("rightEye").setAttribute("transform", `translate(27 0) rotate(${face.eyeTilt})`);
    part("mouth").setAttribute("d", buildMouth(face.smile, face.mouthOpen));
    part("cheeks").setAttribute("opacity", String(face.blush * 0.55));
    const top = CENTER + 6 - now.radii[0] * BODY_RADIUS;
    part("twig").setAttribute(
      "transform",
      `translate(${CENTER} ${top + 5}) rotate(${Math.sin(time * 2.2) * 6 - look.x * 10 + now.squashSpeed * 4})`,
    );
  });

  return (
    <svg ref={drawing} viewBox="0 0 300 270" role="img" aria-label={`Genie looks ${feeling}`} className={className}>
      <defs>
        <radialGradient id={`${id}body`} cx="0.34" cy="0.24" r="0.85">
          <stop data-part="light" offset="0" />
          <stop data-part="middle" offset="0.42" />
          <stop data-part="dark" offset="1" />
        </radialGradient>
        <radialGradient id={`${id}shine`}>
          <stop offset="0" stopColor="#fff" stopOpacity="0.75" />
          <stop offset="1" stopColor="#fff" stopOpacity="0" />
        </radialGradient>
        <radialGradient id={`${id}shadow`}>
          <stop offset="0" stopColor="#000" stopOpacity="0.5" />
          <stop offset="1" stopColor="#000" stopOpacity="0" />
        </radialGradient>
        {/* Keeps the highlight inside the body. */}
        <clipPath id={`${id}outline`}>
          <path data-part="outline" />
        </clipPath>
      </defs>
      <ellipse data-part="shadow" cx={CENTER} cy="248" rx="66" ry="12" fill={`url(#${id}shadow)`} />
      <g data-part="whole">
        <g data-part="twig">
          <path d="M0 6Q-3-10 3-24" stroke="#7a4a2b" strokeWidth="6" strokeLinecap="round" fill="none" />
          <path d="M2-18Q8-40 34-36Q28-14 2-18z" fill="#58c26d" />
          <path d="M4-19Q14-28 27-33" stroke="#2f8f49" strokeWidth="2" strokeLinecap="round" fill="none" />
        </g>
        <path data-part="body" fill={`url(#${id}body)`} />
        <g clipPath={`url(#${id}outline)`}>
          <ellipse cx="116" cy="108" rx="30" ry="17" fill={`url(#${id}shine)`} transform="rotate(-32 116 108)" />
        </g>
        <g data-part="face">
          <g data-part="cheeks" fill="#ff4f7b">
            <ellipse cx="-46" cy="17" rx="11" ry="7" />
            <ellipse cx="46" cy="17" rx="11" ry="7" />
          </g>
          <g data-part="eyes" stroke="#1d1026" strokeLinecap="round" fill="none">
            <path data-part="leftEye" />
            <path data-part="rightEye" />
          </g>
          <path data-part="mouth" fill="#6b1230" stroke="#1d1026" strokeWidth="5" strokeLinejoin="round" />
        </g>
      </g>
    </svg>
  );
}

/** The direction of one point on the edge, from -180 to 180 degrees in radians. 0 is straight up. */
function getAngle(index: number): number {
  const angle = (index / POINTS) * 2 * Math.PI;
  return angle > Math.PI ? angle - 2 * Math.PI : angle;
}

/** The outline of the body. Two slow waves run around the edge, so it looks soft. Curves between the points hide the corners. */
function buildBody(radii: number[], time: number): string {
  const points = radii.map((radius, index) => {
    const angle = getAngle(index);
    const wave = 0.014 * Math.sin(3 * angle + time * 1.6) + 0.01 * Math.sin(2 * angle - time * 1.1);
    const distance = (radius + wave) * BODY_RADIUS;
    return [CENTER + Math.sin(angle) * distance, CENTER + 6 - Math.cos(angle) * distance];
  });
  // Each curve bends around one point and ends halfway to the next.
  const curves = points.map(([x, y], index) => {
    const [nextX, nextY] = points[(index + 1) % POINTS];
    return `${x.toFixed(1)} ${y.toFixed(1)} ${((x + nextX) / 2).toFixed(1)} ${((y + nextY) / 2).toFixed(1)}`;
  });
  const [lastX, lastY] = points[POINTS - 1];
  const start = `${((lastX + points[0][0]) / 2).toFixed(1)} ${((lastY + points[0][1]) / 2).toFixed(1)}`;
  return `M${start}Q${curves.join(" ")}Z`;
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

/** Blend two colours. An amount of 0 keeps the first one. */
function mix(first: Color, second: Color, amount: number): string {
  return `rgb(${first.map((value, index) => Math.round(value + (second[index] - value) * amount)).join(" ")})`;
}
