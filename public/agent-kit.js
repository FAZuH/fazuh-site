import { icons, sprites } from "./agent-sprites.js";

export const ink = "#100f22";
export const cream = "#fff4bb";
export const gold = "#ffb461";
export const mint = "#83fee0";
export const rose = "#ff7f8f";

export const clamp = (n, low = 0, high = 1) => Math.max(low, Math.min(high, n));
export const ease = t => t * t * (3 - 2 * t);
export const during = (age, from, length) => clamp((age - from) / length);
export const between = ([x, y], [u, v], t) => [x + (u - x) * t, y + (v - y) * t];

export function hash(n) {
  const x = Math.sin(n * 127.1 + 11.7) * 43758.5453;
  return x - Math.floor(x);
}

export function trace(at, steps = 300) {
  const line = [];
  for (let i = 0; i <= steps; i++) {
    const [x, y] = at(i / steps).map(Math.round);
    const last = line.at(-1);
    if (!last || last[0] !== x || last[1] !== y) line.push([x, y]);
  }
  return line;
}

export function bend(a, control, b) {
  return trace(t => between(between(a, control, t), between(control, b, t), t));
}

export const along = (line, t) => line[Math.round(clamp(t) * (line.length - 1))];

export function follow(points, t) {
  const lengths = points.slice(1).map((point, i) => Math.hypot(point[0] - points[i][0], point[1] - points[i][1]));
  let left = clamp(t) * lengths.reduce((sum, n) => sum + n, 0);
  for (let i = 0; i < lengths.length; i++) {
    if (left <= lengths[i]) return between(points[i], points[i + 1], left / (lengths[i] || 1));
    left -= lengths[i];
  }
  return points.at(-1);
}

const made = new Map();

function once(key, width, height, paint) {
  if (!made.has(key)) {
    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    paint(canvas.getContext("2d"));
    made.set(key, canvas);
  }
  return made.get(key);
}

function tint(ctx, color) {
  ctx.globalCompositeOperation = "source-in";
  ctx.fillStyle = color;
  ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height);
}

export function createPen(ctx, { views, parts }) {
  function rect(x, y, width, height, color) {
    ctx.fillStyle = color;
    ctx.fillRect(Math.round(x), Math.round(y), width, height);
  }

  function sprite(name, x, y, frame = 0, height = sprites[name][3]) {
    const [sx, sy, w] = sprites[name];
    ctx.drawImage(views, sx + frame * w, sy, w, height, Math.round(x), Math.round(y), w, height);
  }

  function part(sx, sy, w, h, x, y) {
    ctx.drawImage(parts, sx, sy, w, h, Math.round(x), Math.round(y), w, h);
  }

  function tile(name, x, y, width, height) {
    const [sx, sy, w, h] = sprites[name];
    for (let v = 0; v < height; v += h) {
      for (let u = 0; u < width; u += w) {
        const cw = Math.min(w, width - u);
        const ch = Math.min(h, height - v);
        ctx.drawImage(views, sx, sy, cw, ch, x + u, y + v, cw, ch);
      }
    }
  }

  function text(words, x, y, color, align = 0) {
    const [sx, sy] = sprites.type;
    const label = once(`${color} ${words}`, Math.max(1, words.length * 6), 10, pen => {
      for (let i = 0; i < words.length; i++) {
        const cell = words.charCodeAt(i) - 32;
        pen.drawImage(views, sx + cell % 16 * 6, sy + (cell >> 4) * 10, 6, 10, i * 6, 0, 6, 10);
      }
      tint(pen, color);
    });
    ctx.drawImage(label, Math.round(x - align * (label.width - 1)), Math.round(y));
  }

  function icon(name, x, y, color) {
    const [sx, sy] = sprites.icon;
    const cell = once(`icon ${name} ${color}`, 12, 12, pen => {
      pen.drawImage(views, sx + icons.indexOf(name) * 12, sy, 12, 12, 0, 0, 12, 12);
      tint(pen, color);
    });
    ctx.drawImage(cell, Math.round(x), Math.round(y));
  }

  function glow(x, y, radius, color, alpha = 1) {
    if (alpha <= 0) return;
    const bloom = once(`glow ${color}`, 64, 64, pen => {
      const fade = pen.createRadialGradient(32, 32, 0, 32, 32, 32);
      fade.addColorStop(0, "#fff");
      fade.addColorStop(.4, "#ffffff70");
      fade.addColorStop(1, "#fff0");
      pen.fillStyle = fade;
      pen.fillRect(0, 0, 64, 64);
      tint(pen, color);
    });
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    ctx.globalAlpha *= Math.min(1, alpha);
    ctx.drawImage(bloom, x - radius, y - radius, radius * 2, radius * 2);
    ctx.restore();
  }

  function fade(alpha, paint) {
    if (alpha <= 0) return;
    const before = ctx.globalAlpha;
    ctx.globalAlpha = before * Math.min(1, alpha);
    paint();
    ctx.globalAlpha = before;
  }

  function card(x, y, width, height, fill, edge = ink) {
    rect(x + 1, y, width - 2, height, edge);
    rect(x, y + 1, width, height - 2, edge);
    rect(x + 1, y + 1, width - 2, height - 2, fill);
  }

  // The tail points at x, y. With `below`, the bubble hangs under that point.
  function bubble(words, x, y, below = false) {
    const width = words.length * 6 + 9;
    const left = clamp(Math.round(x - width / 2), 2, ctx.canvas.width - width - 2);
    const top = Math.round(y) + (below ? 4 : -19);
    const tail = below ? top - 2 : top + 14;
    card(left, top, width, 15, cream);
    rect(x - 2, tail + (below ? 1 : 0), 5, 2, ink);
    rect(x - 1, tail + (below ? 0 : 2), 3, 1, ink);
    rect(x - 1, tail + (below ? 1 : -1), 3, 3, cream);
    text(words, left + 5, top + 4, "#3b1830");
  }

  function line(pixels, color, from = 0, to = 1, size = 1) {
    ctx.fillStyle = color;
    const half = size >> 1;
    const end = Math.round(clamp(to) * pixels.length);
    for (let i = Math.round(clamp(from) * pixels.length); i < end; i++) {
      ctx.fillRect(pixels[i][0] - half, pixels[i][1] - half, size, size);
    }
  }

  function burst(x, y, age, color, count = 12, length = 700) {
    if (age < 0 || age > length) return;
    const t = age / length;
    for (let i = 0; i < count; i++) {
      const turn = i * 2.4 + hash(i) * .8;
      const far = (10 + 22 * hash(i + 7)) * Math.sqrt(t);
      const size = t < .5 ? 2 : 1;
      rect(x + Math.cos(turn) * far, y + Math.sin(turn) * far + 14 * t * t, size, size, i % 3 ? color : cream);
    }
  }

  return { ctx, rect, sprite, part, tile, text, icon, glow, fade, card, bubble, line, burst };
}

export function createLayer(width, height, sheets) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  return createPen(canvas.getContext("2d"), sheets);
}

const helpers = { planner: 188, reviewer: 262 };

export function robot(pen, role, x, y, pose) {
  if (role in helpers) pen.part(pose * 68, helpers[role], 68, 74, x - 34, y - 73);
  else pen.sprite(role, x - 34, y - 73, pose);
}

export function stance(time, busy, seed = 0) {
  const cycle = (time + seed * 1320) % 4180;
  if (cycle < 160) return 1;
  if (busy) return [0, 5, 4, 5, 2][Math.floor(cycle / 230) % 5];
  return cycle > 1200 && cycle < 2300 ? 2 : 0;
}
