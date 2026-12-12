import { animate } from "./motion.js";

const desk = document.querySelector(".about-desk");
const air = desk.querySelector(":scope > canvas").getContext("2d");
const print = desk.querySelector(".about-print canvas").getContext("2d");
const photo = desk.querySelector("img");
const button = desk.querySelector("button");
const label = button.querySelector("span span");
const kitten = new Image();
let showPhoto = false;
let exposure = 0;

function steam(time) {
  air.fillStyle = "#fff5d0";
  for (let strand = 0; strand < 2; strand++) {
    for (let i = 0; i < 32; i++) {
      const drift = Math.sin(i / 4 - time / 690 + strand * 2);
      air.globalAlpha = (1 - i / 32) * (.34 + .22 * drift);
      air.fillRect(219 + strand * 7 + Math.round(drift * 2 - i / 5), 29 - i, 2, 1);
    }
  }
  air.globalAlpha = 1;
}

function dust(time) {
  for (let i = 0; i < 26; i++) {
    const t = (i * 157 + time / 32) % 192;
    const x = Math.round((i * 67) % 240 + Math.sin(t / 19) * 4);
    const y = 189 - Math.floor(t);
    if (x > 29 && x < 205 && y > 16 && y < 168) continue;
    const light = Math.sin(t / 7 + i);
    air.fillStyle = light > .85 ? "#fff5b7" : "#ffd984b3";
    air.fillRect(x, y, 1, 1);
    if (light > .975) {
      air.fillRect(x - 1, y, 3, 1);
      air.fillRect(x, y - 1, 1, 3);
    }
  }
}

function nap(time) {
  const flick = time % 4800;
  const frame = flick > 1200 && flick < 1350 ? 3 : Math.round(1 - Math.cos(time * Math.PI / 2400));
  print.drawImage(kitten, 0, 108 * frame, 148, 108, 0, 0, 148, 108);
  for (let i = 0; i < 3; i++) {
    const age = ((time + i * 820) % 3700) / 2700;
    if (age >= 1) continue;
    const x = Math.round(27 + age * 17);
    const y = Math.round(14 - age * 17);
    const size = age > .52 ? 6 : 4;
    print.fillStyle = "#fff1bc";
    print.globalAlpha = Math.min(1, age * 6, (1 - age) * 4);
    print.fillRect(x, y, size, 1);
    print.fillRect(x, y + size - 1, size, 1);
    for (let j = 1; j < size - 1; j++) print.fillRect(x + size - 1 - j, y + j, 1, 1);
  }
  print.globalAlpha = 1;
}

function heart(x, y, age) {
  if (age <= 0 || age >= 1) return;
  const pulse = Math.sin(age * Math.PI);
  x += Math.round(4 * pulse);
  y -= Math.round(age * 28);
  air.globalAlpha = Math.min(1, 2 * pulse);
  air.fillStyle = "#8b2344";
  air.fillRect(x, y + 1, 9, 5);
  air.fillStyle = "#ff756b";
  air.fillRect(x + 1, y, 3, 2);
  air.fillRect(x + 5, y, 3, 2);
  air.fillRect(x, y + 1, 9, 3);
  for (let i = 1; i <= 4; i++) air.fillRect(x + i, y + 3 + i, 9 - 2 * i, 1);
  air.fillStyle = "#fff3b5";
  air.fillRect(x + 1, y + 1, 2, 1);
  air.globalAlpha = 1;
}

function develop() {
  const row = Math.round(exposure * 128) - 10;
  for (let x = 0; x < 148; x += 2) {
    const edge = row + Math.round(Math.sin(x * 7) * 3 + Math.cos(x / 11) * 2);
    print.clearRect(x, 0, 2, edge);
    print.fillStyle = "#ffb46788";
    print.fillRect(x, edge - 4, 2, 9);
    print.fillStyle = "#fff2b9";
    print.fillRect(x, edge, 2, 2);
  }
  const age = showPhoto ? exposure : 1 - exposure;
  heart(190, 83, age);
  heart(23, 133, age * 1.2 - .2);
}

function render(time, dt, moving) {
  air.clearRect(0, 0, 240, 184);
  steam(time);
  dust(time);

  if (showPhoto && exposure === 1) return;
  const target = showPhoto ? 1 : 0;
  const step = moving ? dt / 640 : 1;
  exposure += Math.sign(target - exposure) * Math.min(step, Math.abs(target - exposure));
  if (exposure === 1) {
    print.clearRect(0, 0, 148, 108);
    return;
  }
  nap(time);
  if (exposure > 0) develop();
}

kitten.addEventListener("load", () => {
  const redraw = animate(desk, render);
  button.addEventListener("click", () => {
    showPhoto = !showPhoto;
    label.textContent = showPhoto ? "Show pixel art" : "Show real photo";
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: showPhoto ? "cat" : "select" }));
    redraw();
  });
  if (photo.complete && photo.naturalWidth) button.hidden = false;
  else photo.addEventListener("load", () => { button.hidden = false; }, { once: true });
});
if (air && print) kitten.src = "art/about/kitten.webp";
