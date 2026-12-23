import { animate } from "./motion.js";

const room = document.querySelector(".lab-cutaway");
const artwork = room.querySelector("img");
const canvas = room.querySelector("canvas");
const ctx = canvas.getContext("2d");
const wires = canvas.cloneNode();
const loom = wires.getContext("2d");

function cable(points, color) {
  const pixels = [];
  for (let i = 1; i < points.length; i++) {
    const [x, y] = points[i - 1];
    const dx = points[i][0] - x;
    const dy = points[i][1] - y;
    const steps = Math.max(Math.abs(dx), Math.abs(dy));
    for (let s = 0; s < steps; s++) {
      pixels.push([x + Math.round(dx * s / steps), y + Math.round(dy * s / steps)]);
    }
  }
  for (const [size, tint] of [[5, "#140d25"], [3, color], [1, "#ffffff50"]]) {
    loom.fillStyle = tint;
    for (const [x, y] of pixels) loom.fillRect(x - (size >> 1), y - (size >> 1), size, size);
  }
  return pixels;
}

function hotspot(area) {
  const button = document.createElement("button");
  button.type = "button";
  const [left, top, width, height] = area.map(n => `${100 * n / canvas.width}%`);
  Object.assign(button.style, { left, top, width, height });
  room.append(button);
  return button;
}

function node(name, area, icon, color, points) {
  const row = document.getElementById(`lab-${name}`);
  const summary = row.querySelector("summary");
  const button = hotspot(area);
  button.setAttribute("aria-labelledby", summary.id);
  button.setAttribute("aria-controls", row.id);
  return { row, summary, button, icon, route: cable(points, color) };
}

function rotors() {
  const frames = document.createElement("canvas");
  frames.width = 21 * 12;
  frames.height = 25;
  const pen = frames.getContext("2d");
  if (!pen) return null;
  for (let y = -10; y <= 10; y++) {
    for (let x = -10; x <= 10; x++) {
      const r = Math.hypot(x, y);
      if (r > 10.6 || r < 4.4) continue;
      for (let f = 0; f < 12; f++) {
        const blade = Math.sin(7 * Math.atan2(y, x) - r / 2 + f * Math.PI / 6);
        pen.fillStyle = blade > .75 ? "#4396a1" : blade > -.25 ? "#24405d" : "#081a2e";
        pen.fillRect(21 * f + 10 + x, 12 + y - Math.round(x / 6), 1, 1);
      }
    }
  }
  return frames;
}

const lights = [[232, 69], [240, 67], [236, 79], [197, 116], [211, 114], [225, 112],
  [239, 109], [229, 161], [241, 159], [115, 181], [127, 179], [198, 45], [237, 36]];

function glow(x, y, color) {
  ctx.fillStyle = color;
  ctx.globalAlpha = .12;
  ctx.fillRect(x - 3, y - 3, 7, 7);
  ctx.globalAlpha = .4;
  ctx.fillRect(x - 2, y - 2, 5, 5);
  ctx.globalAlpha = 1;
  ctx.fillRect(x - 1, y - 1, 3, 3);
}

function ambient(time, fans) {
  const phase = Math.floor(time / 60) % 12;
  ctx.drawImage(fans, 21 * phase, 0, 21, 25, 197, 203, 21, 25);
  ctx.drawImage(fans, 21 * (11 - phase), 0, 21, 25, 228, 198, 21, 25);

  lights.forEach(([x, y], i) => {
    if ((time + 253 * i) % (534 + 63 * i) < 205) glow(x, y, i % 3 ? "#85ffda" : "#ffc571");
  });

  for (let i = 0; i < 12; i++) {
    const t = (time / 95 + 7 * i) % 29;
    ctx.fillStyle = `rgba(255,220,155,${.6 - t / 50})`;
    const x = 98 + 3 * Math.sin(t / 4 + time / 660) + i % 2;
    ctx.fillRect(Math.round(x), Math.round(140 - t), 2, 2);
  }
  for (let i = 0; i < 18; i++) {
    const t = time / 1350 + 7 * i;
    ctx.fillStyle = `rgba(255,220,123,${.4 + .38 * Math.cos(t)})`;
    ctx.fillRect(53 + Math.round(7 * Math.cos(t)) + (i * 23) % 84, 64 + Math.round((t * 3) % 64), 1, 1);
  }
  for (let i = 0; i < 6; i++) {
    const x = 19 + (i * 13 + Math.floor(time / 210)) % 46;
    ctx.fillStyle = i % 2 ? "#8bf4d8" : "#ffbd8c";
    ctx.fillRect(x, 135 + Math.round((x - 9) / 6) + i % 3, 3, 1);
  }
}

function trace({ icon: [x, y], route }, time, moving) {
  ctx.fillStyle = "#ff9d43";
  for (const [px, py] of route) ctx.fillRect(px - 1, py - 1, 3, 3);
  ctx.fillStyle = "#ffe395";
  for (const [px, py] of route) ctx.fillRect(px, py, 1, 1);

  const index = moving ? Math.floor(time / 15) % route.length : route.length - 1;
  const [px, py] = route[index];
  glow(px, py, "#fff8c0");
  ctx.fillStyle = "#fff7c7";
  ctx.fillRect(px - 2, py - 2, 5, 5);
  const offset = moving ? 11 + Math.round(Math.sin(time / 320)) : 11;
  for (const dx of [-1, 1]) {
    for (const dy of [-1, 1]) {
      ctx.fillStyle = "#ffbf69";
      ctx.fillRect(x + dx * offset, y + dy * offset, -dx * 6, -dy * 2);
      ctx.fillRect(x + dx * offset, y + dy * offset, -dx * 2, -dy * 6);
    }
  }
}

const canHover = matchMedia("(hover: hover)");

const heart = [
  " ##  ## ",
  "#++##++#",
  "#+*++++#",
  "#++++++#",
  " #++++# ",
  "  #++#  ",
  "   ##   ",
];

function dream(cat, purrAge, moving) {
  const purring = purrAge < 2100;
  if (!purring && !cat.matches(":focus-visible") && !(canHover.matches && cat.matches(":hover"))) return;
  const bob = purring && moving ? Math.round(2 * Math.sin(purrAge / 230)) : 0;
  const y = purring ? 186 - bob : 196;
  if (purring) {
    ctx.fillStyle = "#3b1830";
    ctx.fillRect(55, y - 12, 20, 24);
    ctx.fillRect(52, y - 10, 26, 20);
    ctx.fillRect(50, y - 7, 30, 14);
    ctx.fillStyle = "#ffeab3";
    ctx.fillRect(55, y - 10, 20, 20);
    ctx.fillRect(52, y - 7, 26, 14);
    ctx.fillRect(60, y + 12, 4, 3);
    ctx.fillRect(57, y + 17, 2, 2);
    ctx.fillRect(35 - bob, 231, 5, 2);
    ctx.fillRect(37 - bob, 226, 3, 2);
    ctx.fillRect(89 + bob, 231, 5, 2);
    ctx.fillRect(89 + bob, 226, 3, 2);
    ctx.fillStyle = "#ff8563";
    ctx.fillRect(52, 239, 7, 3);
    ctx.fillRect(71, 239, 7, 3);
  }
  const ink = purring ? { "#": "#912c44", "+": "#ff5363", "*": "#fff7da" }
    : { "#": "#ffdd91", "+": "#64263e", "*": "#ff8e77" };
  heart.forEach((row, j) => {
    for (let i = 0; i < row.length; i++) {
      if (row[i] === " ") continue;
      ctx.fillStyle = ink[row[i]];
      ctx.fillRect(57 + 2 * i, y - 7 + 2 * j, 2, 2);
    }
  });
}

function enableRoom() {
  if (!artwork.naturalWidth || !ctx || !loom) return;
  const fans = rotors();
  if (!fans) return;

  const nodes = [
    node("edge", [8, 96, 94, 65], [24, 114], "#8e5679", [
      [113, 186], [113, 197], [108, 201], [101, 201], [95, 196], [92, 184],
      [91, 164], [87, 153], [87, 145], [84, 142],
    ]),
    node("hunt", [172, 3, 86, 53], [211, 32], "#5f8f3e", [
      [138, 181], [138, 171], [130, 160], [130, 57], [136, 52], [150, 54], [168, 54],
      [184, 54], [190, 48], [190, 38], [196, 34],
    ]),
    node("apps", [151, 58, 112, 44], [179, 83], "#277b8e", [
      [118, 185], [118, 196], [113, 204], [103, 204], [97, 199], [95, 188],
      [99, 173], [106, 166], [119, 159], [125, 151], [125, 101], [130, 93],
      [137, 90], [152, 90], [164, 86],
    ]),
    node("personal", [151, 102, 112, 44], [179, 127], "#635ba4", [
      [123, 184], [123, 195], [128, 200], [137, 200], [145, 192], [145, 174],
      [135, 157], [135, 142], [140, 136], [154, 134], [164, 130],
    ]),
    node("automation", [151, 146, 112, 44], [179, 171], "#a64556", [
      [128, 183], [128, 190], [132, 194], [140, 194], [150, 187], [154, 178], [164, 174],
    ]),
    node("home", [151, 190, 112, 44], [179, 215], "#ab563b", [
      [133, 182], [133, 195], [138, 206], [145, 213], [154, 218], [164, 218],
    ]),
  ];

  const cat = hotspot([37, 207, 105, 58]);
  cat.setAttribute("aria-label", "Pet the sleeping cat");
  const response = document.createElement("span");
  response.className = "sr-only";
  response.setAttribute("role", "status");
  room.append(response);

  let preview;
  let selected;
  let elapsed = 0;
  let purrAge = Infinity;
  const redraw = animate(canvas, (time, dt, moving) => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ambient(time, fans);
    ctx.drawImage(wires, 0, 0);
    elapsed += dt;
    if (selected) trace(selected, elapsed, moving);
    purrAge += dt;
    dream(cat, purrAge, moving);
  });

  for (const event of ["pointerenter", "pointerleave", "focus"]) cat.addEventListener(event, redraw);
  cat.addEventListener("blur", () => {
    purrAge = Infinity;
    redraw();
  });
  cat.addEventListener("click", () => {
    purrAge = 0;
    response.replaceChildren("The tabby purrs in its sleep.");
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: "cat" }));
    redraw();
  });

  function sync() {
    const next = preview ?? nodes.find(n => n.row.open);
    if (selected !== next) elapsed = 0;
    selected = next;
    for (const n of nodes) {
      n.row.toggleAttribute("data-preview", n === preview);
      n.button.setAttribute("aria-expanded", String(n.row.open));
    }
    redraw();
  }

  for (const n of nodes) {
    n.row.addEventListener("toggle", sync);
    n.summary.addEventListener("click", () => {
      document.dispatchEvent(new CustomEvent("sound-fx", { detail: "packet" }));
    });
    n.button.addEventListener("click", () => n.summary.click());

    for (const control of [n.button, n.row]) {
      control.addEventListener("pointerenter", event => {
        if (event.pointerType === "touch") return;
        preview = n;
        sync();
      });
      control.addEventListener("pointerleave", () => {
        preview = nodes.find(item => item.button.matches(":focus-visible") || item.summary.matches(":focus-visible"));
        sync();
      });
      control.addEventListener("focusin", event => {
        if (!event.target.matches(":focus-visible")) return;
        preview = n;
        sync();
      });
      control.addEventListener("focusout", () => {
        if (preview === n) preview = null;
        sync();
      });
    }
  }

  document.querySelector(".lab-room figcaption").hidden = false;
  sync();
}

if (artwork.complete) enableRoom();
else artwork.addEventListener("load", enableRoom, { once: true });
