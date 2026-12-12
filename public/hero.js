import { animate } from "./motion.js";
import { trackPointer } from "./gaze.js";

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
const sprites = 6 * height;
const bodies = sprites + 18;
const heads = bodies + 9 * 76;
const { round, sin, cos, floor, min, max } = Math;

async function atlas(name) {
  const image = new Image();
  image.src = `art/hero/${name}.webp`;
  await image.decode();
  return image;
}

function pixel(x, y, color, w = 1, h = 1) {
  ctx.fillStyle = color;
  ctx.fillRect(round(x), round(y), w, h);
}

function shine(x, y, size) {
  pixel(x, y - size - 1, "#ffd787", 1, 2 * size + 3);
  pixel(x - size, y, "#ffd787", 2 * size + 1);
  pixel(x - 1, y - 1, "#fff5d9", 3, 3);
  pixel(x, y - 2, "#ffffff", 1, 5);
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
  shine(x - head * 2, y + head, 1);
  ctx.globalAlpha = 1;
}

function stars(time, wishAge, moving) {
  const twinkle = cos(time / 475);
  shine(center - 60, 72, round(4 + twinkle));
  for (const [x, y] of [[-203, 39], [-127, 61], [-42, 51], [43, 72], [173, 48]]) {
    ctx.globalAlpha = max(0, cos(time / 660 + x));
    shine(center + x, y, 1);
  }
  ctx.globalAlpha = 1;
  if (wishAge < 2300) {
    const phase = moving ? wishAge / 1450 : .51;
    meteor(center + 103, 3, phase);
    meteor(center + 41, 7, phase - .16);
    meteor(center + 139, 47, phase - .28);
  } else {
    meteor(center + 173, 6, ((time + 4700) % 13000) / 1460);
  }
}

function birds(time) {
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
}

function heart(x, y) {
  for (const [row, offset] of [2, 1, 0, 0, 0, 1, 2, 3, 4, 5].entries()) {
    pixel(x + offset, y + row, "#42132c", 11 - offset * 2);
    if (row && row < 9) pixel(x + offset + 1, y + row, "#ff4562", 9 - offset * 2);
  }
  pixel(x + 4, y, "#42132c", 3);
  pixel(x + 5, y + 1, "#42132c");
  pixel(x + 2, y + 2, "#fff1b8", 2);
}

function companion(image, time, age, moving, gaze) {
  const frame = floor(time / 196) % 12;
  const blink = time % 3910 > 3770;
  const happy = age < 1950;
  if (gaze.active && !happy) {
    const turn = round(gaze.x * 2);
    const tilt = round(gaze.y * 2);
    const face = (tilt + 2) * 5 + turn + 2;
    const bob = round(sin(frame * Math.PI / 6));
    const x = center + 33 + round(gaze.x * 4);
    const y = 248 + min(1, tilt) + bob;
    ctx.drawImage(image, frame * 72, bodies + (6 + turn) * 76, 72, 76, center + 32, 247, 72, 76);
    ctx.drawImage(image, face * 40, heads + (blink ? 40 : 0), 40, 40, x, y, 40, 40);
    return;
  }
  const curious = cat.matches(":focus-visible") || age < 2420 || time % 10900 > 9400;
  const pose = happy ? 3 : curious ? 2 : blink ? 1 : 0;
  ctx.drawImage(image, frame * 72, bodies + pose * 76, 72, 76, center + 32, 247, 72, 76);
  if (!happy) return;
  for (let i = 0; i < 3; i++) {
    const rise = moving ? (age - 235 * i) / 1430 : .45 - Math.abs(i - 1) * .21;
    if (rise < 0 || rise > 1) continue;
    ctx.globalAlpha = min(1, (1 - rise) * 4);
    heart(center + 33 + i * 15 + 3 * sin(i * 2 + rise), 245 - rise * 34);
  }
  ctx.globalAlpha = 1;
}

function lights(time, night) {
  for (const [x, y] of [[-94, 99], [-71, 135], [45, 141], [85, 99]]) {
    ctx.globalAlpha = max(0, sin(time / 433 + x));
    pixel(center + x - 1, y, "#ff394d", 3);
    pixel(center + x, y - 1, "#ff394d", 1, 3);
    pixel(center + x, y, "#fffba8");
  }
  for (let i = 0; i < 93; i++) {
    const y = 247 + (i * 47) % 80;
    const x = round((y - 198) / 3 * sin(i * 41) + 3 * sin(i + time / 692));
    ctx.globalAlpha = .87 * max(0, cos(time / (330 + i) + i)) ** 2;
    pixel(center + x, y, night ? "#a5eeff" : "#ffda78", 1 + i % 6);
  }
  ctx.globalAlpha = 1;
}

function commuter(image, time) {
  const leftBank = -180;
  const rightBank = 120;
  const length = 200;
  const travel = rightBank - leftBank + length;
  const nose = center + leftBank + (floor(time / 32) + 232) % travel;
  ctx.save();
  ctx.beginPath();
  ctx.rect(center + leftBank, 218, rightBank - leftBank, 14);
  ctx.clip();
  ctx.drawImage(image, 0, sprites, length, 14, nose - length, 218, length, 14);
  ctx.restore();
}

function play(day, evening) {
  let time = 0;
  let isNight = false;
  let dark = 0;
  let lastPet = -Infinity;
  let lastWish = -Infinity;
  const follow = trackPointer(cat);

  function layer(index, top, bottom, dx = 0, dy = 0) {
    const slice = [0, index * height + top, width, bottom - top, round(dx), top + round(dy), width, bottom - top];
    if (dark < 1) ctx.drawImage(day, ...slice);
    if (dark > 0) {
      ctx.globalAlpha = dark;
      ctx.drawImage(evening, ...slice);
      ctx.globalAlpha = 1;
    }
  }

  function render(now, dt, moving) {
    time = now;
    const target = Number(isNight);
    const step = dt / 850;
    dark = moving ? max(dark - step, min(dark + step, target)) : target;
    const image = dark > .5 ? evening : day;
    const scroll = moving ? max(0, -home.getBoundingClientRect().top / home.offsetHeight) : 0;
    const pan = round(scroll * 34);

    pixel(0, 0, "#0c0d18", width, height);
    ctx.save();
    ctx.translate(0, pan);
    layer(0, 0, 254);
    stars(time, time - lastWish, moving);
    layer(1, 0, 193, 11 * sin(time / 12550));
    birds(time);
    ctx.restore();

    ctx.save();
    ctx.translate(0, round(scroll * 17));
    layer(2, 90, 348);
    lights(time, dark > .5);
    commuter(image, time);
    layer(3, 210, 268);
    ctx.restore();

    layer(4, 95, height, 0, scroll * 8);
    layer(5, 0, height);
    companion(image, time, time - lastPet, moving, follow(dt, moving));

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
  const images = await Promise.allSettled([atlas("sunset"), atlas("night")]);
  if (images.every(image => image.status === "fulfilled")) {
    play(images[0].value, images[1].value);
  }
}
