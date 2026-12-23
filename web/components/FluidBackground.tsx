"use client";

import { useEffect, useRef } from "react";
import type { Color } from "@/lib/moods";
import { moveTowards, useAnimation } from "@/lib/useAnimation";

/** The picture is soft, so it is drawn at a quarter of the size and stretched. That keeps phones cool. */
const SCALE = 0.25;

/** Two triangles that cover the whole canvas. */
const CORNERS = new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]);

const VERTEX_CODE = `attribute vec2 corner; void main() { gl_Position = vec4(corner, 0.0, 1.0); }`;

/**
 * Runs on the graphics card, once for every pixel. It bends the position with sine waves a few times,
 * each finer than the last, so straight bands of colour turn into something that flows like liquid.
 */
const PIXEL_CODE = `
precision highp float;
uniform vec2 size;
uniform float time;
uniform vec3 colors[3];

void main() {
  vec2 screen = gl_FragCoord.xy / size;
  vec2 place = (gl_FragCoord.xy - 0.5 * size) / min(size.x, size.y) * 1.5;
  for (float i = 1.0; i < 5.0; i++) {
    place.x += 0.55 / i * sin(i * 1.6 * place.y + time * 0.35 + i);
    place.y += 0.45 / i * cos(i * 1.4 * place.x + time * 0.28 + i * 2.0);
  }
  float first = 0.5 + 0.5 * sin(place.x * 1.7 + place.y);
  float second = 0.5 + 0.5 * cos(place.y * 1.9 - time * 0.2);
  vec3 color = mix(mix(colors[1], colors[0], first), colors[2], second * 0.6);

  // Bright folds, then dark towards the bottom so the page grows out of it.
  color *= 0.45 + 0.6 * first * second + 0.15 * second;
  color = mix(vec3(0.043, 0.043, 0.063), color, smoothstep(-0.05, 0.75, screen.y));
  // A little noise hides the stripes that smooth dark colours show on many screens.
  color += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) * 0.02;
  gl_FragColor = vec4(color, 1.0);
}`;

type Painter = { gl: WebGLRenderingContext; program: WebGLProgram };

/** Colour that flows slowly behind the page. Without WebGL the page keeps its plain violet glow. */
export function FluidBackground({ colors }: { colors: [Color, Color, Color] }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const painter = useRef<Painter | null>(null);
  // Nine numbers: red, green and blue of each colour, from 0 to 1.
  const shown = useRef(colors.flat().map((value) => value / 255));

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
    gl.uniform3fv(gl.getUniformLocation(program, "colors"), shown.current);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  });

  return <canvas ref={canvas} aria-hidden="true" className="pointer-events-none fixed inset-0 -z-10 size-full" />;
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
