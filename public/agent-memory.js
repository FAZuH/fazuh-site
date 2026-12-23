import { along, bend, clamp, cream, createLayer, during, ease, follow, gold, hash, ink, mint, robot, rose, stance } from "./agent-kit.js";

const steps = [
  { name: "Fill", length: 8000, note: "Everything an agent reads stays in its context window: my messages, files, test logs. A long session fills it." },
  { name: "Warn", length: 5500, end: 2600, note: "Past 70%, Context Watch taps the agent on the shoulder. It still has room to act." },
  { name: "Save", length: 7500, note: "First the agent writes down what it can’t afford to lose. Each note links to the ones it already has." },
  { name: "Compact", length: 6500, note: "Then old logs are thrown out and the rest is pressed into one short summary." },
  { name: "Recall", length: 9500, end: 8600, note: "Later a test fails again. One memory wakes the ones around it, and the old fix comes back." },
];

const kinds = {
  rule: ["#7d5cc4", "#b79aff", "#4a3484", "#fff4e2"],
  you: ["#f0a04b", "#ffd68c", "#a85d2c", "#3b1830"],
  file: ["#4a83c9", "#9accff", "#2b4f86", "#f2f9ff"],
  log: ["#8a4a62", "#c47a8c", "#552a40", "#ffd9d9"],
  idea: ["#3fae97", "#9af5da", "#226b62", "#0e2b2c"],
  short: ["#ffc65c", "#fff4bb", "#c07a2a", "#3b1830"],
  bad: ["#e8455a", "#ff9aa5", "#8c1f38", "#fff4e2"],
};

// kind, label, row from the bottom, height in rows, left edge and width as a share of the tank
const piles = {
  wide: [
    ["rule", "my rules", 0, 1, 0, 1], ["you", "fix the search", 1, 1, 0, 1], ["file", "search.rs", 2, 1, 0, .5],
    ["file", "index.rs", 2, 1, .5, .5], ["log", "test log", 3, 3, 0, 1], ["idea", "a plan", 6, 1, 0, .4],
    ["file", "query docs", 6, 1, .4, .6], ["idea", "first patch", 7, 1, 0, 1], ["log", "test log", 8, 3, 0, 1],
    ["you", "why only at midnight?", 11, 1, 0, 1], ["idea", "second patch", 12, 1, 0, 1],
  ],
  tall: [
    ["rule", "my rules", 0, 1, 0, 1], ["you", "why midnight?", 1, 1, 0, 1], ["file", "search.rs", 2, 1, 0, 1],
    ["log", "test log", 3, 2, 0, 1], ["idea", "patch", 5, 1, 0, 1],
  ],
};

const tones = { people: "#ffcf87", code: "#7ff5d6", slips: "#ff8fa3", facts: "#9fd0ff" };
// name, group, place in the brain, side its label goes. The last three are the notes saved in step 3.
const memories = [
  ["time zones", "code", .46, .19, "up"],
  ["WIB is UTC+7", "facts", .65, .15, "right"],
  ["retry once", "code", .17, .5, "down"],
  ["no hype", "people", .1, .37, "left"],
  ["plain words", "people", .25, .7, "left"],
  ["small PRs", "people", .41, .66, "down"],
  ["release day", "facts", .56, .62, "down"],
  ["lost branch", "slips", .72, .56, "right"],
  ["old cache", "slips", .85, .46, "right"],
  ["port 8080", "facts", .82, .28, "right"],
  ["cat is asleep", "facts", .77, .8, "right"],
  ["midnight bug", "slips", .28, .29, "left"],
  ["search index", "code", .69, .36, "right"],
  ["fake clock", "code", .5, .42, "down"],
].map(([name, group, u, v, side]) => ({ name, color: tones[group], u, v, side }));
const relations = [
  ["midnight bug", "time zones"], ["midnight bug", "fake clock"], ["midnight bug", "retry once"], ["time zones", "WIB is UTC+7"],
  ["time zones", "fake clock"], ["search index", "old cache"], ["search index", "port 8080"], ["old cache", "lost branch"],
  ["lost branch", "release day"], ["release day", "small PRs"], ["release day", "cat is asleep"], ["small PRs", "plain words"],
  ["small PRs", "retry once"], ["plain words", "no hype"], ["old cache", "cat is asleep"],
].map(pair => pair.map(name => memories.findIndex(memory => memory.name === name)));
const saved = memories.length - 3;
const tour = ["cat is asleep", "old cache", "small PRs", "WIB is UTC+7", "search index", "plain words"];

const inside = (u, v) => Math.hypot((u - .47) / .42, (v - .42) / .36) < 1 && v < .7;

function grow() {
  const spots = memories.map(memory => ({ ...memory }));
  for (let i = 0; i < 900 && spots.length < memories.length + 38; i++) {
    const [u, v] = [hash(i * 2 + .3), hash(i * 2 + 1.7)];
    if (inside(u, v) && spots.every(spot => Math.hypot(u - spot.u, (v - spot.v) * .75) > .075)) spots.push({ u, v });
  }
  const links = relations.map(([a, b]) => ({ a, b, named: true }));
  for (let i = memories.length; i < spots.length; i++) {
    const near = spots.map((spot, n) => [Math.hypot(spot.u - spots[i].u, (spot.v - spots[i].v) * .75), n]).sort((a, b) => a[0] - b[0]);
    for (const [, n] of near.slice(1, 3)) links.push({ a: i, b: n });
  }
  return { spots, links };
}

// How many links away each memory is from the one that wakes first.
function ripple({ spots, links }, seed) {
  const far = spots.map(() => Infinity);
  far[seed] = 0;
  for (const [named, cost] of [[true, 1], [false, .7]]) {
    for (let round = 0; round < 6; round++) {
      for (const link of links) {
        if (Boolean(link.named) !== named) continue;
        far[link.a] = Math.min(far[link.a], far[link.b] + cost);
        far[link.b] = Math.min(far[link.b], far[link.a] + cost);
      }
    }
  }
  return far;
}

const shapes = {
  wide: {
    tank: ["tankWide", 6, 8, 164, 238], well: [18, 25, 140, 204], row: 12, dial: [184, 6], keeper: [221, 250],
    dome: ["domeWide", 274, 2, 262, 204], brain: ["brainWide", 298, 30, 216, 168], floor: 246,
    out: [[166, 112], [280, 112]], back: [[280, 140], [166, 140]], wheels: [[181, 74], [-52, 150], [508, 170], [440, -40], [96, -52]],
  },
  tall: {
    tank: ["tankTall", 1, 1, 108, 126], well: [13, 18, 84, 92], row: 11, dial: [111, -1], keeper: [151, 137],
    dome: ["domeTall", 1, 126, 186, 112], brain: ["brainTall", 19, 134, 150, 104], floor: 264,
    out: [[34, 118], [34, 152]], back: [[72, 136], [72, 118]], wheels: [[-40, 98], [112, 70], [60, -48]],
  },
};
const story = { seed: saved, start: 2300, answer: saved + 2, asked: false };
const beat = 640;

export function createMemory(sheets) {
  const graph = grow();
  let shape, pile, rows, hall, mesh, spots, links, ox, oy;
  let plan = story;
  let far = ripple(graph, plan.seed);
  let turn = 0;

  function tube(pen, [[x, y], [u, v]]) {
    const flat = y === v;
    const [left, top, length] = [Math.min(x, u), Math.min(y, v), Math.abs(flat ? u - x : v - y)];
    const put = (offset, size, color) => flat ? pen.rect(left, top + offset, length, size, color) : pen.rect(left + offset, top, size, length, color);
    put(-5, 11, ink);
    put(-4, 9, "#1c3f57");
    put(-3, 1, "#8fe0da");
    put(-1, 3, "#122c42");
    for (const t of [.14, .5, .86]) {
      const at = Math.round(length * t);
      if (flat) pen.card(left + at - 3, top - 7, 6, 15, "#a3504f");
      else pen.card(left - 7, top + at - 3, 15, 6, "#a3504f");
      if (flat) pen.rect(left + at - 2, top - 6, 1, 13, "#ffcf87");
      else pen.rect(left - 6, top + at - 2, 13, 1, "#ffcf87");
    }
  }

  function layout(name, width, height, left, top) {
    shape = shapes[name];
    [ox, oy] = [left, top];
    pile = piles[name].map(([kind, label, row, tall, from, share]) => ({ kind, label, row, tall, from, share }));
    rows = Math.floor(shape.well[3] / shape.row);
    const [brain, bx, by, bw, bh] = shape.brain;
    spots = graph.spots.map(spot => ({ ...spot, x: Math.round(ox + bx + spot.u * bw), y: Math.round(oy + by + spot.v * bh) }));
    links = graph.links.map(link => {
      const [a, b] = [spots[link.a], spots[link.b]];
      const sway = (hash(link.a * 7 + link.b) - .5) * 14;
      return { ...link, line: bend([a.x, a.y], [(a.x + b.x) / 2 + sway, (a.y + b.y) / 2 - sway], [b.x, b.y]) };
    });

    hall = createLayer(width, height, sheets);
    hall.tile("hall", 0, 0, width, height);
    const floor = oy + shape.floor;
    const [, dx, dy, dw, dh] = shape.dome;
    hall.glow(ox + dx + dw / 2, oy + dy + dh * .6, dw * .8, "#3b4fd6", .5);
    hall.glow(ox + shape.tank[1] + shape.tank[3] / 2, oy + shape.tank[2] + shape.tank[4] / 2, shape.tank[4] * .7, "#0e8f86", .45);
    hall.tile("bench", 0, floor, width, Math.min(64, Math.max(1, height - floor)));
    hall.rect(0, floor + 64, width, height, "#1a1228");

    mesh = createLayer(width, height, sheets);
    mesh.sprite(brain, ox + bx, oy + by);
    for (const link of links) {
      if (Math.max(link.a, link.b) >= saved && link.named) continue;
      mesh.fade(link.named ? .34 : .16, () => mesh.line(link.line, "#d9ccff"));
    }
    for (const spot of spots.slice(memories.length)) mesh.fade(.45, () => mesh.rect(spot.x - 1, spot.y - 1, 2, 2, "#e9ddff"));
  }

  const [bx, by] = [() => ox + shape.well[0], () => oy + shape.well[1] + shape.well[3]];
  const middle = brick => [bx() + (brick.from + brick.share / 2) * shape.well[2], by() - (brick.row + brick.tall / 2) * shape.row];

  function brick(pen, { kind, label, from, share, tall }, bottom, height = tall * shape.row, shown = 1) {
    const [body, light, dark, words] = kinds[kind];
    const x = Math.round(bx() + from * shape.well[2]);
    const width = Math.round(share * shape.well[2]);
    const y = Math.round(bottom - height);
    const h = Math.max(2, Math.round(height));
    pen.rect(x, y, width, h, ink);
    pen.rect(x + 1, y + 1, width - 2, h - 2, body);
    pen.rect(x + 1, y + 1, width - 2, 1, light);
    pen.rect(x + 1, y + 1, 1, h - 2, light);
    pen.rect(x + 1, y + h - 2, width - 2, 1, dark);
    if (height < tall * shape.row * .8) return;
    pen.text(label, x + 4, y + (shape.row > 11 ? 2 : 1), words);
    for (let i = 1; i < tall * 2 - 1; i++) {
      pen.rect(x + 5, y + 8 + i * 6, (width - 12) * (.35 + .6 * hash(i + from * 9)), 1, dark);
    }
    if (shown < 1) {
      for (let v = 0; v < h; v += 4) {
        for (let u = 0; u < width; u += 4) if (hash(u * 7 + v * 13 + tall) > shown) pen.rect(x + u, y + v, 4, 4, "#0c2231");
      }
    }
  }

  // Draws the tank for this moment and returns how full it is, 0 to 1.
  function fill(pen, step, age, time, moving) {
    const base = by();
    const unit = shape.row;
    const [, , width, height] = shape.well;
    pen.rect(bx(), base - height, width, height, "#0c2231");
    pen.fade(.5, () => pen.rect(bx(), base - 26, width, 26, "#103345"));
    for (let i = 0; moving && i < 9; i++) {
      const lift = (time / 26 + hash(i) * 300) % height;
      pen.fade(.4, () => pen.rect(bx() + 6 + hash(i + 9) * (width - 12), base - lift, 1, 1, mint));
    }
    if (step === 0) {
      const gap = (steps[0].length - 2300) / pile.length;
      let full = 0;
      pile.forEach((item, i) => {
        const t = during(age, 500 + i * gap, 430);
        if (!t) return;
        if (t === 1) full = Math.max(full, item.row + item.tall);
        const since = age - 930 - i * gap;
        const bounce = since > 0 && since < 150 ? 2 * Math.sin(since / 150 * Math.PI) : 0;
        brick(pen, item, base - item.row * unit - (1 - t * t) * height - bounce);
        const [x] = middle(item);
        if (since > 0) pen.burst(x, base - item.row * unit, since, kinds[item.kind][1], 8, 380);
      });
      return full / rows;
    }
    const top = Math.max(...pile.map(({ row, tall }) => row + tall));
    if (step < 3) {
      for (const item of pile) brick(pen, item, base - item.row * unit);
      return top / rows;
    }
    if (step === 3 && age < 2900) {
      const logs = pile.filter(({ kind }) => kind === "log");
      const gone = during(age, 400, 900);
      const drop = ease(during(age, 1100, 500));
      const sunk = ({ row }) => row - drop * logs.reduce((sum, log) => sum + (log.row < row ? log.tall : 0), 0);
      const tops = pile.filter(({ kind }) => kind !== "log").map(item => sunk(item) + item.tall);
      const high = Math.max(...tops);
      const plate = height - (height - unit * 2) * ease(during(age, 1500, 1350));
      const squeeze = clamp((plate - unit) / ((high - 1) * unit));
      for (const item of pile) {
        if (item.kind === "log") {
          if (gone < 1) brick(pen, item, base - item.row * unit, undefined, 1 - gone);
        } else if (item.kind === "rule") brick(pen, item, base);
        else brick(pen, item, base - unit - (sunk(item) - 1) * unit * squeeze, item.tall * unit * squeeze);
      }
      for (const log of logs) pen.burst(...middle(log), age - 500, "#c47a8c", 22, 900);
      press(pen, base - plate);
      return Math.min(high, plate / unit) / rows;
    }
    brick(pen, pile[0], base);
    const fresh = step === 3 ? 1 - during(age, 2900, 1500) : 0;
    const [x, y] = [bx() + width / 2, base - unit * 1.5];
    brick(pen, { kind: "short", label: "summary", from: 0, share: 1, tall: 1 }, base - unit);
    pen.glow(x, y, 70, gold, .25 + .6 * fresh);
    if (step === 3) {
      pen.burst(x - 30, y, age - 2900, gold, 18, 900);
      pen.burst(x + 30, y, age - 2950, cream, 18, 900);
      press(pen, base - unit * 2 - (height - unit * 2) * ease(during(age, 3300, 1000)));
      return 2 / rows;
    }
    let full = 2;
    if (!plan.asked) {
      const t = during(age, 300, 420);
      if (t) brick(pen, { kind: "bad", label: "test failed", from: 0, share: 1, tall: 1 }, base - unit * 2 - (1 - t * t) * height);
      if (t === 1) full = 3;
    }
    const home = plan.start + 4700;
    if (age > home) {
      brick(pen, { kind: "idea", label: spots[plan.answer].name, from: 0, share: 1, tall: 1 }, base - unit * full);
      pen.glow(x, base - unit * (full + .5), 60, mint, .7 * (1 - during(age, home, 900)));
      full++;
    }
    return full / rows;
  }

  function press(pen, bottom) {
    const [left, width] = [bx(), shape.well[2]];
    const top = oy + shape.well[1];
    if (bottom <= top) return;
    pen.rect(left + width / 2 - 5, top, 10, bottom - top, ink);
    pen.rect(left + width / 2 - 4, top, 8, bottom - top, "#8f96c9");
    pen.rect(left + width / 2 - 3, top, 2, bottom - top, "#dfe3ff");
    pen.card(left, bottom - 10, width, 10, "#a3504f");
    pen.rect(left + 1, bottom - 9, width - 2, 1, "#ffcf87");
    for (let i = 0; i < width - 8; i += 12) pen.rect(left + 6 + i, bottom - 5, 2, 2, "#5e2844");
  }

  function meter(pen, level, step, time, moving) {
    const [dx, dy] = shape.dial;
    const [x, y] = [ox + dx + 37, oy + dy + 37];
    const alarm = step === 1;
    pen.sprite("dial", ox + dx, oy + dy);
    if (alarm) pen.glow(x, y, 46, "#ff914b", .6);
    const load = level + (alarm && moving ? .012 * Math.sin(time / 60) : 0);
    const angle = 2.757 + load * 3.9;
    for (let i = -4; i < 19; i++) pen.rect(x + i * Math.cos(angle), y + i * Math.sin(angle), 2, 2, "#ff7559");
    pen.rect(x - 3, y - 3, 7, 7, ink);
    pen.rect(x - 2, y - 2, 5, 5, gold);
    for (let i = 0; i < 6 * level; i++) pen.rect(x - 10 + i * 4, y + 11, 2, 5, i > 3 ? gold : mint);

    const [name, tx, ty, tw] = shape.tank;
    pen.sprite(name, ox + tx, oy + ty);
    const line = by() - shape.well[3] * .7;
    const flash = alarm && (!moving || time % 900 < 520);
    pen.fade(flash || !alarm ? .95 : .3, () => {
      for (let i = 0; i < shape.well[2]; i += 6) pen.rect(bx() + i, line, 4, 1, alarm ? "#fff4bb" : gold);
    });
    if (alarm) pen.glow(bx() + shape.well[2] / 2, line, shape.well[2] * .7, "#ff7a3c", flash ? .8 : .3);
    const plate = Math.round(ox + tx + tw / 2);
    pen.card(plate - 17, oy + ty + 2, 34, 13, "#1a1030", gold);
    pen.text(`${Math.round(level * 100)}%`, plate + 1, oy + ty + 5, level >= .7 ? "#ff9a6b" : mint, .5);
    if (alarm) pen.icon("bell", plate + 20 + (moving ? Math.round(Math.sin(time / 90)) : 0), oy + ty + 3, "#ffe680");
  }

  function note(pen, x, y, color) {
    pen.glow(x, y, 18, color, .9);
    pen.card(Math.round(x) - 5, Math.round(y) - 5, 10, 10, cream);
    pen.rect(x - 3, y - 2, 6, 1, "#8d4352");
    pen.rect(x - 3, y + 1, 4, 1, "#8d4352");
  }

  function spark(pen, spot, color, size, light) {
    pen.glow(spot.x, spot.y, 10 + size * 3, color, light);
    const r = size >> 1;
    pen.rect(spot.x - r - 1, spot.y - r, size + 2, size, ink);
    pen.rect(spot.x - r, spot.y - r - 1, size, size + 2, ink);
    pen.rect(spot.x - r, spot.y - r, size, size, color);
    pen.rect(spot.x - r, spot.y - r, Math.max(1, size - 3), 1, "#ffffff");
  }

  function label(pen, spot, alpha, lead) {
    const width = spot.name.length * 6 + 7;
    const narrow = shape === shapes.tall;
    const side = narrow ? "up" : spot.side;
    const x = { left: spot.x - width - 6, right: spot.x + 7 }[side] ?? spot.x - width / 2;
    const y = { up: spot.y - 18, down: spot.y + 6 }[side] ?? spot.y - 6;
    const left = clamp(Math.round(x), 2, pen.ctx.canvas.width - width - 2);
    pen.fade(alpha, () => {
      pen.card(left, Math.round(y), width, 13, lead ? spot.color : "#1a1333", lead ? ink : spot.color);
      pen.text(spot.name, left + 4, Math.round(y) + 3, lead ? "#1b1236" : cream);
    });
  }

  const arrival = i => 700 + i * 1650 + 1500;

  function brain(pen, step, age, time, moving) {
    const recall = step === 4;
    const wave = age - plan.start;
    const here = i => i < saved || i >= memories.length || !moving || step > 2 || (step === 2 && age > arrival(i - saved));
    const lit = i => recall && far[i] < 3 ? wave - far[i] * beat : -1;
    const [, dx, dy, dw, dh] = shape.dome;
    if (recall && wave > 0) pen.glow(ox + dx + dw / 2, oy + dy + dh * .55, dw * .55, "#7a5cff", .5 * clamp(wave / 900));
    pen.ctx.drawImage(mesh.ctx.canvas, 0, 0);

    for (const link of links) {
      if (!link.named) continue;
      const [a, b] = [link.a, link.b];
      const young = Math.max(a, b);
      if (young < saved || !here(a) || !here(b)) continue;
      const t = moving && step === 2 ? during(age, arrival(young - saved), 700) : 1;
      pen.fade(.34, () => pen.line(link.line, "#d9ccff", ...(young === b ? [1 - t, 1] : [0, t])));
    }
    for (let i = 0; moving && i < 7; i++) {
      const round = Math.floor(time / 1500 + i * .37);
      const link = links[Math.floor(hash(round * 3 + i * 17) * links.length)];
      if (!here(link.a) || !here(link.b)) continue;
      pen.fade(.8, () => pen.rect(...along(link.line, (time / 1500 + i * .37) % 1), 1, 1, "#ffffff"));
    }
    if (recall) {
      for (const link of links) {
        const [first, next] = far[link.a] <= far[link.b] ? [link.a, link.b] : [link.b, link.a];
        const t = clamp(lit(first) / (beat * (link.named ? 1 : .7)));
        if (far[next] >= 3 || lit(first) <= 0) continue;
        const flip = first === link.b;
        const color = link.named ? spots[first].color : "#b9a5ff";
        pen.fade(link.named ? 1 : .55, () => pen.line(link.line, color, flip ? 1 - t : 0, flip ? 1 : t, link.named ? 2 : 1));
        if (!moving || !link.named) continue;
        const p = t < 1 ? t : (time / 900) % 1;
        const [x, y] = along(link.line, flip ? 1 - p : p);
        pen.rect(x - 1, y - 1, 3, 3, "#ffffff");
      }
    }
    spots.forEach((spot, i) => {
      if (!here(i)) return;
      const on = lit(i);
      const pop = on > 0 ? 1 - during(on, 0, 420) : 0;
      if (spot.name) spark(pen, spot, spot.color, on > 0 ? 5 + Math.round(pop * 4) : 3, on > 0 ? .55 + pop * .45 : .18);
      else if (on > 0) pen.fade(.9, () => pen.rect(spot.x - 1, spot.y - 1, 3, 3, "#e3d8ff"));
      if (on > 0 && spot.name) pen.burst(spot.x, spot.y, on, spot.color, 9, 500);
    });
    const [name, x, y] = shape.dome;
    pen.sprite(name, ox + x, oy + y);
    if (step === 2) {
      spots.slice(saved, memories.length).forEach((spot, i) => {
        const born = age - arrival(i);
        if (moving) pen.burst(spot.x, spot.y, born, spot.color, 14, 800);
        if (born > 0 || !moving) label(pen, spot, moving ? 1 - during(born, 1300, 300) : 1, true);
      });
    }
    if (!recall) return;
    const woken = spots.map((spot, i) => i).filter(i => spots[i].name && far[i] < 2.5 && lit(i) > 0).sort((a, b) => far[a] - far[b]);
    const lead = wave > 3000 || !moving ? plan.answer : woken.filter(i => far[i] <= 1).at(-1) ?? plan.seed;
    const shown = shape === shapes.wide ? woken : woken.length ? [lead] : [];
    for (const i of shown) label(pen, spots[i], during(lit(i), 0, 200), i === plan.seed || (i === plan.answer && wave > 3000));
  }

  function mail(pen, step, age, moving) {
    const route = shape.out.map(([x, y]) => [x + ox, y + oy]);
    if (step === 2 && moving) {
      const from = shape === shapes.wide ? [9, 7, 10] : [1, 2, 4];
      from.forEach((source, i) => {
        const t = during(age, 700 + i * 1650, 1500);
        if (!t || t === 1) return;
        const spot = spots[saved + i];
        note(pen, ...follow([middle(pile[source]), ...route, [spot.x, spot.y]], ease(t)), spot.color);
      });
    }
    if (step !== 4 || !moving) return;
    if (!plan.asked) {
      const t = during(age, 900, plan.start - 900);
      const seed = spots[plan.seed];
      if (t && t < 1) note(pen, ...follow([[bx() + shape.well[2] / 2, by() - shape.row * 2.5], ...route, [seed.x, seed.y]], ease(t)), rose);
    }
    const t = during(age, plan.start + 3200, 1500);
    const answer = spots[plan.answer];
    const home = [bx() + shape.well[2] / 2, by() - shape.row * (plan.asked ? 2.5 : 3.5)];
    if (t && t < 1) note(pen, ...follow([[answer.x, answer.y], ...shape.back.map(([x, y]) => [x + ox, y + oy]), home], ease(t)), mint);
  }

  function keeper(pen, step, age, time, moving, level) {
    const [x, y] = [ox + shape.keeper[0], oy + shape.keeper[1]];
    const joy = step === 4 && age > plan.start + 4700;
    const words = [
      null,
      age > 500 && age < 4600 && `${Math.round(level * 100)}% full!`,
      age > 500 && age < 5200 && "note to self",
      age > 1300 && age < 3000 && "mind your head",
      joy ? age < plan.start + 6700 && "I know this one" : !plan.asked && age > 700 && age < 2300 && "not again",
    ][step];
    const busy = step === 2 || step === 3;
    if (step) pen.glow(x, y - 32, 58, step === 1 ? "#ff8a3c" : "#ffaf3f", .45);
    const lift = moving && (joy || (step === 1 && age < 1400)) ? Math.abs(Math.sin(time / 150)) * 5 : 0;
    robot(pen, "reviewer", x, y - lift, joy ? 3 : moving ? stance(time, busy) : 0);
    if (words) pen.bubble(words, x, y - 71);
  }

  function draw(pen, { step, age, time, moving }) {
    if (step !== 4 && plan.asked) wake();
    pen.ctx.drawImage(hall.ctx.canvas, 0, 0);
    shape.wheels.forEach(([x, y], i) => {
      const frame = Math.floor(time / 170) % 8;
      pen.sprite("gear", ox + x, oy + y, i % 2 ? 7 - frame : frame);
    });
    if (shape.floor > 250) pen.rect(ox + 116, oy + 135, 80, 5, "#5e2844");
    else pen.tile("bench", 0, oy + shape.floor, pen.ctx.canvas.width, Math.min(64, pen.ctx.canvas.height - oy - shape.floor));
    for (const route of [shape.out, shape.back]) tube(pen, route.map(([x, y]) => [x + ox, y + oy]));
    const level = fill(pen, step, age, time, moving);
    meter(pen, level, step, time, moving);
    brain(pen, step, age, time, moving);
    mail(pen, step, age, moving);
    keeper(pen, step, age, time, moving, level);
  }

  function wake(seed) {
    if (seed === undefined) plan = story;
    else {
      const near = relations.filter(pair => pair.includes(seed)).map(([a, b]) => a === seed ? b : a);
      plan = { seed, start: 500, answer: near[0], asked: true, near };
    }
    far = ripple(graph, plan.seed);
  }

  function pick(seed) {
    wake(seed);
    const names = plan.near.map(i => memories[i].name);
    const list = names.length > 1 ? `${names.slice(0, -1).join(", ")} and ${names.at(-1)}` : names[0];
    return { step: 4, note: `“${memories[seed].name}” wakes ${list}. The agent gets the closest one back.` };
  }

  return {
    title: "How an agent remembers",
    action: "Wake a memory",
    steps,
    layout,
    draw,
    plain: () => wake(),
    act() {
      const next = tour[turn++ % tour.length];
      return pick(memories.findIndex(({ name }) => name === next));
    },
    hit(x, y) {
      const found = spots.findIndex(spot => spot.name && Math.hypot(x - spot.x, y - spot.y) < 10);
      return found < 0 ? undefined : found;
    },
    pick,
  };
}
