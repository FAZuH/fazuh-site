import { animate } from "./motion.js";

const scene = document.querySelector("#project-scene");
const canvas = scene.querySelector("canvas");
const ctx = canvas.getContext("2d");
const play = scene.querySelector(".bench-play");
const status = scene.querySelector('[role="status"]');
const images = [...scene.querySelectorAll("img")];
const picks = [...document.querySelectorAll(".bench-pick")];

function block(x, y, w, h, color) {
  ctx.fillStyle = color;
  ctx.fillRect(Math.round(x), Math.round(y), w, h);
}

function spark(x, y, r, color) {
  block(x - r, y, r * 2 + 1, 1, color);
  block(x, y - r, 1, r * 2 + 1, color);
  block(x, y, 1, 1, "#fffce3");
}

function blink(x, y, time) {
  if (time % 4300 > 130) return;
  for (const i of [x - 13, x + 6]) {
    block(i - 2, y, 5, 6, "#ffae56");
    block(i - 2, y + 3, 5, 1, "#26142b");
    block(i - 3, y + 2, 1, 1, "#26142b");
    block(i + 3, y + 2, 1, 1, "#26142b");
  }
}

function glints(time, points) {
  points.forEach(([x, y], i) => {
    const glow = Math.sin(time / 480 + i * 8);
    if (glow > .45) spark(x, y, Math.round(glow * 2), "#ffe8a2");
  });
}

const letters = {
  C: [7, 4, 4, 4, 7], T: [7, 2, 2, 2, 2], R: [6, 5, 6, 5, 5], L: [4, 4, 4, 4, 7],
  V: [5, 5, 5, 5, 2], Z: [7, 1, 2, 4, 7], S: [7, 4, 7, 1, 7], F: [7, 4, 6, 4, 4],
};

function overlay(x, y, text, color) {
  const w = 8 * text.length + 8;
  block(x - 1, y + 1, w + 2, 21, "#211330");
  block(x, y - 1, w, 24, "#211330");
  block(x, y + 2, w, 19, "#a46575");
  block(x, y, w, 18, color);
  block(x + 1, y, w - 2, 1, "#fff9d8");
  [...text].forEach((letter, index) => {
    letters[letter].forEach((row, j) => {
      for (let i = 0; i < 3; i++) {
        if (row & (4 >> i)) block(x + 5 + index * 8 + i * 2, y + 4 + j * 2, 2, 2, "#211330");
      }
    });
  });
}

const shortcuts = [["C", 110, 145], ["V", 122, 142], ["Z", 86, 149], ["S", 85, 138], ["F", 109, 134]];

function keyboard(time, age, step) {
  const [key, x, y] = shortcuts[step % shortcuts.length];
  const pressing = age > 130;
  overlay(103, age < 130 ? 28 : 25, "CTRL", "#fff3cc");
  if (pressing) {
    spark(150, 34, 3, "#fff4c9");
    overlay(158, age < 320 ? 28 : 25, key, "#ffb374");
  }
  for (const [u, v] of pressing ? [[68, 164], [x, y]] : [[68, 164]]) {
    for (let j = -3; j <= 3; j++) {
      block(u - 4 + j * .7, v + j, 8, 1, "#ffb435cd");
    }
    block(u - 5, v - 3, 7, 1, "#fff898");
    block(u - 2, v + 3, 8, 1, "#fff3bb");
    spark(u, v, 1, "#fffbd6");
  }
  if (age < 800 && pressing) {
    const r = (age - 130) / 26;
    for (let i = 0; i < 8; i++) {
      spark(x + Math.cos(i * .785) * r, y + Math.sin(i * .785) * r, r > 16 ? 0 : 1, "#ffe38a");
    }
  }
  for (let i = 0; i < 26; i++) {
    const drift = Math.sin(time / 370 + i * .36);
    ctx.globalAlpha = .48 * (1 - i / 26);
    block(13 + drift * 3, 87 - i, 2, 1, "#fff0ca");
    block(21 - drift * 2, 86 - i, 1, 1, "#fff0ca");
  }
  ctx.globalAlpha = 1;
  blink(244, 57, time + 1420);
  glints(time, [[243, 15], [39, 121], [177, 150], [22, 21], [261, 136], [105, 61]]);
}

const cable = [];
let end = [86, 128];
for (const [x, y] of [[95, 137], [112, 137], [122, 147], [122, 158], [131, 167],
  [159, 167], [172, 154], [172, 126]]) {
  const [u, v] = end;
  const n = Math.max(Math.abs(x - u), Math.abs(y - v));
  for (let i = 0; i < n; i++) cable.push([u + Math.sign(x - u) * i, v + Math.sign(y - v) * i]);
  end = [x, y];
}
cable.push(end);

function network(time, age, step) {
  for (const y of [50, 88, 126]) {
    for (let i = 0; i < 6; i++) {
      const angle = time / 310 + i * Math.PI / 3;
      for (let r = 4; r < 9; r++) {
        const a = angle + r / 11;
        block(230 + r * Math.cos(a), y - 1 + r * Math.sin(a), 3, 3, "#368da0");
      }
      if (Math.sin(time / 135 + i * y) > .58) {
        block(167 + Math.floor(i / 2) * 18 + i % 2 * 6, y + 9, 3, 2, "#bbfff0");
      }
    }
  }
  const forward = step % 2 === 1;
  const progress = Math.min(1, age / 890);
  const head = Math.round((forward ? progress : 1 - progress) * (cable.length - 1));
  for (const [x, y] of cable) block(x - 4, y - 4, 9, 9, "#10112c");
  for (const [x, y] of cable) block(x - 3, y - 3, 7, 7, "#187688");
  for (const [x, y] of cable) block(x - 2, y - 3, 4, 4, "#63d5c6");
  for (const [x, y] of [cable[0], end]) {
    block(x - 6, y - 4, 13, 10, "#10112c");
    block(x - 5, y - 3, 11, 7, "#20a598");
    block(x - 5, y - 3, 11, 2, "#bdffe7");
  }
  for (let i = 0; i < 25; i++) {
    const pair = cable[head + (forward ? -i : i)];
    if (pair) block(pair[0] - 2, pair[1] - 2, 5, 5, i < 12 ? "#fffedd" : "#9effd1");
  }
  const [x, y] = cable[head];
  block(x - 4, y - 4, 9, 9, "#fff19c");
  spark(x, y, age < 1100 ? 8 : 5, "#fffed7");
  const sweep = Math.floor(time / 32) % 52;
  for (let i = 0; i < 50; i++) {
    const offset = Math.abs(i - (forward ? 33 : 15));
    const height = Math.max(0, 12 - offset * 1.5);
    block(20 + i, 115 + Math.sin(i * .7 + time / 200) * height, 1, 2, "#86ffdc");
  }
  block(20 + sweep, 99, 1, 33, "#8dffdc72");
  const z = Math.floor(time / 340) % 7;
  block(81 + z, 31 - z, 5, 1, "#ffebc8");
  block(81 + z, 35 - z, 5, 1, "#ffebc8");
  for (let i = 1; i < 4; i++) block(85 + z - i, 31 - z + i, 1, 1, "#ffebc8");
  glints(time, [[20, 23], [169, 28], [179, 151], [105, 53]]);
}

function mailbox(time, age, step) {
  const paper = ["#ffdd76", "#88dfce", "#ffaaa0"];
  const posting = age < 480;
  const current = posting ? step - 1 : step;
  const drop = posting ? Math.round(40 * (age / 480) ** 2) : Math.max(0, 28 - (age - 480) / 12);
  const x = 114 + Math.round(Math.sin(time / 530) * 2);
  const y = 49 + Math.round(drop + Math.sin(time / 440) * 1.5);
  if (current) {
    const raised = Math.min(1, (age - 480) / 210);
    const top = 95 - Math.round(39 * Math.max(0, raised));
    block(191, top, 5, 52 - (top - 56), "#4b1b34");
    block(192, top, 2, 52 - (top - 56), "#ffc862");
    block(191, top, 25, 16, "#622638");
    block(192, top + 1, 23, 13, paper[(current - 1) % paper.length]);
    block(193, top + 1, 22, 1, "#fff2ad");
    block(196, top + 5, 15, 2, "#a54e47");
    block(196, top + 9, 10, 1, "#a54e47");
    if (age < 1400) spark(218, top - 2, 3, "#ffe685");
  }
  ctx.save();
  ctx.beginPath();
  ctx.rect(94, 0, 82, 86);
  ctx.clip();
  block(x - 1, y - 1, 44, 42, "#682941");
  block(x, y, 42, 40, paper[current % paper.length]);
  block(x, y, 42, 4, "#ffeec5");
  block(x, y + 4, 1, 36, "#fff1c9");
  block(x + 34, y, 8, 8, "#dd8461");
  for (let i = 0; i < 8; i++) block(x + 34 + i, y + i, 8 - i, 1, "#ffeabc");
  for (const i of [13, 25]) block(x + i, y + 13, 4, 5, "#743140");
  block(x + 16, y + 22, 10, 2, "#743140");
  block(x + 14, y + 24, 3, 2, "#743140");
  block(x + 25, y + 24, 3, 2, "#743140");
  ctx.restore();
  blink(238, 98, time + 2800);
  glints(time, [[34, 30], [91, 25], [116, 60], [253, 39], [66, 64]]);
}

const previews = [
  { draw: keyboard, label: "Try a shortcut", sound: "select", result: n => `Ctrl + ${shortcuts[n % shortcuts.length][0]}` },
  { draw: network, label: "Trace a packet", sound: "packet", result: n => n % 2 ? "Packet reached the server." : "Packet returned to the tester." },
  { draw: mailbox, label: "Post a note", sound: "select", result: n => `Notes in the box: ${n}.` },
];

let active = 0;
let step = 0;
let age = Infinity;
let wipe = 1;
const snapshot = canvas.cloneNode();
const still = ctx && snapshot.getContext("2d");

function startWipe() {
  still.drawImage(images[active], 0, 0);
  still.drawImage(canvas, 0, 0);
  ctx.drawImage(snapshot, 0, 0);
  wipe = 0;
}

function pixelWipe(progress) {
  const front = Math.floor(progress * (canvas.width / 8 + 9));
  for (let y = 0; y < canvas.height; y += 8) {
    const stagger = Math.floor(y / 32) + (y / 8 * 3) % 4;
    const x = Math.max(0, front - stagger) * 8;
    const width = canvas.width - x;
    if (width <= 0) continue;
    ctx.drawImage(snapshot, x, y, width, 8, x, y, width, 8);
    block(x - 2, y, 2, 8, "#ffcf8b");
    if (y % 24 === 0) block(x - 10, y + 2, 4, 4, "#fff3bb");
  }
}

function render(time, dt, moving) {
  age = moving ? age + dt : Infinity;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  previews[active].draw(time, age, step);
  wipe = moving ? Math.min(1, wipe + dt / 280) : 1;
  if (wipe < 1) pixelWipe(wipe);
}

function sound(detail) {
  document.dispatchEvent(new CustomEvent("sound-fx", { detail }));
}

async function enableWorkbench() {
  if (!ctx || !still) {
    canvas.hidden = true;
    return;
  }

  for (const pick of picks) {
    pick.style.visibility = "hidden";
    pick.hidden = false;
  }
  const available = await Promise.all(images.map(img => img.decode().then(() => true, () => false)));
  const first = available.indexOf(true);
  if (first === -1) {
    scene.hidden = true;
    return;
  }

  const redraw = animate(scene, render);

  function interact() {
    wipe = 1;
    age = 0;
    step++;
    status.textContent = previews[active].result(step);
    sound(previews[active].sound);
    redraw();
  }

  function select(index) {
    active = index;
    step = 0;
    age = Infinity;
    picks.forEach((pick, i) => {
      pick.setAttribute("aria-pressed", String(active === i));
      images[i].hidden = active !== i;
    });
    play.querySelector("span span").textContent = previews[index].label;
    redraw();
  }

  select(first);
  play.addEventListener("click", interact);
  play.hidden = false;
  picks.forEach((pick, i) => {
    if (!available[i]) return;
    pick.style.removeProperty("visibility");
    pick.addEventListener("click", event => {
      if (active === i) interact();
      else {
        startWipe();
        select(i);
        status.textContent = images[i].alt;
        sound("select");
      }
      if (!event.detail) play.focus({ preventScroll: true });
      scene.scrollIntoView({ block: "nearest" });
    });
  });
}

await enableWorkbench();
