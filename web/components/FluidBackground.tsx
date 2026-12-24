"use client";

import { useEffect, useRef } from "react";
import type { Mood } from "@/lib/moods";
import { moveTowards, useAnimation } from "@/lib/useAnimation";

/** The picture is soft, so it is drawn at a quarter of the size and stretched. That keeps phones cool. */
const SCALE = 0.25;

/** Two triangles that cover the whole canvas. */
const CORNERS = new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]);

const VERTEX_CODE = `attribute vec2 corner; void main() { gl_Position = vec4(corner, 0.0, 1.0); }`;

/**
 * Runs on the graphics card, once for every pixel. Sine waves bend the position a few times, so the shapes flow like liquid.
 * Each pixel then gets a "heat". Like a weather map, more heat means a colour closer to the middle of the shape.
 */
const PIXEL_CODE = `
precision highp float;
uniform vec2 size;
uniform float time;
uniform float strength;
uniform vec3 colors[4];

void main() {
  vec2 screen = gl_FragCoord.xy / size;
  vec2 place = (gl_FragCoord.xy - 0.5 * size) / min(size.x, size.y) * 1.25;
  // How far this pixel is from the middle of the screen, where the words are.
  float away = length((screen - 0.5) * vec2(1.6, 1.6));

  for (float i = 1.0; i < 4.0; i++) {
    place.x += 0.50 / i * sin(i * 1.3 * place.y + time * 0.30 + i * 1.7);
    place.y += 0.42 / i * cos(i * 1.2 * place.x + time * 0.24 + i * 2.3);
  }
  float ripples = 0.5 + 0.5 * sin(length(place - vec2(0.2, 0.1)) * 5.2 + time * 0.35);
  // The glow leans in towards the middle and back out again, like slow breathing.
  float edge = 0.35 - 0.06 * sin(time * 0.4);
  float heat = ripples * smoothstep(edge, edge + 0.68, away) * strength;

  vec3 color = vec3(0.082, 0.082, 0.09);
  color = mix(color, colors[0], smoothstep(0.10, 0.34, heat));
  color = mix(color, colors[1], smoothstep(0.32, 0.50, heat));
  color = mix(color, colors[2], smoothstep(0.50, 0.68, heat));
  color = mix(color, colors[3], smoothstep(0.70, 0.92, heat));
  gl_FragColor = vec4(color, 1.0);
}`;

/** How strong the glow is where people read text right on top of it. */
export const READING_GLOW = 0.42;

type Painter = { gl: WebGLRenderingContext; program: WebGLProgram };

type Props = { colors: Mood["background"]; /** From 0 to 1. Lower it where people read. */ strength?: number };

/** Glowing shapes that flow in from the edges of the screen. Without WebGL the page keeps its plain violet glow. */
export function FluidBackground({ colors, strength = 1 }: Props) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const painter = useRef<Painter | null>(null);
  // Twelve numbers: red, green and blue of each colour, from 0 to 1.
  const shown = useRef(colors.flat().map((value) => value / 255));
  const shownStrength = useRef(strength);

  useEffect(() => {
    painter.current = createPainter(canvas.current!);
    return () => {
      painter.current = null;
    };
  }, []);

  useAnimation((time, step) => {
    if (!painter.current) return;
    const { gl, program } = painter.current;
    const target = colors.flat();
    shown.current = shown.current.map((value, index) => moveTowards(value, target[index] / 255, 3, step));
    shownStrength.current = moveTowards(shownStrength.current, strength, 3, step);

    const width = Math.ceil(canvas.current!.clientWidth * SCALE);
    const height = Math.ceil(canvas.current!.clientHeight * SCALE);
    if (gl.canvas.width !== width || gl.canvas.height !== height) {
      gl.canvas.width = width;
      gl.canvas.height = height;
      gl.viewport(0, 0, width, height);
    }
    gl.uniform2f(gl.getUniformLocation(program, "size"), width, height);
    // Starting later skips the first seconds, when the waves are still lined up.
    gl.uniform1f(gl.getUniformLocation(program, "time"), time + 20);
    gl.uniform1f(gl.getUniformLocation(program, "strength"), shownStrength.current);
    gl.uniform3fv(gl.getUniformLocation(program, "colors"), shown.current);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  });

  return (
    <div aria-hidden="true" className="pointer-events-none fixed inset-0 -z-10">
      <canvas ref={canvas} className="size-full" />
      <div className="grain absolute inset-0" />
    </div>
  );
}

/** Send the two small programs to the graphics card. Returns null when the browser has no WebGL. */
function createPainter(canvas: HTMLCanvasElement): Painter | null {
  const gl = canvas.getContext("webgl", { antialias: false });
  if (!gl) return null;

  const program = gl.createProgram();
  for (const [type, code] of [
    [gl.VERTEX_SHADER, VERTEX_CODE],
    [gl.FRAGMENT_SHADER, PIXEL_CODE],
  ] as const) {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, code);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    console.error("The moving background could not start:", gl.getProgramInfoLog(program));
    return null;
  }
  gl.useProgram(program);

  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, CORNERS, gl.STATIC_DRAW);
  const corner = gl.getAttribLocation(program, "corner");
  gl.enableVertexAttribArray(corner);
  gl.vertexAttribPointer(corner, 2, gl.FLOAT, false, 0, 0);
  return { gl, program };
}
