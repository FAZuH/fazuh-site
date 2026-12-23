import { animate } from "./motion.js";
import { createBeams } from "./city-beams.js";
import { createKopi, kopiArt } from "./footer-kopi.js";
import { createSky, skyArt } from "./footer-sky.js";
import { createStars } from "./stars.js";
import { createStreets } from "./city-streets.js";
import { createTail } from "./tail.js";
import { createWindows } from "./city-windows.js";
import { trackPointer } from "./gaze.js";

const footer = document.querySelector("#footer");
const platform = footer.querySelector(".station-scene");
const poster = platform.querySelector("img");
const canvas = platform.querySelector("canvas");
const scene = canvas.getContext("2d");
const signal = footer.querySelector(".station-switch");
const train = signal.querySelector(".station-train");
const cat = footer.querySelector(".station-cat");
const follow = trackPointer(cat);
const tail = createTail("station");
const stars = createStars("footer");
const windows = createWindows("footer");
const beams = createBeams("footer");
const sheet = new Image();
const skySheet = new Image();
const kopiSheet = new Image();
const skyline = document.createElement("canvas");
skyline.width = canvas.width;
skyline.height = 224;
const track = skyline.getContext("2d");
const paving = 336;
const rails = 448;
const bodies = 560;
const heads = 764;

const departure = 4400;
const lap = departure + 3200;
let position = 0;
let destination = 0;
let dwell = 0;
let umbrella = false;
let sky;
let kopi;
let streets;
let now = 0;
let petted = -Infinity;

function switchSignal() {
  destination = destination === 0 ? departure : 0;
  train.hidden = true;
  signal.querySelector(".station-action").textContent = destination ? "Call train" : "Send train";
  signal.classList.toggle("clear-track", destination !== 0);
}

function advance(dt, moving) {
  if (!moving) {
    position = destination;
  } else if (position !== destination) {
    const remaining = (destination - position + lap) % lap;
    position = dt >= remaining ? destination : (position + dt) % lap;
  } else if (dwell !== null && !signal.matches(":hover, :focus-visible")) {
    dwell += dt;
    if (dwell >= (destination ? 5500 : 11500)) {
      dwell = 0;
      switchSignal();
    }
  }
}

function passingTrain() {
  if (!position && !destination && train.hidden) train.hidden = false;
  const x = position < departure
    ? -280 + Math.round(1144 * (position / departure) ** 2)
    : -280 - Math.round(436 * ((lap - position) / (lap - departure)) ** 2);
  track.drawImage(sheet, 0, rails, 716, 112, x, 112, 716, 112);
  const trainSpeed = position === destination ? 0 : position < departure
    ? 2288 * position / departure ** 2
    : 872 * (lap - position) / (lap - departure) ** 2;
  return { trainX: x, trainSpeed };
}

function reflections(time) {
  for (let row = 0; row < 86; row++) {
    const drift = Math.sin(row * 2.1 + time / 490) * 2 + Math.sin(row * .4 - time / 940);
    scene.globalAlpha = .65 - row * .004;
    scene.drawImage(skyline, 0, 217 - row, 864, 1, Math.round(drift), 234 + row, 864, 1);
  }
  scene.globalAlpha = 1;
}

function ripples(time) {
  const count = umbrella ? 32 : 9;
  const start = Math.min(1, time / 1200);
  scene.fillStyle = "#ffcebe";
  for (let i = 0; i < count; i++) {
    const tick = time / 1750 + i * .732;
    const age = tick % 1;
    if (age > .7) continue;
    const x = 124 + (i * 153 + Math.floor(tick) * 97) % 533;
    const y = 236 + (i * 37 + Math.floor(tick) * 23) % 72;
    if (x > 203 && x < 397 && y < 296 || x > 510 && x < 565 && y < 282) continue;
    const w = 1 + Math.floor(age * 14);
    scene.globalAlpha = start * (.6 - age * .8);
    scene.fillRect(x - w, y, 2, 1);
    scene.fillRect(x + w, y, 2, 1);
    scene.fillRect(x - (w >> 1), y + 1, w + 1, 1);
  }
  scene.globalAlpha = 1;
}

function shower(time) {
  scene.fillStyle = "#d1deff";
  for (let i = 1; i <= 195; i++) {
    const y = Math.floor((i * 67 + time * (.14 + (i % 5) / 38)) % 279);
    const x = 243 + (i * 197 % 455) - Math.floor(y / 9);
    if (x < 293 && y < 97 || x > 656 && y > 115) continue;
    scene.globalAlpha = Math.min(.12 + (i % 4) * .06, y / 220);
    scene.fillRect(x, y, 1, 3 + i % 4);
  }
  scene.globalAlpha = 1;
}

function lookAside(turn, nod, shift, headX, headY, left, top) {
  const slide = [-5, -4, -2, -1, 0, 1, 2, 4, 5][turn + 4];
  const y = 16 + [-2, -1, -1, 0, 1, 1, 2][nod + 3];
  for (const side of [-1, 1]) {
    const x = (side < 0 ? 15 : 26) + slide;
    const w = side * turn > 2 ? 2 : 3;
    const [gap, fur] = shift > 0 ? [x, x - 1] : [x + w - 1, x + w];
    scene.drawImage(sheet, headX + x, headY + y, w, 4, left + x + shift, top + y, w, 4);
    scene.drawImage(sheet, headX + fur, headY + y, 1, 4, left + gap, top + y, 1, 4);
  }
}

function tabby(time, dt, moving) {
  const { x, y, eyeX, active } = follow(dt, moving, kopi.glance());
  const moodAge = time - petted;
  const mood = moving && moodAge < 1650 ? "happy" : active ? "alert" : "calm";
  tail(scene, time, moving, { mood, moodAge });

  const bodyX = (Math.round(x * 2) + 2 + (umbrella ? 5 : 0)) * 64;
  const bodyY = bodies + (Math.round(y) + 1) * 68;
  scene.drawImage(sheet, bodyX, bodyY, 64, 68, 328, 201, 64, 68);

  const turn = Math.round(x * 4);
  const nod = Math.round(y * 3);
  const closed = (umbrella && !active) || (moving && time % 4300 > 4120);
  const headX = (turn + 4 + (closed ? 9 : 0)) * 44;
  const headY = heads + (nod + 3) * 28;
  scene.drawImage(sheet, headX, headY, 44, 28, 333 + turn, 223 + nod, 44, 28);
  const shift = Math.max(-1, Math.min(1, Math.round((eyeX - x) * 2.5)));
  if (shift && !closed) lookAside(turn, nod, shift, headX, headY, 333 + turn, 223 + nod);
}

function render(time, dt, moving) {
  now = time;
  advance(dt, moving);
  sky.back(track, time, moving);
  stars(track, time, moving);
  beams.sky(track, time, moving, 1);
  sky.clouds(track, time, moving);
  sky.city(track);
  windows.far(track, time, moving, 1);
  beams.far(track, time, moving, 1);
  streets.far(track, time, moving, 1);
  streets.track(track, time, moving, 1, passingTrain());

  scene.drawImage(sheet, 0, paving, 864, 112, 0, 224, 864, 112);
  scene.drawImage(skyline, 0, 0);
  reflections(time);
  scene.drawImage(sheet, 0, 0, 864, 336, 0, 0, 864, 336);
  scene.drawImage(sheet, destination ? 750 : 720, rails + 68, 30, 30, 442, destination ? 158 : 145, 30, 30);
  streets.near(scene, time, moving, 1);
  kopi.draw(scene, time, dt, moving);
  ripples(time);
  if (umbrella) shower(time);
  tabby(time, dt, moving);
}

async function openStation() {
  sheet.src = "art/footer/layers.webp";
  skySheet.src = skyArt;
  kopiSheet.src = kopiArt;
  try {
    await Promise.all([sheet, skySheet, kopiSheet].map(image => image.decode()));
  } catch {
    return;
  }
  sky = createSky(skySheet);
  streets = createStreets("footer");
  kopi = createKopi(platform, kopiSheet, () => redraw());
  const redraw = animate(platform, render);
  signal.addEventListener("click", () => {
    dwell = null;
    switchSignal();
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: "train" }));
    redraw();
  });
  cat.addEventListener("click", () => {
    umbrella = !umbrella;
    petted = now;
    cat.setAttribute("aria-label", umbrella ? "Fold the cat’s umbrella" : "Open the cat’s umbrella");
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: "cat" }));
    redraw();
  });
  signal.hidden = false;
  cat.hidden = false;
}

function loadStation() {
  if (scene && track) openStation();
}

if (poster.complete) loadStation();
else {
  poster.addEventListener("load", loadStation, { once: true });
  poster.addEventListener("error", loadStation, { once: true });
}
