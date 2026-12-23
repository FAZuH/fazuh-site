import { along, bend, clamp, cream, createLayer, during, ease, gold, hash, ink, robot, rose, stance, trace } from "./agent-kit.js";

const states = [
  ["Plan", "#ffcf87"],
  ["Build", "#a9b1ff"],
  ["Test", "#8ff0d0"],
  ["Review", "#7fd6ff"],
  ["Merge", "#c8f28c"],
  ["Learn", "#ffe680"],
].map(([name, color], i) => ({ name, color, icon: name.toLowerCase(), turn: (i * 60 - 150) * Math.PI / 180 }));

const steps = [
  { name: "Plan", length: 6500, end: 5200, note: "I say what I want. One agent splits the job into tickets and pins them to the board." },
  { name: "Build", length: 7000, end: 4600, note: "An agent claims a ticket, so nobody does the same job twice. Each one works in its own copy of the code." },
  { name: "Test", length: 8000, end: 2280, note: "It has to run the change, not just read it. When a test fails, the ticket goes back to Build." },
  { name: "Review", length: 7000, end: 6000, note: "Then a different agent reviews it. Nobody approves their own work." },
  { name: "Merge", length: 6000, end: 4250, note: "Only an approved change that passes every check gets merged. Its card moves to Done." },
  { name: "Learn", length: 6500, end: 4600, note: "Whatever tripped an agent up becomes a complaint. I turn those into rules for the next run." },
];
const starts = steps.map((_, i) => steps.slice(0, i).reduce((sum, { length }) => sum + length, 0));
const hop = 900;

// A ticket's stops: step, age in that step, state it leaves for.
const story = (name, color, hand, stops) => ({
  name, color, hand, stops: stops.map(([step, age, state]) => ({ at: starts[step] + age, state })),
});
const tickets = [
  story("login", "#ffb461", "builder", [[0, 1000, 0], [1, 0, 1], [2, 0, 2], [2, 3200, 1], [2, 5000, 2], [3, 0, 3], [4, 0, 4], [5, 0, 5]]),
  story("search", "#83e8cf", "mason", [[0, 1800, 0], [1, 1900, 1], [2, 1100, 2], [2, 5400, 3], [3, 2600, 4], [4, 1200, 5]]),
  story("icons", "#ff9db0", "mason", [[0, 2600, 0], [2, 2300, 1], [3, 1500, 2], [4, 900, 3], [4, 4300, 4], [5, 2600, 5]]),
];
const spare = [["docs", "#8fc1f5"], ["typo", "#c3a6ff"], ["cache", "#c8f28c"], ["fonts", "#ffd0f2"], ["logs", "#ffe680"]];
const errand = [[0, 0], [1500, 1], [4200, 2], [6200, 3], [8800, 4], [10600, 5]].map(([at, state]) => ({ at, state }));

const talk = [
  [0, 1000, 4200, "planner", "three jobs"],
  [1, 900, 2700, "builder", "mine!"],
  [1, 2900, 4800, "mason", "this one's mine"],
  [2, 2270, 4600, "builder", "oops"],
  [2, 6900, 8000, "builder", "fixed"],
  [3, 1000, 3000, "reviewer", "let me see"],
  [3, 5000, 7000, "reviewer", "looks good"],
  [4, 2900, 5400, "reviewer", "merged!"],
  [5, 2500, 5800, "planner", "never again"],
];

const shapes = {
  wide: {
    board: ["boardWide", 10, 8], center: [172, 93], reach: [126, 49], node: 15, figure: [74, 44],
    columns: [334, 22, 47], cards: [54, 36, 3], floor: 246,
    crew: [["planner", 58], ["builder", 166], ["mason", 274], ["reviewer", 382]], cat: 466, lamps: [.2, .5, .8],
  },
  tall: {
    board: ["boardTall", 1, 2], center: [94, 66], reach: [66, 44], node: 12, figure: [52, 34],
    columns: [9, 128, 43], cards: [153, 6, 3], stacked: true, floor: 250,
    crew: [["planner", 34], ["builder", 94], ["reviewer", 154]], lamps: [.2, .5, .8],
  },
};

function locate(stops, now) {
  const index = stops.findLastIndex(({ at }) => at <= now);
  if (index < 0) return null;
  const since = now - stops[index].at;
  return { state: stops[index].state, from: index ? stops[index - 1].state : null, since, t: clamp(since / hop) };
}

function column({ state, since }) {
  if (!state) return 0;
  if (state < 3) return 1;
  return state === 3 || (state === 4 && since < 2800) ? 2 : 3;
}

function disc(pen, x, y, r, color) {
  for (let v = -r; v <= r; v++) {
    const half = Math.floor(Math.sqrt(r * r + r - v * v));
    pen.rect(x - half, y + v, half * 2 + 1, 1, color);
  }
}

export function createLoop(sheets) {
  const jobs = tickets.map(ticket => ({ ...ticket }));
  let shape, nodes, routes, room, chalk, dots, drawn, ox, oy;
  let extra = [];
  let born = 0;
  let last = 0;

  function mark(line, color, strength = 1) {
    for (const [x, y] of line) {
      const grain = hash(x * 31 + y * 17);
      if (grain < .1) continue;
      dots.push([x, y, color, strength * (.4 + .5 * grain)]);
      if (grain > .5) dots.push([x + 1, y, color, strength * .3 * grain]);
    }
  }

  function arrow(line, color, strength) {
    const [x, y] = line.at(-1);
    const [u, v] = line.at(-7);
    const turn = Math.atan2(y - v, x - u);
    for (const side of [-2.5, 2.5]) {
      mark(trace(t => [x + t * 6 * Math.cos(turn + side), y + t * 6 * Math.sin(turn + side)], 12), color, strength);
    }
  }

  function clear(line, from, to) {
    const away = shape.node + 4;
    return line.filter(([x, y]) => [from, to].every(node => Math.hypot(x - node.x, y - node.y) > away));
  }

  function layout(name, width, height, left, top) {
    shape = shapes[name];
    [ox, oy] = [left, top];
    const at = ([x, y]) => [x + ox, y + oy];
    const [cx, cy] = at(shape.center);
    const [rx, ry] = shape.reach;
    nodes = states.map(state => ({ ...state, x: Math.round(cx + rx * Math.cos(state.turn)), y: Math.round(cy + ry * Math.sin(state.turn)) }));
    const arc = i => trace(t => {
      const turn = states[i].turn + t * Math.PI / 3;
      return [cx + rx * Math.cos(turn), cy + ry * Math.sin(turn)];
    });
    routes = nodes.map((_, i) => arc(i));
    routes.back = [2, 3].map(i => bend([nodes[i].x, nodes[i].y], [cx + rx * .56, cy - ry * (i === 2 ? .2 : .1)], [nodes[1].x, nodes[1].y]));

    dots = [];
    drawn = 0;
    routes.slice(0, 6).forEach((line, i) => {
      const open = clear(line, nodes[i], nodes[(i + 1) % 6]);
      mark(open, "#e8f5ee");
      arrow(open, "#e8f5ee");
    });
    for (const node of nodes) mark(trace(t => [node.x + shape.node * Math.cos(t * 6.29), node.y + shape.node * Math.sin(t * 6.29)]), "#f4fff8");
    routes.back.forEach((line, i) => {
      const open = clear(line, nodes[i + 2], nodes[1]);
      mark(open.filter((_, n) => n % 6 < 3), rose, .9);
      arrow(open, rose, .9);
    });
    const [fw, fh] = shape.figure;
    const [fx, fy] = [cx - fw / 2, cy - fh / 2];
    for (const [a, b] of [[[0, 0], [fw, 0]], [[fw, 0], [fw, fh]], [[fw, fh], [0, fh]], [[0, fh], [0, 0]]]) {
      mark(trace(t => [fx + a[0] + (b[0] - a[0]) * t, fy + a[1] + (b[1] - a[1]) * t], 90), "#a9cfc4", .8);
    }
    const [kx, ky, kw] = shape.columns;
    const tall = name === "tall" ? 48 : 128;
    for (let i = name === "tall" ? 1 : 0; i < 4; i++) {
      mark(trace(t => [ox + kx + i * kw - 3, oy + ky - 2 + t * tall], tall), "#a9cfc4", .6);
    }

    chalk = createLayer(width, height, sheets);
    room = createLayer(width, height, sheets);
    room.tile("wall", 0, 0, width, height);
    const floor = oy + shape.floor;
    const [board, bx, by] = shape.board;
    const wide = name === "wide" ? 520 : 186;
    room.fade(.45, () => room.rect(ox + bx - 4, oy + by + 5, wide + 10, 180, "#0c0718"));
    room.sprite(board, ox + bx, oy + by);
    room.tile("bench", 0, floor, width, Math.min(64, height - floor));
    room.rect(0, floor + 64, width, height, "#1a1228");
    for (const spot of shape.lamps) {
      const x = Math.round(ox + bx + wide * spot);
      room.rect(x, 0, 1, oy + by, "#703249");
      room.sprite("lamp", x - 17, oy + by - 14);
      room.glow(x, oy + by + 10, 70, "#ff9a3c", .35);
      room.glow(x, oy + by + 4, 22, "#ffe2a0", .6);
    }
    const shade = room.ctx.createRadialGradient(width / 2, height * .45, height * .4, width / 2, height * .5, Math.max(width, height) * .62);
    shade.addColorStop(0, "#0b071800");
    shade.addColorStop(1, "#0b0718b8");
    room.ctx.fillStyle = shade;
    room.ctx.fillRect(0, 0, width, height);
  }

  function sketch(count) {
    for (; drawn < Math.min(count, dots.length); drawn++) {
      const [x, y, color, alpha] = dots[drawn];
      chalk.ctx.globalAlpha = alpha;
      chalk.rect(x, y, 1, 1, color);
    }
  }

  const bar = (pen, x, y, width, color) => width > 0 && pen.rect(x, y, Math.round(width), 2, color);

  const figures = [
    function plan(pen, x, y, w, h, age) {
      tickets.forEach(({ color }, i) => {
        const t = during(age, 700 + i * 800, 600);
        const v = y + 6 + i * Math.floor((h - 8) / 3);
        if (!t) return;
        pen.rect(x + 6, v, 7, 7, color);
        pen.rect(x + 7, v + 1, 5, 5, "#17323a");
        if (t === 1) pen.rect(x + 8, v + 2, 3, 3, color);
        bar(pen, x + 17, v + 1, t * (w - 26 - i * 7), color);
        bar(pen, x + 17, v + 5, t * (w - 38), "#ffffff50");
      });
    },
    function build(pen, x, y, w, h, age, time) {
      const rows = Math.floor((h - 8) / 6);
      const typed = Math.min(rows + .99, Math.max(0, age - 900) / 520);
      for (let i = 0; i <= typed; i++) {
        const indent = [0, 5, 10, 10, 5, 0][i % 6];
        const full = (w - 18 - indent) * (.45 + .55 * hash(i + 3));
        const width = full * clamp(typed - i);
        bar(pen, x + 6 + indent, y + 6 + i * 6, width, ["#ff9db0", "#a9b1ff", "#ffcf87", "#8ff0d0"][i % 4]);
        if (i === Math.floor(typed) && time % 700 < 420) pen.rect(x + 8 + indent + width, y + 4 + i * 6, 3, 5, cream);
      }
    },
    function test(pen, x, y, w, h, age) {
      const again = age > 5000;
      const passed = again ? (age - 5900) / 130 : Math.min(7, (age - 1000) / 180);
      const step = Math.floor((w - 12) / 5);
      for (let i = 0; i < 10; i++) {
        const [u, v] = [x + 8 + i % 5 * step, y + (h > 40 ? 10 : 6) + Math.floor(i / 5) * (h > 40 ? 15 : 13)];
        const bad = !again && i === 6 && passed >= 6.9;
        pen.rect(u, v, 7, 7, bad ? rose : i < passed ? "#8ff0a8" : "#ffffff30");
        if (bad) pen.rect(u + 1, v + 3, 5, 1, "#5a1428");
        else if (i < passed) pen.rect(u + 1, v + 1, 3, 2, "#eafff0");
      }
      if (!again && passed >= 6.9 && age % 500 < 330) pen.icon("cross", x + w / 2 - 6, y + h / 2 - 7, rose);
    },
    function review(pen, x, y, w, h, age) {
      const rows = Math.floor((h - 8) / 7);
      const t = during(age, 1000, 3600);
      for (let i = 0; i < rows; i++) {
        const added = i % 3 !== 1;
        pen.rect(x + 5, y + 6 + i * 7, 3, 3, added ? "#8ff0a8" : rose);
        bar(pen, x + 11, y + 6 + i * 7, (w - 32) * (.5 + .5 * hash(i + 20)), added ? "#8ff0a8" : "#ff7f8f90");
        if (t * rows > i + .8) pen.rect(x + w - 11, y + 5 + i * 7, 4, 4, cream);
      }
      if (t < 1) pen.icon("review", x + 12 + (w - 36) * Math.abs(Math.sin(t * 9)), y + 2 + t * (h - 14), cream);
      else pen.icon("check", x + w / 2 - 2, y + h / 2 - 7, "#d8ffb0");
    },
    function merge(pen, x, y, w, h, age) {
      const [low, high] = [y + h - 11, y + 11];
      const t = during(age, 900, 1700);
      const main = trace(t => [x + 6 + t * (w - 12), low], w);
      const side = bend([x + 16, low], [x + 20, high], [x + w / 2, high]).concat(bend([x + w / 2, high], [x + w - 20, high], [x + w - 16, low]));
      pen.line(main, "#e8f5ee", 0, 1, 2);
      pen.line(side, gold, 0, t, 2);
      if (t < 1) pen.rect(...along(side, t).map(n => n - 2), 5, 5, cream);
      else {
        disc(pen, x + w - 16, low, 4, "#c8f28c");
        pen.glow(x + w - 16, low, 24, "#c8f28c", .7 - during(age, 2600, 900) * .4);
        pen.burst(x + w - 16, low, age - 2600, "#c8f28c", 16, 900);
      }
    },
    function learn(pen, x, y, w, h, age) {
      pen.text("rules", x + 6, y + 4, "#a9cfc4");
      const rows = h > 40 ? 3 : 1;
      for (let i = 0; i < rows; i++) bar(pen, x + 6, y + 16 + i * 6, (w - 16) * (.6 + .4 * hash(i + 40)), "#ffffff60");
      const t = during(age, 1700, 700);
      const v = y + 16 + rows * 6;
      if (t) pen.glow(x + w / 2, v, 26, gold, .6 * t);
      bar(pen, x + 6, v, t * (w - 14), "#ffe680");
      pen.burst(x + w - 10, v, age - 2400, gold, 10);
    },
  ];

  function visible(now) {
    return [...jobs, ...extra].map((ticket, i) => {
      const place = locate(ticket.stops, ticket.born === undefined ? now : last - ticket.born);
      return place && { ticket, place, i };
    }).filter(Boolean);
  }

  function tokens(pen, seen, time) {
    seen.forEach(({ ticket, place: { state, from, t, since }, i }) => {
      if (state === 5 && since > 2600 && i) return;
      const turn = [-.9, 2.5, .8, -2.4, 1.6, 3.6][i % 6];
      const away = shape.node + (i ? 2 : 4);
      let [x, y] = [nodes[state].x, nodes[state].y];
      if (from !== null && t < 1) {
        const back = from > state;
        const line = back ? routes.back[from - 2] : routes[from];
        const p = ease(t);
        [x, y] = along(line, p);
        pen.fade(.9, () => pen.line(line, back ? rose : ticket.color, Math.max(0, p - .4), p, 3));
      }
      x += away * Math.cos(turn);
      y += away * Math.sin(turn) + Math.sin(time / 380 + i * 2) * 1.5;
      if (from === null) y -= 14 * (1 - ease(t));
      pen.fade(from === null ? t * 2 : 1, () => {
        if (i) {
          pen.card(Math.round(x) - 4, Math.round(y) - 5, 8, 9, ticket.color);
          pen.rect(x - 2, y - 2, 4, 1, "#3b183080");
        } else {
          pen.glow(x, y, 20, gold, .8);
          pen.sprite("ticket", x - 5, y - 6);
        }
      });
    });
  }

  function cards(pen, seen, moving, dt) {
    const [kx, , kw] = shape.columns;
    const [top, gap, rows] = shape.cards;
    const counts = [0, 0, 0, 0];
    const totals = [0, 0, 0, 0];
    for (const { place } of seen) totals[column(place)]++;
    const pull = moving ? 1 - Math.exp(-dt / 95) : 1;
    for (const { ticket, place, i } of shape.stacked ? seen.toReversed() : seen) {
      const slot = column(place);
      const row = counts[slot]++;
      const space = totals[slot] > rows ? gap * (rows - 1) / (totals[slot] - 1) : gap;
      const goal = [ox + kx + slot * kw - 1, oy + top + (shape.stacked ? row - totals[slot] + 1 : row) * space];
      if (!ticket.spot) ticket.spot = [goal[0], goal[1] - (moving ? 22 : 0)];
      const [dx, dy] = [goal[0] - ticket.spot[0], goal[1] - ticket.spot[1]];
      ticket.spot = [ticket.spot[0] + dx * pull, ticket.spot[1] + dy * pull];
      const x = Math.round(ticket.spot[0]);
      const y = Math.round(ticket.spot[1] - (moving ? Math.min(9, Math.abs(dx) / 3) : 0));
      const hand = place.state === 0 ? null : slot === 1 ? ticket.hand : slot === 2 ? "reviewer" : null;
      if (hand && (!shape.stacked || !row)) pen.sprite(`${hand}Mini`, x + 8, y - 17, place.since > 500 && place.since < 1500 ? 3 : 0, 20);
      pen.rect(x + 2, y + 2, 41, 17, "#0c1a2080");
      pen.card(x, y, 42, 18, slot === 3 ? "#e3efc4" : "#fff0c9");
      pen.rect(x + 1, y + 1, 40, 3, ticket.color);
      pen.text(ticket.name, x + 3, y + 7, "#3b1830");
      if (slot === 3) pen.icon("check", x + 30, y - 5, "#a6e36a");
      else pen.rect(x + 20, y - 1, 3, 3, i ? "#d9343f" : gold);
    }
    for (const ticket of [...jobs, ...extra]) if (!seen.some(item => item.ticket === ticket)) ticket.spot = null;
  }

  function crew(pen, step, age, time, moving, seen) {
    const floor = oy + shape.floor;
    const working = hand => seen.some(({ ticket, place }) => ticket.hand === hand && (place.state === 1 || place.state === 2));
    const busy = {
      planner: step === 0 || step === 5,
      builder: working("builder"),
      mason: working("mason"),
      reviewer: seen.some(({ place }) => column(place) === 2),
    };
    const cheer = step === 4 && age > 2800 && age < 5200;
    shape.crew.forEach(([role, x], i) => {
      const joy = cheer || (step === 3 && role === "reviewer" && age > 5000);
      const lift = joy && moving ? Math.abs(Math.sin(time / 150 + i)) * 6 : 0;
      if (busy[role] || joy) pen.glow(ox + x, floor - 26, 64, "#ffaf3f", .5);
      robot(pen, role, ox + x, floor + 4 - lift, joy ? 3 : moving ? stance(time, busy[role], i) : 0);
      if (busy[role] && moving && (role === "builder" || role === "mason")) {
        for (let n = 0; n < 5; n++) {
          const t = (time / 460 + n * .2 + i * .5) % 1;
          pen.fade(1 - t, () => pen.rect(ox + x + 27 + (n - 2) * 7 * t, floor - 56 - 12 * t + 26 * t * t, 1, 1, n % 2 ? cream : gold));
        }
      }
    });
    if (shape.cat) pen.part(412 + (moving ? [0, 1, 2, 1][Math.floor(time / 420) % 4] % 2 : 0) * 56, 230, 56, 56, ox + shape.cat, floor - 31);
    for (const [at, from, to, role, words] of talk) {
      const speaker = shape.crew.find(([name]) => name === role);
      if (speaker && at === step && age >= from && age < to) pen.bubble(words, ox + speaker[1], floor + (shape.stacked ? 6 : -72), shape.stacked);
    }
  }

  function draw(pen, { step, age, time, dt, moving }) {
    const now = starts[step] + age;
    last = moving ? time : Infinity;
    extra = extra.filter(({ born }) => time - born < 16000 || !moving);
    const seen = visible(now);
    pen.ctx.drawImage(room.ctx.canvas, 0, 0);
    sketch(moving ? dots.length * ease(during(time, 150, 1700)) : dots.length);
    pen.ctx.drawImage(chalk.ctx.canvas, 0, 0);

    const lit = moving ? during(time, 900, 700) : 1;
    pen.fade(lit, () => {
      const [cx, cy] = [shape.center[0] + ox, shape.center[1] + oy];
      const [fw, fh] = shape.figure;
      pen.glow(cx, cy, fw * .7, states[step].color, .22);
      figures[step](pen, Math.round(cx - fw / 2), Math.round(cy - fh / 2), fw, fh, age, time);
      nodes.forEach((node, i) => {
        const on = i === step && age > hop * .8;
        const beat = moving ? (time / 1400) % 1 : .3;
        if (on) {
          pen.glow(node.x, node.y, 34, node.color, .5);
          pen.fade(.7 * (1 - beat), () => disc(pen, node.x, node.y, shape.node + Math.round(beat * 7), node.color));
          disc(pen, node.x, node.y, shape.node, ink);
          disc(pen, node.x, node.y, shape.node - 1, node.color);
        }
        pen.icon(node.icon, node.x - 6, node.y - 5, on ? "#1b1730" : i < step ? node.color : "#c3dcd3");
        const above = [0, 2, 4].includes(i);
        pen.text(node.name, node.x + 1, above ? node.y - shape.node - 11 : node.y + shape.node + 3, on ? node.color : "#d9ece4", .5);
      });
      const [kx, ky, kw] = shape.columns;
      ["To do", "Doing", "Review", "Done"].forEach((name, i) => pen.text(name, ox + kx + i * kw + (name.length < 5 ? 8 : name.length < 6 ? 5 : 2), oy + ky, "#d9ece4"));
    });
    if (lit === 1) {
      cards(pen, seen, moving, dt);
      tokens(pen, seen, time);
    }
    crew(pen, step, age, time, moving, seen);
    for (let i = 0; moving && i < 26; i++) {
      const x = (hash(i) * pen.ctx.canvas.width + 8 * Math.sin(time / 1900 + i)) | 0;
      const y = (hash(i + 50) * 200 + time / 160) % 200 | 0;
      pen.rect(x, y, 1, 1, "#ffe39e55");
    }
  }

  return {
    title: "How a change gets made",
    action: "Add a ticket",
    steps,
    layout,
    draw,
    act() {
      const [name, color] = spare[born % spare.length];
      extra.push({ name, color, hand: born % 2 ? "builder" : "mason", stops: errand, born: last === Infinity ? 0 : last });
      if (extra.length > 5) extra.shift();
      born++;
      return { keep: true };
    },
    hit(x, y) {
      const found = nodes.findIndex(node => Math.hypot(x - node.x, y - node.y) < shape.node + 7);
      return found < 0 ? undefined : found;
    },
    pick: step => ({ step }),
  };
}
