import { animate } from "./motion.js";
import { sprites } from "./agent-sprites.js";
import { createView } from "./agent-view.js";
import { createLoop } from "./agent-loop.js";
import { createMemory } from "./agent-memory.js";
import { createHunt } from "./agent-hunt.js";

const workshop = document.querySelector("#agents-workshop");
const world = workshop.querySelector(".agents-world");
const poster = workshop.querySelector("img");
const canvas = workshop.querySelector("canvas");
const ctx = canvas.getContext("2d");
const parts = new Image();
const views = new Image();
const dialog = document.querySelector(".agents-view");
const pass = document.querySelector(".agents-pass");
const route = document.querySelector(".agents-route");
const stations = Array.from(route.querySelectorAll("input"), (control, index) => ({
  control,
  note: document.getElementById(control.getAttribute("aria-controls")),
  dock: 88 + index * 176,
  helper: [94, 236, 410][index],
}));
const hunter = stations[2];
const machines = [
  { name: "Computer", label: "Open the computer: how a change gets made", area: [18, 96, 53, 54], glass: [42, 115], badge: [12, 89], round: .15, color: "#ffb570", create: createLoop },
  { name: "Gauge", label: "Open the gauge: how an agent remembers", area: [257, 66, 73, 88], glass: [293, 102], badge: [321, 62], round: .8, color: "#7fe6d8", create: createMemory },
  { name: "Scope", label: "Open the scope: how a bug gets caught", area: [465, 77, 54, 72], glass: [490, 102], badge: [459, 74], round: .8, color: "#6ff0b4", create: createHunt },
];
let selected = stations.find(station => station.control.checked);
let ticket = stations[0].dock;
let departure = selected.dock;
let duration = 0;
let elapsed = 1500;
let hovered;
let greeting;
let redraw;
let opened;

const amber = "#ffb570";
const cream = "#fff4bb";
const mint = "#83fee0";
const ink = "#17162c";
const poses = [[520, 3], [1300, 0], [1550, 7], [1640, 8], [2100, 9], [2450, 0], [2700, 3], [3000, 10], [3500, 3]];
const hunted = 3500;

function rect(x, y, width, height, color) {
  ctx.fillStyle = color;
  ctx.fillRect(Math.round(x), Math.round(y), width, height);
}

function sprite(sx, sy, w, h, x, y) {
  ctx.drawImage(parts, sx, sy, w, h, x, y, w, h);
}

function light(x, y, radius, color) {
  const bloom = ctx.createRadialGradient(x, y, 0, x, y, radius);
  bloom.addColorStop(0, color);
  bloom.addColorStop(1, "transparent");
  ctx.fillStyle = bloom;
  ctx.fillRect(x - radius, y - radius, radius * 2, radius * 2);
}

function view(name, x, y) {
  const [sx, sy, w, h] = sprites[name];
  ctx.drawImage(views, sx, sy, w, h, x, y, w, h);
}

function outlines(time, moving) {
  if (opened === undefined) opened = time;
  const ramp = moving ? Math.min(1, (time - opened) / 900) : 1;
  machines.forEach(({ name, button, badge, color, area: [x, y, w, h] }, i) => {
    const hot = button.matches(":hover, :focus-visible");
    const beat = hot || !moving ? 1 : .5 + .5 * Math.sin(time / 480 - i * 1.3);
    if (hot) light(x + w / 2, y + h / 2, 62, `${color}44`);
    ctx.globalAlpha = ramp * (.4 + .6 * beat);
    view(`halo${name}`, x - 6, y - 6);
    if (hot) view(`halo${name}`, x - 6, y - 6);
    ctx.globalAlpha = ramp * (.85 + .15 * beat);
    view(`ring${name}`, x - 6, y - 6);
    if (moving) {
      const angle = time / 620 + i * 2;
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(x + w / 2, y + h / 2);
      ctx.arc(x + w / 2, y + h / 2, 70, angle, angle + .6);
      ctx.clip();
      ctx.globalAlpha = ramp;
      for (const [u, v] of [[-6, -6], [-7, -6], [-5, -6], [-6, -7], [-6, -5]]) view(`ring${name}`, x + u, y + v);
      ctx.restore();
    }
    ctx.globalAlpha = ramp;
    view("badge", badge[0], badge[1] - (hot || (moving && (time + i * 700) % 2100 < 260) ? 1 : 0));
    ctx.globalAlpha = 1;
  });
}

function workbench(time, active) {
  for (const side of [-1, 1]) {
    for (let i = 0; i <= 5; i++) {
      rect(42 + side * (5 + i), 111 + i, 2, 2, mint);
      rect(42 + side * (5 + i), 121 - i, 2, 2, mint);
    }
  }
  for (let i = 0; i < 13; i++) rect(44 - i / 4, 110 + i, 2, 1, cream);
  if (active) {
    light(42, 115, 33, "#46ffcb48");
    rect(28, 105 + Math.floor(time / 80) % 22, 29, 1, "#c5ffcf78");
  }
  for (let i = 0; i < 10; i++) {
    const rise = (time / 170 + i * 1.8) % 18;
    rect(47 + 2 * Math.sin(rise / 3 + time / 400), 79 - rise, 2, 2, "#ffdfb545");
  }
}

function gauge(time, active) {
  const load = active ? .82 + .1 * Math.sin(time / 560) : .29 + .07 * Math.cos(time / 680);
  const angle = 2.82 + load * 3.8;
  for (let i = -4; i < 18; i++) {
    rect(292 + i * Math.cos(angle), 101 + i * Math.sin(angle), 2, 2, "#ff7559");
  }
  rect(290, 99, 7, 7, ink);
  rect(291, 100, 5, 5, amber);
  rect(292, 100, 2, 2, cream);
  for (let i = 0; i < 6 * load; i++) {
    rect(283 + i * 4, 113, 2, 5, i > 3 ? amber : mint);
  }
  if (active) light(305, 86, 28, "#ff914b80");
  for (const x of [186, 357]) {
    for (let i = 0; i < 6; i++) {
      const rise = (time / 95 + i * 5 + x) % 29;
      rect(x + 4 * Math.sin(i * 12 + rise / 8), x === 186 ? 120 - rise : 124 - rise, 2, 2, "#c2ffe79a");
    }
  }
}

function bug(kind, time, x, y) {
  sprite(362 + kind * 34 + Math.floor(time / 280) % 2 * 17, 568, 17, 17, Math.round(x) - 8, Math.round(y) - 8);
}

function scope(time, age) {
  if (age >= 1300) {
    const slide = age < 1400 ? 1 : 0;
    ctx.globalAlpha = Math.min(1, (age - 1300) / 220);
    sprite(362, 588, 20, 22, 480 - slide, 91 - slide);
    sprite(386, 588, 20, 22, 480 + slide, 91 + slide);
    sprite(410, 595, 8, 8, 486, 98);
    ctx.globalAlpha = 1;
    return;
  }
  const angle = time / 640 + Math.max(0, age) / 150;
  const ramp = Math.min(1, time / 1200);
  for (let i = 0; i < 9; i++) {
    ctx.globalAlpha = ramp * (1 - i / 9) * .7;
    for (let r = 2; r < 15; r++) {
      rect(490 + r * Math.cos(angle - i * .08), 102 + r * Math.sin(angle - i * .08), 1, 1, "#7df0c4");
    }
  }
  ctx.globalAlpha = ramp * Math.max(.25, Math.cos(angle + .9));
  rect(495, 93, 3, 3, "#eafff5");
  ctx.globalAlpha = 1;
}

function bench(time, age) {
  scope(time, age);
  bug(0, time, 480 + 2 * Math.sin(time / 1300), 137 + 3 * Math.sin(time / 2100));
  bug(1, time + 140, 500 - 2 * Math.sin(time / 1700), 137 - 3 * Math.sin(time / 1500));
  const stroll = 2 + 11 * Math.sin(time / 2600);
  const settle = Math.min(1, Math.max(0, age) / 1200);
  const x = stroll + (-14 - stroll) * settle;
  if (age < 1640) bug(2, age > 1300 ? 0 : time, 490 + x, 97 - Math.sqrt(625 - x * x));
  else if (age < 2100) bug(2, 0, 477, 78);
  else if (age < 2450) {
    const fall = Math.max(0, age - 2200) / 250;
    bug(2, 0, 446 + 10 * fall, 98 + 31 * fall * fall);
  } else {
    bug(2, time, 456 + 2 * Math.sin(time / 1100), 129 + 2 * Math.sin(time / 1900));
    rect(449, 116, 15, 5, ink);
    rect(450, 117, 13, 3, "#8d4352");
    rect(450, 117, 12, 1, amber);
  }
}

function hunt(time, age, arrival, moving) {
  const active = selected === hunter && arrival >= 0;
  const pose = poses.find(([end]) => active && moving && age < end)?.[1] ?? stance(hunter, 2, time, arrival, moving);
  if (active) light(hunter.helper, 104, 64, "#ffaf3f64");
  sprite(pose % 4 * 120, 342 + Math.floor(pose / 4) * 112, 120, 112, 376, 56);
  if (age >= 2800) sprite(422, 588, 12, 13, 430, 154);
  if (pose === 10) sprite(240, 566, 120, 112, 376, 56);
  for (const [start, x, y] of [[1640, 477, 80], [2800, 436, 162]]) {
    const burst = age - start;
    if (!moving || burst < 0 || burst > 420) continue;
    for (let i = 0; i < 10; i++) {
      const r = 9 + burst / 28;
      rect(x + Math.cos(i * .63) * r, y + Math.sin(i * .63) * r, 2, 2, i % 2 ? cream : "#7df0c4");
    }
  }
  chatter(hunter, active, moving, age >= hunted || !active);
}

function heart(x, y) {
  rect(x - 4, y, 3, 1, "#db3656");
  rect(x + 1, y, 3, 1, "#db3656");
  rect(x - 5, y + 1, 11, 3, "#ed4656");
  for (let i = 0; i < 5; i++) rect(x - 4 + i, y + 4 + i, 9 - i * 2, 1, "#db3656");
  rect(x - 3, y + 1, 2, 2, "#ffbda3");
}

function reply(x, moving) {
  const lift = moving ? Math.round(5 * Math.sin(Math.min(1, greeting.age / 450) * Math.PI)) : 0;
  const y = 61 - lift;
  const half = greeting.pair ? 16 : 10;
  rect(x - half, y, half * 2 + 1, 17, ink);
  rect(x - half - 2, y + 2, half * 2 + 5, 13, ink);
  rect(x + 2, y + 16, 6, 4, ink);
  rect(x - half + 1, y + 2, half * 2 - 1, 13, cream);
  rect(x - half, y + 3, half * 2 + 1, 11, cream);
  rect(x + 4, y + 15, 2, 3, cream);
  heart(x - (greeting.pair ? 6 : 0), y + 4);
  if (greeting.pair) heart(x + 6, y + 4);
}

function crew(time, arrival, moving) {
  const cat = greeting ? 3 : [0, 1, 2, 1, 0, 0, 1, 2, 1, 0, 0, 3][Math.floor(time / 275) % 12];
  sprite(412 + cat % 2 * 56, 230 + Math.floor(cat / 2) * 56, 56, 56, 112, 36);
  if (greeting) {
    rect(147, 33, 2, 9, cream);
    rect(149, 34, 3, 2, cream);
    rect(144, 40, 5, 3, cream);
  }

  for (const i of [0, 1]) {
    const station = stations[i];
    const active = station === selected && arrival >= 0;
    if (active) light(station.helper, 104, 64, "#ffaf3f64");
    sprite(stance(station, i, time, arrival, moving) * 68, 188 + i * 74, 68, 74, station.helper - 34, 75);
    chatter(station, active, moving, true);
  }
}

function stance(station, i, time, arrival, moving) {
  const active = station === selected && arrival >= 0;
  const cycle = (time + i * 1320 + 530) % 4180;
  const look = station === hunter ? 6 : 2;
  if (hovered === station || (active && greeting)) return 3;
  if (!moving) return active ? 3 : 0;
  if (active && arrival < 520) return 3;
  if (active && cycle >= 200 && station !== hunter) return [0, 5, 4, 5, 2][Math.floor(cycle / 230) % 5];
  return cycle < 200 ? 1 : cycle < 1290 ? look : 0;
}

function chatter(station, active, moving, free) {
  if (hovered === station && free) {
    const x = station.helper + 17;
    rect(x, 76, 2, 6, cream);
    rect(x + 5, 80, 3, 3, amber);
    rect(x + 8, 77, 3, 3, cream);
    rect(x + 9, 85, 6, 2, cream);
  }
  if (active && greeting) reply(station.helper - 17, moving);
}

function conveyor(time, arrival) {
  for (let i = ticket % 12; i < canvas.width; i += 12) {
    rect(i, 185, 5, 2, "#241b34");
    rect(i, 185, 1, 2, "#ee9673");
  }
  for (const { dock } of stations) {
    for (let i = 0; i < 9; i++) {
      const distance = Math.abs(ticket - dock);
      const color = (i + Math.floor(time / 120)) % 5 === 0 ? cream : amber;
      rect(dock - 22 + i * 5, 195, 4, 8, distance < 19 ? color : "#663545");
    }
  }

  const lift = arrival < 0 ? ticket % 2 : arrival < 350 ? Math.sin(arrival / 110) * 4 : 0;
  light(ticket, 174, 39, "#ff8a3385");
  sprite(410, 188, 48, 38, ticket - 24, 148 - Math.round(lift));
  if (arrival < 0) {
    const direction = Math.sign(selected.dock - departure);
    for (let i = 0; i < 6; i++) {
      const offset = (time / 12 + i * 13) % 41;
      rect(ticket - direction * (25 + offset), 179 - i * 3, 3 + i % 3, 1, amber);
    }
  } else if (arrival < 570) {
    for (let i = 0; i < 14; i++) {
      const radius = 10 + arrival / 17;
      const x = ticket + Math.cos(i * 2) * radius;
      const y = 164 - Math.abs(Math.sin(i * 2) * radius) + arrival ** 2 / 18000;
      rect(x, y, 2, 2, i % 2 ? cream : amber);
    }
  }
}

function placeTicket(x) {
  if (x === ticket) return;
  ticket = x;
  workshop.style.setProperty("--ticket-position", `${(ticket - 88) / 352 * 100}%`);
}

function draw(time, dt, moving) {
  if (dialog.open) return;
  elapsed = moving ? elapsed + dt : duration + hunted;
  if (greeting && selected === hunter && elapsed >= duration) elapsed = Math.max(elapsed, duration + hunted);
  const arrival = elapsed - duration;
  const age = selected === hunter ? arrival : -1;
  if (greeting && moving && arrival >= 0) {
    greeting.age += dt;
    if (greeting.age >= 1300) greeting = null;
  }
  const t = arrival < 0 ? elapsed / duration : 1;
  placeTicket(Math.round(departure + (selected.dock - departure) * t * t * (3 - 2 * t)));

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  sprite(0, 0, 528, 186, 0, 0);
  workbench(time, selected === stations[0]);
  gauge(time, selected === stations[1]);
  bench(time, age);
  if (machines[0].button) outlines(time, moving);
  crew(time, arrival, moving);
  conveyor(time, arrival);
  hunt(time, age, arrival, moving);
  for (let i = 0; i < 41; i++) {
    const x = 15 + (i * 97) % 493 + 6 * Math.sin(i + time / 1010);
    const y = 148 - (time / 115 + i * 41) % 134;
    rect(x, y, 1, 1, i % 3 ? "#ffe39e70" : "#ffd181aa");
  }
}

function display(station) {
  selected = station;
  selected.control.checked = true;
  for (const item of stations) {
    item.note.setAttribute("aria-hidden", String(item !== selected));
  }
  if (redraw) redraw();
  else placeTicket(station.dock);
}

function send(station) {
  greeting = null;
  departure = ticket;
  elapsed = 0;
  duration = redraw ? 350 + Math.abs(station.dock - departure) * 1.8 : 0;
  display(station);
  document.dispatchEvent(new CustomEvent("sound-fx", { detail: "packet" }));
}

function enableStations() {
  pass.addEventListener("click", () => send(stations[(stations.indexOf(selected) + 1) % stations.length]));
  for (const station of stations) {
    station.control.addEventListener("change", () => send(station));
  }
  pass.hidden = route.hidden = false;
  display(selected);
}

function enableHelpers() {
  redraw = animate(workshop, draw);
  for (const station of stations) {
    const target = document.createElement("label");
    target.htmlFor = station.control.id;
    target.style.setProperty("--helper-x", station.helper);
    world.append(target);
    target.addEventListener("pointerenter", event => {
      if (event.pointerType === "touch") return;
      hovered = station;
      redraw();
    });
    target.addEventListener("pointerleave", () => {
      hovered = null;
      redraw();
    });
    station.control.addEventListener("keydown", event => {
      if (station !== selected || (event.key !== " " && event.key !== "Enter")) return;
      event.preventDefault();
      if (!event.repeat) station.control.click();
    });
    station.control.addEventListener("click", () => {
      if (station !== selected) return;
      greeting = { age: 0, pair: greeting?.pair === false };
      document.dispatchEvent(new CustomEvent("sound-fx", { detail: "select" }));
      redraw();
    });
  }
}

function snapshot() {
  const shot = canvas.cloneNode();
  const pen = shot.getContext("2d");
  pen.drawImage(poster, 0, 0);
  pen.drawImage(canvas, 0, 0);
  return shot;
}

function enableMachines() {
  const sheets = { views, parts };
  const { open } = createView(dialog, sheets, snapshot);
  machines.forEach((machine, i) => {
    const { area, create, label } = machine;
    const button = document.createElement("button");
    button.type = "button";
    button.setAttribute("aria-label", label);
    button.setAttribute("aria-haspopup", "dialog");
    ["--x", "--y", "--w", "--h"].forEach((name, n) => button.style.setProperty(name, area[n]));
    for (const event of ["pointerenter", "pointerleave", "blur"]) button.addEventListener(event, redraw);
    button.addEventListener("focus", () => {
      const frame = workshop.getBoundingClientRect();
      const spot = button.getBoundingClientRect();
      if (spot.left < frame.left || spot.right > frame.right) send(stations[i]);
      redraw();
    });
    button.addEventListener("click", () => {
      machine.scene ??= create(sheets);
      document.dispatchEvent(new CustomEvent("sound-fx", { detail: "select" }));
      open(button, machine, machine.scene);
      if (selected !== stations[i]) send(stations[i]);
    });
    machine.button = button;
    world.append(button);
  });
  dialog.addEventListener("close", redraw);
  document.querySelector(".agents-hint").hidden = false;
  redraw();
}

function loadSprites() {
  if (!poster.naturalWidth) {
    const fallback = document.createElement("p");
    fallback.textContent = "The workshop illustration couldn’t load. You can still choose a station below.";
    workshop.replaceChildren(fallback);
    return;
  }
  if (!ctx) return;
  parts.onload = () => {
    enableHelpers();
    views.onload = enableMachines;
    views.src = "art/agents/views.webp";
  };
  parts.src = "art/agents/parts.webp";
}

enableStations();
if (poster.complete) loadSprites();
else {
  poster.addEventListener("load", loadSprites, { once: true });
  poster.addEventListener("error", loadSprites, { once: true });
}
