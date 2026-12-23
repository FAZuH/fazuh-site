import { animate } from "./motion.js";
import { bulbs, cable, sleeper } from "./scenery-data.js";

const { abs, cos, floor, max, min, round, sin, PI } = Math;
const mix = (a, b, t) => a + (b - a) * t;
let ctx;
let fade = 1;

function dot(x, y, color, alpha = 1, w = 1, h = 1) {
  ctx.globalAlpha = max(0, min(1, alpha * fade));
  ctx.fillStyle = color;
  ctx.fillRect(round(x), round(y), w, h);
}

function walk(points) {
  const path = [];
  for (let i = 1; i < points.length; i++) {
    const [[x, y], [u, v]] = [points[i - 1], points[i]];
    const steps = max(abs(u - x), abs(v - y));
    for (let s = 0; s < steps; s++) path.push([round(mix(x, u, s / steps)), round(mix(y, v, s / steps))]);
  }
  return [...path, points.at(-1)];
}

function kite(time, [x, y], [u, v], [left, right], size) {
  u += 9 * sin(time / 2700 + x) + 4 * sin(time / 1130);
  v += 5 * sin(time / 1900 + x);
  const steps = round(abs(u - x));
  for (let i = 0; i < steps; i += 1) {
    const t = i / steps;
    dot(mix(x, u, t), mix(y, v, t) + 26 * t * (1 - t), "#ffd9c4", .42);
  }
  for (let j = -size; j <= size + 2; j++) {
    const half = j < 0 ? size + j : round((size + 2 - j) * size / (size + 2));
    dot(u - half, v + j, left, 1, half + 1);
    dot(u + 1, v + j, right, 1, half);
  }
  for (let i = 0; i < size * 3; i++) {
    dot(u + 2.4 * sin(i / 2.2 - time / 240) * i / 12, v + size + 2 + i, i % 4 < 2 ? left : "#fff3de", .9);
  }
}

const rooms = [[49, 128, 6], [97, 130, 6], [109, 130, 6], [255, 129, 6], [397, 130, 6], [224, 117, 7],
  [211, 132, 7], [237, 132, 7], [522, 143, 7], [535, 143, 7]];

function dusk(time) {
  rooms.forEach(([x, y, w], i) => {
    const lit = 7 * sin(time / (4300 + 790 * i) + i * 1.9) - .8;
    dot(x, y, "#ffb45c", lit, w, 7);
    dot(x, y, "#ffe3a0", lit, w, 2);
    dot(x + (w >> 1), y, "#2a1430", lit, 1, 7);
  });
  for (const [x, y] of [[214, 26], [616, 20]]) dot(x - 1, y - 1, "#ff5a4e", .8 * max(0, sin(time / 640 + x)), 3, 3);
  for (let i = 0; i < 8; i++) {
    const t = (time / 3400 + i / 8) % 1;
    const size = 2 + round(t * 3);
    dot(290 + 3 * sin(t * 6 + i) + t * 9, 140 - t * 36, "#f2cfd6", .26 * (1 - t) * min(1, t * 6), size, size);
  }
  for (let i = 0; i < 7; i++) {
    const x = 740 - (time / 44 + 260 + i * 9 + (i % 3) * 5) % 860;
    const lift = round(1.4 * sin(time / 95 + i * 2));
    const y = 30 + (i % 4) * 5 + 6 * sin(x / 70);
    dot(x - 2, y - lift, "#1d0f27", 1, 2);
    dot(x, y, "#1d0f27", 1);
    dot(x + 1, y - lift, "#1d0f27", 1, 2);
  }
  kite(time, [301, 128], [342, 38], ["#7fe0c8", "#2f8f94"], 4);
  kite(time, [532, 92], [446, 32], ["#fff0d8", "#f2545b"], 6);
  for (let i = 0; i < 7; i++) {
    const flick = (i / 6) ** 2 * (3 + 3 * sin(time / 700) * max(0, sin(time / 2900)));
    dot(622 + i, 132 - flick, i > 4 ? "#a34a2c" : "#f3913f", 1, 1, 2);
  }
}

const route = walk(cable);

function strait(time) {
  for (let i = 0; i < 6; i++) {
    const back = i % 3 === 2;
    const t = (time / 9500 + i / 6) % 1;
    const head = floor((back ? 1 - t : t) * (route.length - 1));
    for (let j = 15; j >= 0; j--) {
      const point = route[head + (back ? j : -j)];
      if (!point) continue;
      const size = j < 3 ? 3 : 1;
      dot(point[0] - (size >> 1), point[1] - (size >> 1), back ? "#9dfbe6" : "#fff4b4", 1 - j / 16, size, size);
    }
  }
  const nose = 760 - (time * .055 + 420) % 1150;
  for (let car = 0; car < 4; car++) {
    const left = max(567, nose + car * 34);
    const width = min(719, nose + car * 34 + 33) - left;
    if (width <= 0) continue;
    dot(left, 122, "#d5def2", 1, width, 9);
    dot(left, 129, "#d8504e", 1, width, 1);
    for (let x = nose + car * 34 + 3; x < nose + car * 34 + 30; x += 7) {
      if (x > 567 && x < 714) dot(x, 124, "#ffdf94", 1, 5, 3);
    }
  }
  for (let i = 0; i < 20; i++) {
    const on = sin(time / (190 + 37 * (i % 7)) + i * 2.4) > .3;
    if (on) dot(520 + (i % 4) * 9 + i % 3, 108 + 3 * floor(i / 4), i % 5 ? "#c9fff2" : "#ffd58a", 1);
  }
  for (let i = 0; i < 24; i++) {
    const a = i * PI / 12;
    dot(627 + 24 * cos(a), 52 + 24 * sin(a), "#ffffff", max(0, sin(2 * a - time / 800)) ** 2, 2, 2);
  }
  for (let i = 0; i < 7; i++) {
    const t = (time / 1100 + i / 7) % 1;
    dot(461 - 16 * t, 71 + 19 * t * t - 3 * sin(t * PI), "#ffffff", .9, 1, 2);
  }
  for (let i = 0; i < 11; i++) {
    const t = (time * .000042 + i * .027 + (i % 3) * .01) % 1;
    const x = mix(466, 262, t);
    const y = 108 + (i * 7) % 13 + 3 * sin(time / 900 + i);
    const seen = min(1, 8 * t, 8 * (1 - t));
    dot(x, y, "#9be0ea", seen, 3);
    dot(x + 4, y + round(sin(time / 130 + i)), "#5fa9c8", seen);
  }
  for (let i = 0; i < 9; i++) {
    const t = (time / 6200 + i / 9) % 1;
    dot(348 + (i % 3) * 31 + 2 * sin(t * 14 + i), 160 - t * 68, "#b9eef5", .7 * (1 - t), 1 + i % 2, 1 + i % 2);
  }
  for (let i = 0; i < 15; i++) {
    dot(242 + i * 15, 88 + (i * 5) % 4, "#effcff", max(0, sin(time / 620 + i * 2.3)) ** 4, 3);
  }
}

const gears = new Image();
gears.src = "art/scenery/gears.webp";

function bench(time) {
  if (gears.complete && gears.naturalWidth) {
    ctx.globalAlpha = 1;
    ctx.drawImage(gears, 90 * (floor(time / 170) % 6), 0, 90, 74, 628, 26, 90, 74);
  }
  for (let i = 0; i < 4; i++) {
    const height = 4 + round(2.4 * sin(time / 105 + i * 2.1));
    dot(149 + i * 4, 85 - height, "#fff0a6", .8, 3, height);
  }
  dot(246, 56, "#ffffff", .5 + .5 * sin(time / 700), 3, 3);
  const nap = (time / 3000) % 1;
  const z = 225 + 2 * sin(nap * 6);
  for (const [dx, dy, w] of [[0, 0, 3], [1, 1, 1], [0, 2, 3]]) {
    dot(z + dx, 20 - nap * 12 + dy, "#cfe8e4", sin(nap * PI), w);
  }
  [[308, "#c9fff2"], [326, "#ffe2a4"], [344, "#ffc4de"]].forEach(([x, color], i) => {
    const hop = round(max(0, sin(time / 420 + i * 2)) * 2);
    dot(x + 4, 59 - hop, color, .55 + .45 * sin(time / 530 + i * 2), 5, 3);
  });
  if (time % 5600 > 4700) {
    for (const x of [321, 334]) {
      dot(x, 73, "#f3913f", 1, 5, 4);
      dot(x, 73, "#24112c", 1, 4, 4);
      dot(x + 1, 74, "#c6f58c", 1, 2, 2);
    }
  }
  const crawl = 380 + (time * .011) % 150;
  dot(crawl, 57, "#3fbf8a", 1, 5, 2);
  dot(crawl + 5, 58, "#1d6b5a", 1, 1);
  for (let i = 0; i < 3; i++) dot(crawl + i * 2, 59, "#1d6b5a", floor(time / 160 + i) % 2 ? 1 : .2);
}

const halo = document.createElement("canvas");
halo.width = halo.height = 39;
const light = halo.getContext("2d");
if (light) {
  const warm = light.createRadialGradient(19.5, 19.5, 1, 19.5, 19.5, 19);
  warm.addColorStop(0, "#ffd28acc");
  warm.addColorStop(.3, "#ffab5a66");
  warm.addColorStop(1, "#ffab5a00");
  light.fillStyle = warm;
  light.fillRect(0, 0, 39, 39);
}

function festoon(time) {
  bulbs.forEach(([x, y], i) => {
    const loose = i === 14 && time % 9000 < 700 && floor(time / 90) % 2;
    ctx.globalAlpha = loose ? 0 : fade * (.24 + .24 * sin(time / 1300 + i * 1.7));
    ctx.drawImage(halo, x - 19, y - 14);
    if (loose) dot(x - 1, y + 4, "#5a3d3c", 1, 4, 4);
  });
}

const outline = sleeper.lines.map(line => walk(line.map(i => sleeper.stars[i]))).flat();

function night(time) {
  const head = floor(time / 26) % 460 - 40;
  for (let i = 0; i < 40; i++) {
    const point = outline[head - i];
    if (point) dot(...point, "#dbe6ff", 1 - i / 40);
  }
  sleeper.stars.forEach(([x, y], i) => {
    const glow = max(0, sin(time / (900 + 60 * i) + i * 2.2)) ** 3;
    dot(x - 3, y, "#fff0d2", .8 * glow, 7);
    dot(x, y - 3, "#fff0d2", .8 * glow, 1, 7);
  });
  const fall = (time % 11000 - 5200) / 1100;
  for (let i = 0; i < 34 && fall > 0 && fall < 1; i++) {
    const step = fall * 62 - i;
    if (step > 0) dot(420 - step * 2, 6 + step, i > 9 ? "#f7a6cf" : "#fff6cf", (1 - i / 34) * min(1, 3 - 3 * fall), 3);
  }
  const plane = (time * .012 + 300) % 760 - 20;
  if (time % 1300 < 160) dot(plane, 132 - plane * .1, "#ff6a5a", 1, 2, 2);
  else dot(plane, 132 - plane * .1, "#dbe6ff", .55);
}

function bring(selector, draw) {
  const canvas = document.querySelector(selector);
  const pen = canvas.getContext("2d");
  if (!pen) return;
  canvas.hidden = false;
  animate(canvas, (time, dt, moving) => {
    ctx = pen;
    fade = moving ? min(1, time / 1200) : 1;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    draw(time);
    ctx.globalAlpha = 1;
  });
}

bring("#dusk canvas", dusk);
bring("#strait canvas", strait);
bring("#wall canvas", bench);
bring("#night .festoon", festoon);
bring("#night canvas:not(.festoon)", night);
