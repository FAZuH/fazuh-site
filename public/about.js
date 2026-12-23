import { animate } from "./motion.js";

const desk = document.querySelector(".about-desk");
const button = desk.querySelector("button");
const status = desk.querySelector("[role=status]");
const canvas = desk.querySelector("canvas");
const air = canvas.getContext("2d");
const { width, height } = canvas;
let now = 0;
let pets = [];

function steam(time, fade) {
  air.fillStyle = "#fff5d0";
  for (let strand = 0; strand < 2; strand++) {
    for (let i = 0; i < 32; i++) {
      const drift = Math.sin(i / 4 - time / 690 + strand * 2);
      air.globalAlpha = fade * (1 - i / 32) * (.34 + .22 * drift);
      air.fillRect(219 + strand * 7 + Math.round(drift * 2 - i / 5), 29 - i, 2, 1);
    }
  }
}

function dust(time, fade) {
  air.globalAlpha = fade;
  for (let i = 0; i < 26; i++) {
    const t = (i * 157 + time / 32) % 224;
    const x = Math.round((i * 67) % width + Math.sin(t / 19) * 4);
    const y = height + 5 - Math.floor(t);
    const light = Math.sin(t / 7 + i);
    air.fillStyle = light > .85 ? "#fff5b7" : "#ffd984b3";
    air.fillRect(x, y, 1, 1);
    if (light > .975) {
      air.fillRect(x - 1, y, 3, 1);
      air.fillRect(x, y - 1, 1, 3);
    }
  }
  air.save();
  air.translate(width / 2, height / 2);
  air.rotate(-Math.PI / 30);
  air.clearRect(-75, -91, 150, 182);
  air.restore();
}

function heart(x, y, age) {
  if (age <= 0 || age >= 1) return;
  const pulse = Math.sin(age * Math.PI);
  x += Math.round(4 * pulse);
  y -= Math.round(age * 52);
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
}

function render(time, dt, moving) {
  now = time;
  const fade = moving ? Math.min(1, time / 1200) : 1;
  air.clearRect(0, 0, width, height);
  steam(time, fade);
  dust(time, fade);
  pets = pets.filter(pet => time - pet < 2200);
  for (const pet of pets) {
    [[92, 92], [118, 90], [76, 88], [105, 94]].forEach(([x, y], i) => {
      heart(x, y, moving ? (time - pet) / 1500 - i * .15 : .3 + i * .1);
    });
  }
  air.globalAlpha = 1;
}

if (air) {
  const redraw = animate(desk, render);
  button.hidden = false;
  button.addEventListener("click", () => {
    if (!pets.includes(now)) pets.push(now);
    status.textContent = "Hearts float up. The cat sleeps on.";
    document.dispatchEvent(new CustomEvent("sound-fx", { detail: "cat" }));
    redraw();
  });
}
