export const kopiArt = "art/footer/kopi.webp";

// Hand keyframes: time, x, y, tilt. The glass waits at x 711 and the counter is at y 216.
const drinks = [
  {
    name: "kopi tubruk",
    note: "Kopi tubruk. Let the grounds settle first.",
    tool: { x: 132, y: 0, w: 52, h: 40, grip: [23, 5], step: 8, last: 5, lip: [-21, 4] },
    stream: ["#4a1c1e", "#a8552f", "#ffcf8a"], width: 3, pour: [900, 1950], rim: 11, hot: true, lean: 0,
    hand: [[0, 740, 206, 0], [250, 721, 208, 0], [560, 739, 184, 0], [850, 733, 174, 20], [950, 733, 172, 32],
      [1500, 732, 157, 34], [1900, 732, 158, 34], [2050, 733, 170, 8], [2350, 739, 184, 0], [2600, 722, 208, 0], [2750, 710, 208, 0], [3000, 730, 208, 0]],
  },
  {
    name: "es kopi susu",
    note: "Es kopi susu. Stir it before the ice melts.",
    tool: { x: 132, y: 66, w: 22, h: 22, grip: [11, 11], step: 22, last: 6, lip: [-4, -7] },
    stream: ["#d9b9a6", "#fff6e0", "#ffffff"], width: 2, pour: [900, 2000], rim: 8, hot: false, lean: -16,
    hand: [[0, 740, 206, 0], [250, 721, 208, 0], [560, 727, 228, 0], [850, 721, 184, 66], [950, 721, 180, 110],
      [1500, 720, 162, 110], [1950, 720, 163, 110], [2080, 721, 180, 44], [2350, 727, 228, 0], [2600, 722, 208, 0], [2750, 710, 208, 0], [3000, 730, 208, 0]],
  },
  {
    name: "teh tarik",
    note: "Teh tarik. Pulled long for the foam.",
    tool: { x: 132, y: 40, w: 26, h: 26, grip: [13, 13], step: 18, last: 6, lip: [-7, -8] },
    stream: ["#a8583a", "#f0a35a", "#ffe9bd"], width: 4, pour: [880, 2280], rim: 10, hot: true, lean: -16,
    hand: [[0, 740, 206, 0], [250, 721, 208, 0], [560, 728, 230, 0], [850, 723, 194, 60], [950, 723, 190, 90],
      [1300, 723, 157, 90], [1600, 723, 181, 90], [1980, 723, 156, 92], [2230, 723, 157, 104], [2380, 725, 188, 36], [2560, 728, 230, 0], [2720, 722, 208, 0], [2850, 710, 208, 0], [3000, 730, 208, 0]],
  },
];
const end = 3000;
const spot = 711;
const slots = [675, 687, 699];
const limbs = [
  [0, 5, 0, "#0f1f33"], [1, 4, 0, "#1c1130"], [1, 3, 0, "#e58f5b"],
  [0, 4, 0, "#236b70"], [0, 2, 1, "#3d998b"], [1, 1, 1, "#ffcd88"],
];
const poses = { idle: 0, blink: 1, turn: 2, grin: 3, shut: 4, joy: 5, wink: 6, pour: 7 };

const clamp = (n, low, high) => Math.max(low, Math.min(high, n));
const ease = t => t * t * (3 - 2 * t);

function at(keys, time) {
  const next = keys.findIndex(key => key[0] > time);
  if (next === -1) return keys.at(-1).slice(1);
  const [from, to] = [keys[next - 1], keys[next]];
  const t = ease((time - from[0]) / (to[0] - from[0]));
  return from.slice(1).map((n, i) => n + (to[i + 1] - n) * t);
}

function limb(ctx, sx, sy, hx, hy, side) {
  const dx = hx - sx;
  const dy = hy - sy;
  const far = Math.hypot(dx, dy) || 1;
  const d = Math.min(far, 40.9);
  const along = (41 + d * d) / (2 * d);
  const out = Math.sqrt(Math.max(0, 441 - along * along)) * clamp((side * dx - 4) / 10, -1, 1);
  const ex = sx + (dx * along - side * dy * out) / far;
  const ey = sy + (dy * along + side * dx * out) / far;
  const path = [[], []];
  for (let i = 0; i <= 40; i++) {
    const t = i / 20;
    const x = t < 1 ? sx + (ex - sx) * t : ex + (hx - ex) * (t - 1);
    const y = t < 1 ? sy + (ey - sy) * t : ey + (hy - ey) * (t - 1);
    path[i > 21 ? 1 : 0].push([Math.floor(x + .5), Math.floor(y + .5)]);
  }
  for (const [part, r, lift, color] of limbs) {
    const cut = r > 1 ? 1 : 0;
    ctx.fillStyle = color;
    for (const [x, y] of path[part]) {
      ctx.fillRect(x - r - lift, y - r + cut - lift, 2 * r, 2 * (r - cut));
      ctx.fillRect(x - r + cut - lift, y - r - lift, 2 * (r - cut), 2 * r);
    }
  }
}

function steam(ctx, x, y, height, time, strength) {
  ctx.fillStyle = "#fff7c9";
  for (let i = 1; i < height; i++) {
    const wave = Math.sin(i / 4 - time / 470 + x);
    ctx.globalAlpha = strength * (1 - i / height) * (.48 + .14 * wave);
    ctx.fillRect(x - Math.round(i / 8 + wave * i / 7), y - i, 2, 1);
  }
  ctx.globalAlpha = 1;
}

function stream(ctx, { stream: [dark, body, light], width }, x0, y0, x1, y1, time) {
  const drop = Math.max(1, y1 - y0);
  for (let y = y0; y < y1; y++) {
    const fall = (y - y0) / drop;
    const x = Math.round(x0 + (x1 - x0) * Math.sqrt(fall));
    const w = fall > .6 ? Math.max(2, width - 1) : width;
    ctx.fillStyle = dark;
    ctx.fillRect(x - 1, y, w + 1, 1);
    ctx.fillStyle = body;
    ctx.fillRect(x, y, w, 1);
    if ((y - Math.floor(time / 9)) % 9 > -6) {
      ctx.fillStyle = light;
      ctx.fillRect(x + (width > 2 ? 1 : 0), y, 1, 1);
    }
  }
  ctx.fillStyle = light;
  for (let i = 0; i < 6; i++) {
    const age = (time / 260 + i * .37) % 1;
    const side = i % 2 ? 1 : -1;
    ctx.fillRect(x1 + side * Math.round(1 + age * (3 + i)), y1 - Math.round(age * (1 - age) * (18 + 3 * i)), 1, 1);
  }
}

function addButton(parent, className, label) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = className;
  button.setAttribute("aria-label", label);
  parent.append(button);
  return button;
}

function addSign(scene) {
  const footer = scene.closest("footer");
  const sign = addButton(scene.parentElement, "station-sign", "");
  function show(stall) {
    footer.classList.toggle("at-kopi", stall);
    sign.textContent = stall ? "← CAT" : "KOPI →";
    sign.setAttribute("aria-label", stall ? "CAT, go back to the bench" : "KOPI, go to the coffee stall");
  }
  sign.addEventListener("click", () => show(!footer.classList.contains("at-kopi")));
  footer.addEventListener("focusin", ({ target }) => {
    if (target.matches(".station-kopi")) show(true);
    if (target.matches(".station-cat")) show(false);
  });
  show(false);
}

export function createKopi(scene, sheet, redraw) {
  const button = addButton(scene, "station-kopi", "Order a coffee");
  const tip = document.createElement("span");
  tip.setAttribute("aria-hidden", "true");
  button.append(tip);
  const status = document.createElement("span");
  status.className = "sr-only";
  status.setAttribute("role", "status");
  scene.append(status);
  addSign(scene);

  const hand = { x: 762, y: 203 };
  let body = 768;
  let next = 0;
  let order = null;
  let queued = false;
  let served = [];
  let age = 0;
  let rest = Infinity;

  function say(line) {
    status.textContent = tip.textContent = line;
    button.classList.toggle("serving", line !== "");
  }

  function cue(detail) {
    document.dispatchEvent(new CustomEvent("sound-fx", { detail }));
  }

  function begin() {
    if (served.length === slots.length) served = [];
    order = drinks[next];
    next = (next + 1) % drinks.length;
    age = 0;
    rest = Infinity;
    say(`Making ${order.name}.`);
  }

  function finish() {
    served.push(order);
    say(order.note);
    cue("served");
    order = null;
    rest = 0;
    if (queued) {
      queued = false;
      begin();
    }
  }

  button.addEventListener("click", () => {
    if (order) {
      queued = true;
      status.textContent = "One more after this.";
    } else {
      begin();
      cue("select");
    }
    redraw();
  });
  for (const event of ["pointerenter", "pointerleave", "focus", "blur"]) button.addEventListener(event, redraw);

  function drinkAt(ctx, drink, x, y = 192, level = 24) {
    const column = 220 + drinks.indexOf(drink) * 34;
    ctx.drawImage(sheet, column, 92, 17, 24, x - 8, y, 17, 24);
    if (level) ctx.drawImage(sheet, column + 17, 116 - level, 17, level, x - 8, y + 24 - level, 17, level);
  }

  function face(time, moving) {
    if (rest < 1600) return [poses.joy, 0];
    if (order) {
      const [from, to] = order.pour;
      if (age < 330) return [poses.grin, age < 170 ? 1 : 0];
      if (order === drinks[2] && age > 1850 && age < to) return [poses.wink, -1];
      if (age > from && age < to) return [poses.pour, clamp(Math.round((hand.y - 176) / 9), -2, 2)];
      return [age > 2650 ? poses.grin : poses.idle, age > 2650 ? 0 : 1];
    }
    const blink = moving && time % 3700 > 3570;
    if (button.matches(":hover, :focus-visible")) return [blink ? poses.shut : poses.grin, 0];
    const train = time % 11000 > 7600 && time % 11000 < 10200;
    return [blink ? poses.blink : poses.idle, train ? -1 : 2];
  }

  function draw(ctx, time, dt, moving) {
    if (order) {
      const last = age;
      age = moving ? age + dt : end;
      if (moving && last < order.pour[0] && age >= order.pour[0]) cue("pour");
      if (age >= end) finish();
    }
    while (!moving && order) finish();
    if (rest < Infinity) {
      rest += dt;
      if (rest > 4200) {
        rest = Infinity;
        say("");
      }
    }

    const wipe = moving && !button.matches(":hover, :focus-visible") ? time / 230 : 0;
    const [tx, ty, tilt] = order ? at(order.hand, age) : [760 + 2 * Math.cos(wipe), 203 + 2 * Math.sin(wipe), 0];
    const step = moving ? 1 - Math.exp(-dt / 38) : 1;
    hand.x += (tx - hand.x) * step;
    hand.y += (ty - hand.y) * step;
    body += (768 + (order && age < 2850 ? order.lean : 0) - body) * (moving ? 1 - Math.exp(-dt / 110) : 1);
    const x = Math.round(body);
    const hx = Math.round(hand.x);
    const hy = Math.round(hand.y);
    const [pose, nod] = face(time, moving);
    const holding = order && age > 560 && age < 2350 + (order === drinks[2] ? 210 : 0);
    const kettleHeld = holding && order === drinks[0];

    if (!order || !kettleHeld) steam(ctx, 717, 186, 30, time, moving ? Math.min(1, time / 1200) : 1);
    served.forEach((drink, i) => {
      drinkAt(ctx, drink, slots[i]);
      if (drink.hot) steam(ctx, slots[i], 199, 17, time, .9);
    });

    ctx.save();
    ctx.beginPath();
    ctx.rect(640, 148, 224, 68);
    ctx.clip();
    ctx.drawImage(sheet, 132, 92, 40, 34, x - 20, 182, 40, 34);
    ctx.drawImage(sheet, (nod + 2) * 26, pose * 36, 26, 36, x - 13, 154, 26, 36);
    const other = order ? [x + 4, 211] : [x + 3, 206];
    limb(ctx, x - 12, 196, hx, hy, -1);
    limb(ctx, x + 11, 196, ...other, 1);
    ctx.drawImage(sheet, 172, 92, 14, 28, x + 4, 188, 14, 28);
    if (!kettleHeld) ctx.drawImage(sheet, 132, 0, 52, 40, 716, 179, 52, 40);
    if (!order) {
      ctx.drawImage(sheet, 220, 92, 17, 20, x - 10, 191, 17, 20);
      ctx.fillStyle = "#fff6e0";
      ctx.fillRect(hx - 4, hy - 4, 8, 7);
      ctx.fillStyle = "#e04840";
      ctx.fillRect(hx - 4, hy + 1, 8, 1);
    } else {
      const { tool, pour: [from, to], rim } = order;
      const filled = clamp((age - from - 90) / (to - from), 0, 1);
      const level = filled ? Math.round(4 + 20 * filled) : 0;
      const slide = ease(clamp((age - 2650) / 350, 0, 1));
      const gx = Math.round(spot + (slots[served.length] - spot) * slide);
      const rise = Math.round(20 * (1 - ease(clamp(age / 230, 0, 1))));
      drinkAt(ctx, order, gx, 192 + rise, level);
      if (holding) {
        const cell = clamp(Math.round(tilt / tool.step), 0, tool.last);
        if (age > from && age < to + 110) {
          const angle = cell * tool.step * Math.PI / 180;
          const [lx, ly] = tool.lip;
          const lipX = hx + Math.round(lx * Math.cos(angle) + ly * Math.sin(angle));
          const lipY = hy + Math.round(ly * Math.cos(angle) - lx * Math.sin(angle));
          const surface = Math.max(192 + rim, 214 - Math.round(filled * (22 - rim)));
          const head = Math.min(surface, lipY + Math.round((age - from) / 3));
          const tail = age > to ? lipY + Math.round((age - to) / 3) : lipY;
          if (tail < head) stream(ctx, order, lipX, tail, spot, head, time);
        }
        ctx.drawImage(sheet, tool.x + cell * (tool.w === 22 ? 26 : tool.w), tool.y, tool.w, tool.h, hx - tool.grip[0], hy - tool.grip[1], tool.w, tool.h);
      }
      if (order.hot && filled > .3) steam(ctx, gx, 200, 22, time, filled);
    }
    const flat = order && !holding;
    ctx.drawImage(sheet, flat ? 202 : 186, 92, 8, 8, hx - 4, hy - 4, 8, 8);
    ctx.drawImage(sheet, order ? 210 : 194, 92, 8, 8, other[0] - 4, other[1] - 4, 8, 8);
    ctx.restore();

    if (queued) {
      ctx.fillStyle = "#3b1830";
      ctx.fillRect(786, 150, 9, 11);
      ctx.fillStyle = "#fff0cf";
      ctx.fillRect(787, 151, 7, 9);
      ctx.fillStyle = "#d9343f";
      ctx.fillRect(788, 153, 5, 1);
      ctx.fillRect(788, 156, 3, 1);
    }
    if (rest < 2400) {
      const pop = moving ? Math.round(3 * Math.max(0, 1 - rest / 140)) : 0;
      ctx.drawImage(sheet, 322, 92, 21, 19, x - 35, 151 + pop, 21, 19);
    }
  }

  return { draw, glance: () => order ? { x: 1, y: hand.y < 175 ? -.45 : -.2 } : null };
}
