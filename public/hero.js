import { createBeams } from "./city-beams.js";
import { createStreets } from "./city-streets.js";
import { createWindows } from "./city-windows.js";
import { catArt, createCat } from "./hero-cat.js";
import { animate } from "./motion.js";
import { createStars, shine } from "./stars.js";

const home = document.querySelector("#home");
const canvas = home.querySelector("canvas");
const poster = home.querySelector("img");
const sunsetAlt = poster.alt;
const sun = home.querySelector(".hero-sun");
const cat = home.querySelector(".hero-cat");
const wish = home.querySelector(".hero-wish");
const hint = home.querySelector(".hero-hint");
const orb = home.querySelector(".hero-orb");
const status = home.querySelector("[role=status]");
const ctx = canvas.getContext("2d");
const { width, height } = canvas;
const center = 720;
const { round, sin, cos, floor, min, max } = Math;

async function load(art) {
  const image = new Image();
  image.src = art;
  await image.decode();
  return image;
}

function pixel(x, y, color, w = 1, h = 1) {
  ctx.fillStyle = color;
  ctx.fillRect(round(x), round(y), w, h);
}

function meteor(x, y, phase) {
  if (phase < 0 || phase > 1) return;
  const head = round(phase * 175);
  for (let i = 0; i < 57; i++) {
    const t = head - i;
    if (t < 0) break;
    ctx.globalAlpha = (1 - i / 57) * min(1, (1 - phase) * 3);
    pixel(x - t * 2, y + t, i > 13 ? "#f492c6" : "#fff6af", 3);
    if (i % 6 === 0) pixel(x - t * 2 + 2, y + t + 4, "#fff7e6");
  }
  ctx.globalAlpha = min(1, (1 - phase) * 3);
  shine(ctx, x - head * 2, y + head);
  ctx.globalAlpha = 1;
}

function meteors(time, wishAge, moving) {
  if (wishAge < 2300) {
    const phase = moving ? wishAge / 1450 : .51;
    meteor(center + 103, 3, phase);
    meteor(center + 41, 7, phase - .16);
    meteor(center + 139, 47, phase - .28);
  } else {
    meteor(center + 173, 6, ((time + 4700) % 13000) / 1460);
  }
}

function birds(time, entrance) {
  ctx.globalAlpha = entrance;
  const flock = 201 - ((time / 67 + 152) % 473);
  for (const [dx, dy] of [[0, 0], [8, -5], [17, -10], [14, 3], [24, 7]]) {
    const x = center + flock + dx;
    const y = 111 + dy + 21 * sin(flock / 45) + 2 * sin((time + dx * 125) / 770);
    const lift = round(sin(time / 101 + dx * 3) * 1.6) - 1;
    for (let i = -3; i <= 3; i++) {
      pixel(x + i, y + lift * Math.abs(i) / 3, "#361b3b");
    }
    pixel(x, y, "#361b3b", 2);
  }
  ctx.globalAlpha = 1;
}

function glitter(time, night, entrance) {
  for (let i = 0; i < 93; i++) {
    const y = 247 + (i * 47) % 80;
    const x = round((y - 198) / 3 * sin(i * 41) + 3 * sin(i + time / 692));
    ctx.globalAlpha = .87 * entrance * max(0, cos(time / (330 + i) + i)) ** 2;
    pixel(center + x, y, night ? "#a5eeff" : "#ffda78", 1 + i % 6);
  }
  ctx.globalAlpha = 1;
}

function play(day, evening, sheet) {
  let time = 0;
  let isNight = false;
  let dark = 0;
  let lastPet = -Infinity;
  let lastWish = -Infinity;
  const stars = createStars("hero");
  const beams = createBeams("hero");
  const windows = createWindows("hero");
  const streets = createStreets("hero");
  const companion = createCat(sheet, cat);

  function print(y, w, h, dx, dy) {
    if (dark < 1) ctx.drawImage(day, 0, y, w, h, dx, dy, w, h);
    if (dark > 0) {
      ctx.globalAlpha = dark;
      ctx.drawImage(evening, 0, y, w, h, dx, dy, w, h);
      ctx.globalAlpha = 1;
    }
  }

  function layer(index, top, bottom, dx = 0, dy = 0) {
    print(index * height + top, width, bottom - top, round(dx), top + dy);
  }

  function commuter() {
    const leftBank = -180;
    const rightBank = 120;
    const length = 200;
    const travel = rightBank - leftBank + length;
    const nose = center + leftBank + (floor(time / 32) + 232) % travel;
    ctx.save();
    ctx.beginPath();
    ctx.rect(center + leftBank, 218, rightBank - leftBank, 14);
    ctx.clip();
    print(6 * height, length, 14, nose - length, 218);
    ctx.restore();
  }

  function render(now, dt, moving) {
    time = now;
    const target = Number(isNight);
    const step = dt / 850;
    dark = moving ? max(dark - step, min(dark + step, target)) : target;
    const entrance = moving ? min(1, time / 1200) : 1;
    const scroll = moving ? max(0, -home.getBoundingClientRect().top / home.offsetHeight) : 0;
    const pan = round(scroll * 34);
    const sink = round(scroll * 8);

    pixel(0, 0, "#0c0d18", width, height);
    ctx.save();
    ctx.translate(0, pan);
    layer(0, 0, 254);
    stars(ctx, time, moving, dark);
    meteors(time, time - lastWish, moving);
    beams.sky(ctx, time, moving, dark);
    layer(1, 0, 193, 11 * sin(time / 12550));
    birds(time, entrance);
    ctx.restore();

    ctx.save();
    ctx.translate(0, round(scroll * 17));
    layer(2, 90, 348);
    windows.far(ctx, time, moving, dark);
    beams.far(ctx, time, moving, dark * .55);
    glitter(time, dark > .5, entrance);
    streets.far(ctx, time, moving, dark);
    commuter();
    layer(3, 210, 268);
    ctx.restore();

    layer(4, 95, height, 0, sink);
    ctx.save();
    ctx.translate(0, sink);
    windows.near(ctx, time, moving, dark);
    streets.near(ctx, time, moving, dark);
    ctx.restore();
    layer(5, 0, height);
    companion(ctx, { time, dt, moving, night: dark, petAge: time - lastPet, wishAge: time - lastWish });

    sun.style.top = `${(145 + pan) / height * 100}%`;
    wish.style.top = `${(72 + pan) / height * 100}%`;
    if (canvas.hidden) canvas.hidden = false;
  }

  const redraw = animate(home, render);
  function feedback(message, cue) {
    status.textContent = message;
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: cue }));
    redraw();
  }
  sun.addEventListener("click", () => {
    isNight = !isNight;
    orb.textContent = isNight ? "moon" : "sun";
    sun.setAttribute("aria-label", isNight ? "Switch to sunset" : "Switch to night");
    poster.alt = isNight
      ? "A tabby watches the train beneath the moonlit Jakarta skyline."
      : sunsetAlt;
    feedback(isNight ? "Moonrise over Jakarta." : "Sunset over Jakarta.", "select");
  });
  cat.addEventListener("click", () => {
    lastPet = time;
    feedback("The cat closes its eyes and purrs.", "cat");
  });
  wish.addEventListener("click", () => {
    lastWish = time;
    feedback("Three shooting stars cross the sky.", "stars");
  });
  for (const action of [sun, wish, cat, hint]) action.hidden = false;
}

if (ctx) {
  const images = await Promise.allSettled(["art/hero/sunset.webp", "art/hero/night.webp", catArt].map(load));
  if (images.every(image => image.status === "fulfilled")) {
    play(...images.map(image => image.value));
  }
}
