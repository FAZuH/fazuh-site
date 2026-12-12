import { animate } from "./motion.js";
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
const sheet = new Image();
const skyline = document.createElement("canvas");
skyline.width = canvas.width;
skyline.height = 224;
const track = skyline.getContext("2d");

const departure = 4400;
const lap = departure + 3200;
let position = 0;
let destination = 0;
let dwell = 0;
let umbrella = false;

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
  track.drawImage(sheet, 0, 672, 716, 112, x, 112, 716, 112);
}

function cityLights(time) {
  for (let i = 0; i < 60; i++) {
    const x = 238 + i * 137 % 410;
    const y = 21 + i * 41 % 62;
    const light = Math.sin(time / 530 + i * 31);
    if (light < .5) continue;
    track.globalAlpha = light - .5;
    track.fillStyle = "#fff9c7";
    track.fillRect(x, y, 1, 1);
  }
  track.globalAlpha = .5 + .48 * Math.sin(time / 430);
  track.fillStyle = "#ff605f";
  for (const [x, y] of [[339, 74], [359, 88], [608, 56], [571, 99]]) {
    track.fillRect(x, y, 2, 2);
  }
  track.globalAlpha = 1;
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
  scene.fillStyle = "#ffcebe";
  for (let i = 0; i < count; i++) {
    const tick = time / 1750 + i * .732;
    const age = tick % 1;
    if (age > .7) continue;
    const x = 124 + (i * 153 + Math.floor(tick) * 97) % 533;
    const y = 236 + (i * 37 + Math.floor(tick) * 23) % 72;
    if (x > 203 && x < 397 && y < 296 || x > 510 && x < 565 && y < 282) continue;
    const w = 1 + Math.floor(age * 14);
    scene.globalAlpha = .6 - age * .8;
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

function kettle(time) {
  scene.fillStyle = "#fff7c9";
  for (let i = 1; i < 32; i++) {
    const wave = Math.sin(i / 4 - time / 470);
    const x = 720 - Math.round(i / 4 + wave * i / 6);
    scene.globalAlpha = (1 - i / 32) * (.48 + .14 * wave);
    scene.fillRect(x, 195 - i, 2, 1);
  }
  scene.globalAlpha = 1;
}

function tabby(time, dt, moving) {
  const { x, y, active } = follow(dt, moving);
  const bodyX = (Math.round(x * 2) + 2 + (umbrella ? 5 : 0)) * 64;
  const bodyY = 784 + (Math.round(y) + 1) * 68;
  const flick = Math.round(2 * Math.sin(time / 420));
  scene.drawImage(sheet, bodyX, bodyY, 50, 68, 328, 201, 50, 68);
  scene.drawImage(sheet, bodyX + 50, bodyY, 14, 43, 378, 201, 14, 43);
  scene.drawImage(sheet, bodyX + 50, bodyY + 43, 14, 25, 378, 244 + flick, 14, 25);

  const turn = Math.round(x * 4);
  const nod = Math.round(y * 3);
  const closed = (umbrella && !active) || (moving && time % 4300 > 4120);
  const headX = (turn + 4 + (closed ? 9 : 0)) * 44;
  const headY = 988 + (nod + 3) * 28;
  scene.drawImage(sheet, headX, headY, 44, 28, 333 + turn, 223 + nod, 44, 28);
}

function render(time, dt, moving) {
  advance(dt, moving);
  track.drawImage(sheet, 0, 0);
  cityLights(time);
  passingTrain();
  scene.drawImage(sheet, 0, 224, 864, 112, 0, 224, 864, 112);
  scene.drawImage(skyline, 0, 0);
  reflections(time);
  scene.drawImage(sheet, 0, 336, 864, 336, 0, 0, 864, 336);
  scene.drawImage(sheet, destination ? 750 : 720, 740, 30, 30, 442, destination ? 158 : 145, 30, 30);
  kettle(time);
  ripples(time);
  if (umbrella) shower(time);
  tabby(time, dt, moving);
}

sheet.addEventListener("load", () => {
  const redraw = animate(platform, render);
  signal.addEventListener("click", () => {
    dwell = null;
    switchSignal();
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: "train" }));
    redraw();
  });
  cat.addEventListener("click", () => {
    umbrella = !umbrella;
    cat.querySelector("span").textContent = umbrella ? "Fold the cat’s umbrella" : "Open the cat’s umbrella";
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: "cat" }));
    redraw();
  });
  signal.hidden = false;
  cat.hidden = false;
});

function loadStation() {
  if (scene && track) sheet.src = "art/footer/layers.webp";
}

if (poster.complete) loadStation();
else {
  poster.addEventListener("load", loadStation, { once: true });
  poster.addEventListener("error", loadStation, { once: true });
}
