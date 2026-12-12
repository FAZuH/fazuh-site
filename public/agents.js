import { animate } from "./motion.js";

const workshop = document.querySelector("#agents-workshop");
const world = workshop.querySelector(".agents-world");
const poster = workshop.querySelector("img");
const canvas = workshop.querySelector("canvas");
const ctx = canvas.getContext("2d");
const parts = new Image();
const pass = document.querySelector(".agents-pass");
const route = document.querySelector(".agents-route");
const stations = Array.from(route.querySelectorAll("input"), (control, index) => ({
  control,
  note: document.getElementById(control.getAttribute("aria-controls")),
  dock: 88 + index * 176,
  helper: [94, 236, 421][index],
}));
let selected = stations.find(station => station.control.checked);
let ticket = stations[0].dock;
let departure = selected.dock;
let duration = 0;
let elapsed = 1500;
let hovered;
let greeting;
let redraw;

const amber = "#ffb570";
const cream = "#fff4bb";
const mint = "#83fee0";
const ink = "#17162c";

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

function printer(time, active) {
  const wave = Math.sin(time / 370);
  const height = active ? 12 + Math.round(wave * 7) : 5;
  rect(461, 108, 24, height + 1, "#773446");
  rect(462, 108, 22, height, cream);
  for (let i = height - 4; i >= 0; i -= 3) {
    rect(465, 108 + i, i % 2 ? 12 : 16, 1, "#b06350");
  }
  if (active) {
    rect(481, 123, 7, 2, wave > 0 ? amber : mint);
    light(477, 108, 42, "#ff794d4a");
  }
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

  stations.forEach((station, i) => {
    const active = station === selected && arrival >= 0;
    const cycle = (time + i * 1320 + 530) % 4180;
    let pose = cycle < 200 ? 1 : cycle < 1290 ? 2 : 0;
    if (hovered === station || (active && greeting)) pose = 3;
    else if (!moving) pose = active ? 3 : 0;
    else if (active && arrival < 520) pose = 3;
    else if (active && cycle >= 200) pose = [0, 5, 4, 5, 2][Math.floor(cycle / 230) % 5];
    if (active) light(station.helper, 104, 64, "#ffaf3f64");
    sprite(pose * 68, 188 + i * 74, 68, 74, station.helper - 34, 75);
    if (hovered === station) {
      const x = station.helper + 17;
      rect(x, 76, 2, 6, cream);
      rect(x + 5, 80, 3, 3, amber);
      rect(x + 8, 77, 3, 3, cream);
      rect(x + 9, 85, 6, 2, cream);
    }
    if (active && greeting) reply(station.helper - 17, moving);
  });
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
  elapsed = moving ? elapsed + dt : duration + 1500;
  const arrival = elapsed - duration;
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
  printer(time, selected === stations[2]);
  crew(time, arrival, moving);
  conveyor(time, arrival);
  for (let i = 0; i < 41; i++) {
    const x = 15 + (i * 97) % 493 + 6 * Math.sin(i + time / 1010);
    const y = 148 - (time / 115 + i * 41) % 134;
    rect(x, y, 1, 1, i % 3 ? "#ffe39e70" : "#ffd181aa");
  }
}

function enableStations() {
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

function loadSprites() {
  if (!poster.naturalWidth) {
    const fallback = document.createElement("p");
    fallback.textContent = "The workshop illustration couldn’t load. You can still choose a station below.";
    workshop.replaceChildren(fallback);
    return;
  }
  if (!ctx) return;
  parts.onload = enableHelpers;
  parts.src = "art/agents/parts.webp";
}

enableStations();
if (poster.complete) loadSprites();
else {
  poster.addEventListener("load", loadSprites, { once: true });
  poster.addEventListener("error", loadSprites, { once: true });
}
