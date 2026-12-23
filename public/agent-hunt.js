import { along, bend, clamp, cream, createLayer, during, ease, gold, hash, ink, mint, rose, trace } from "./agent-kit.js";

const steps = [
  { name: "Scout", length: 7500, end: 6000, note: "A scout reads the rules of the program and maps the code it may touch. The rest stays locked." },
  { name: "Hunt", length: 10500, end: 9400, note: "The hunter follows the input from function to function and checks each one." },
  { name: "Prove", length: 9200, end: 8800, note: "Another agent starts fresh and triggers the bug three times. Then it sends a harmless input, and nothing may happen." },
  { name: "Critic", length: 8200, end: 7000, note: "A critic tries to talk the finding down. Is it in scope, is it new, does it hurt anyone?" },
  { name: "Report", length: 8000, end: 5500, note: "What survives becomes a short report. I read it and submit it myself." },
];

const phosphor = "#6ff0b4";
const tau = Math.PI * 2;
const spin = 3600;
const jump = 420;

// Where each function sits (how deep, which lane) and the textbook bug that can hide in it.
const functions = {
  pay: { at: [0, 0], locked: true },
  app: {
    at: [0, 1], lines: ["who = req.user", "log(req.password)", "go(req.path)"], bad: 1,
    kind: "leaky log", flaw: "it writes passwords to the log", input: "a normal sign-in", safe: "no password", harm: "leaks passwords",
  },
  login: {
    at: [1, 0], lines: ["if u.pass != pass:", "  warn(\"wrong\")", "welcome(u)"], bad: 1,
    kind: "open door", flaw: "a wrong password only gets a warning", input: "wrong password", safe: "right password", harm: "opens any account",
  },
  upload: {
    at: [1, 1], lines: ["name = file.name", "path = dir + name", "save(path, file)"], bad: 1,
    kind: "path escape", flaw: "a file name like ../ walks out of the folder", input: "../../keys", safe: "cat.png", harm: "overwrites any file",
  },
  search: {
    at: [1, 2], lines: ["key = words", "if key in cache:", "  return cache[key]"], bad: 0,
    kind: "shared cache", flaw: "it mixes up two people's searches", input: "as someone else", safe: "as myself", harm: "shows your searches",
  },
  check: {
    at: [2, 0], lines: ["doc = load(id)", "if signed_in:", "  return doc"], bad: 1,
    kind: "no owner check", flaw: "it never asks whose file it is", input: "someone's doc", safe: "my own doc", harm: "opens your files",
  },
  parse: {
    at: [2, 1], lines: ["n = read_length()", "head = take(n)", "return head"], bad: 1,
    kind: "trusted length", flaw: "it believes any length it is told", input: "length 99999", safe: "length 12", harm: "leaks memory",
  },
  query: {
    at: [2, 2], lines: ["q = \"name = \" + words", "rows = db.run(q)", "return rows"], bad: 0,
    kind: "SQL injection", flaw: "what you type becomes part of the query", input: "' or 1=1", safe: "cats", harm: "reads the database",
  },
  token: {
    at: [3, 0], lines: ["t = time_now()", "save(user, t)", "send(user, t)"], bad: 0,
    kind: "guessable code", flaw: "the reset code is just the time", input: "guess 12:00:01", safe: "guess 000000", harm: "steals accounts",
  },
  resize: {
    at: [3, 1], lines: ["size = w * h * 4", "mem = alloc(size)", "copy(image, mem)"], bad: 0,
    kind: "size overflow", flaw: "a huge picture makes the size zero", input: "65536 x 65536", safe: "64 x 64", harm: "crashes the server",
  },
  render: {
    at: [3, 2], lines: ["b = \"<b>\" + name", "page.write(b)", "return page"], bad: 0,
    kind: "script injection", flaw: "a name can carry a script", input: "<script>", safe: "Ana", harm: "runs code as you",
  },
};
const names = Object.keys(functions);
const wires = [
  ["app", "login"], ["app", "upload"], ["app", "search"], ["app", "pay"], ["login", "check"], ["upload", "check"],
  ["upload", "parse"], ["search", "query"], ["check", "token"], ["parse", "resize"], ["parse", "render"], ["query", "render"],
];
const hideouts = ["upload", "query", "token", "app", "render", "check", "login", "parse", "search", "resize"];
const crew = ["scout", "hunter", "prover", "critic"];

const shapes = {
  wide: {
    across: [40, 138, 236, 334], down: [56, 138, 220], box: [66, 34], hop: 24, sink: 0, slot: 13, center: [187, 138],
    rings: [52, 104, 156, 208], lens: [384, 14, 150, 104], file: [384, 124, 150, 122], page: [384, 50, 150, 196], cat: [470, 50],
    flight: [[440, 120], [250, 210], [-70, -70]],
  },
  tall: {
    across: [33, 94, 155], down: [36, 78, 120, 162], box: [56, 22], hop: 12, sink: 12, slot: 9, center: [94, 98],
    rings: [36, 72, 108], lens: [2, 179, 184, 83], page: [2, 179, 128, 83], cat: [132, 246],
    flight: [[64, 200], [40, 90], [230, -30]],
  },
};

// The shortest way from app to the bug, with one wrong turn on the way there.
function chart(bug, from) {
  const way = [bug];
  while (way[0] !== "app") way.unshift(wires.find(([, to]) => to === way[0])[0]);
  const aside = i => wires.filter(([a, b]) => a === way[i] && !way.includes(b) && !functions[b].locked).at(-1)?.[1];
  const fork = [1, 0].find(i => i <= Math.max(0, way.length - 2) && aside(i));
  const walk = [...way.slice(0, fork + 1), aside(fork), ...way.slice(fork)];
  let clock = from ? 1400 : 500;
  const stops = walk.map((name, i) => {
    const wrong = i === fork + 1;
    const back = i === fork + 2 && name !== bug;
    const stop = { name, wrong, at: clock + jump, stay: wrong ? 1000 : back ? 80 : 700 };
    clock = stop.at + stop.stay;
    return stop;
  });
  return { bug, from, way, stops, found: stops.at(-1).at + 800, beside: way.at(-2) ?? "upload" };
}

function wrap(words, most) {
  return words.split(" ").reduce((lines, word) => {
    if (`${lines.at(-1)} ${word}`.length > most) lines.push(word);
    else lines.push(`${lines.pop()} ${word}`.trim());
    return lines;
  }, [""]);
}

const shots = [1500, 3200, 4900, 6700];
const flight = 800;
const doubts = [["in scope?", "it is in scope"], ["is it new?", "nobody reported it"], ["so what?"]].map((words, i) => [1500 + i * 1650, ...words]);

export function createHunt(sheets) {
  let shape, nodes, lines, trail, tube, map, scan, center, reach, ox, oy;
  let plan = chart("resize");
  let next = 0;

  const wide = () => shape === shapes.wide;
  const place = ([x, y, ...size]) => [x + ox, y + oy, ...size];
  const angle = time => time / spin * tau;
  const bearing = ({ x, y }) => Math.atan2(y - center[1], x - center[0]);
  const since = (node, time) => ((angle(time) - bearing(node)) % tau + tau) % tau / tau * spin;

  // The age at which the radar first sweeps over a node.
  function spotted(name, start) {
    if (name === "app") return 0;
    return 600 + spin - since(nodes[name], start + 600);
  }

  function wire(a, b) {
    const [w, h] = shape.box;
    const level = wide() === (a.deep !== b.deep);
    const side = Math.sign(level ? b.x - a.x : b.y - a.y);
    const [x, y] = level ? [a.x + side * w / 2, a.y] : [a.x, a.y + side * h / 2];
    const [u, v] = level ? [b.x - side * w / 2, b.y] : [b.x, b.y - side * h / 2];
    return trace(t => level ? [x + (u - x) * t, y + (v - y) * ease(t)] : [x + (u - x) * ease(t), y + (v - y) * t]);
  }

  // One unbroken line from app to the bug, straight through the boxes on the way.
  function settle() {
    const { way, bug } = plan;
    const home = nodes[bug];
    trail = way.slice(1).flatMap((name, i) => {
      const line = lines[wires.findIndex(([a, b]) => a === way[i] && b === name)];
      const end = nodes[way[i]];
      const gate = line[0];
      return [...trace(t => [end.x + (gate[0] - end.x) * t, end.y + (gate[1] - end.y) * t], 60), ...line, ...trace(t => {
        const [x, y] = line.at(-1);
        return [x + (nodes[name].x - x) * t, y + (nodes[name].y - y) * t];
      }, 60)];
    });
    if (!trail.length) trail = bend([home.x - 10, home.top - 16], [home.x + 4, home.top - 44], [home.x + 17, home.top - 8]);
  }

  function layout(name, width, height, left, top) {
    shape = shapes[name];
    [ox, oy] = [left, top];
    center = place(shape.center);
    reach = Math.hypot(Math.max(center[0], width - center[0]), Math.max(center[1], height - center[1]));
    const { across, down, box: [, h] } = shape;
    nodes = {};
    for (const [name, [deep, lane]] of [...names.map(name => [name, functions[name].at]), ["camp", [0, 2]]]) {
      const [x, y] = place(wide() ? [across[deep], down[lane]] : [across[lane], down[deep]]);
      nodes[name] = { x, y, deep, top: y - h / 2 };
    }
    lines = wires.map(([a, b]) => wire(nodes[a], nodes[b]));
    settle();

    tube = createLayer(width, height, sheets);
    tube.rect(0, 0, width, height, "#04150f");
    const [cx, cy] = center;
    tube.glow(cx, cy, reach, "#0f6b4c", .75);
    for (let x = cx % 16; x < width; x += 16) tube.fade(.5, () => tube.rect(x, 0, 1, height, "#0c3a2b"));
    for (let y = cy % 16; y < height; y += 16) tube.fade(.5, () => tube.rect(0, y, width, 1, "#0c3a2b"));
    tube.fade(.5, () => {
      tube.rect(cx, 0, 1, height, "#1c7a58");
      tube.rect(0, cy, width, 1, "#1c7a58");
      for (const r of shape.rings) circle(tube, cx, cy, r, "#1f8a64");
      for (let i = 0; i < 72; i++) {
        const r = shape.rings.at(-1);
        const size = i % 6 ? 3 : 7;
        tube.line(trace(t => [cx + (r - size * t) * Math.cos(i / 72 * tau), cy + (r - size * t) * Math.sin(i / 72 * tau)], 8), "#2fae80");
      }
    });

    map = createLayer(width, height, sheets);
    wires.forEach(([, to], i) => map.line(functions[to].locked ? lines[i].filter((_, n) => n % 6 < 3) : lines[i], functions[to].locked ? "#80566a" : "#2c9c74"));

    scan = createLayer(width, height, sheets);
    for (let y = 0; y < height; y += 3) scan.rect(0, y, width, 1, "#00100a30");
    const shade = scan.ctx.createRadialGradient(width / 2, height / 2, Math.min(width, height) * .5, width / 2, height / 2, Math.hypot(width, height) * .56);
    shade.addColorStop(0, "#000b0700");
    shade.addColorStop(1, "#000b0788");
    scan.ctx.fillStyle = shade;
    scan.ctx.fillRect(0, 0, width, height);
  }

  function circle(pen, x, y, r, color) {
    const count = Math.max(8, Math.round(r * 6));
    for (let i = 0; i < count; i++) pen.rect(x + r * Math.cos(i / count * tau), y + r * Math.sin(i / count * tau), 1, 1, color);
  }

  function radar(pen, time) {
    const { ctx } = pen;
    const [x, y] = center;
    const turn = angle(time);
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    ctx.fillStyle = "#35d795";
    for (let i = 0; i < 18; i++) {
      ctx.globalAlpha = .17 * (1 - i / 18);
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.arc(x, y, reach, turn - (i + 1) * .05, turn - i * .05 + .004);
      ctx.fill();
    }
    ctx.globalAlpha = .5;
    for (let r = 0; r < reach; r++) pen.rect(x + r * Math.cos(turn), y + r * Math.sin(turn), 1, 1, "#7dffc8");
    ctx.restore();
  }

  function web(pen, { step, age, time, moving }, seen) {
    if (step || !moving) pen.ctx.drawImage(map.ctx.canvas, 0, 0);
    else {
      wires.forEach(([a, b], i) => {
        const locked = functions[b].locked;
        const t = during(age, Math.max(seen[a], seen[b]), 420);
        pen.line(locked ? lines[i].filter((_, n) => n % 6 < 3) : lines[i], locked ? "#80566a" : "#2c9c74", 0, t);
      });
    }
    for (let i = 0; moving && i < 6; i++) {
      const lap = time / 1300 + i * .41;
      const n = Math.floor(hash(Math.floor(lap) * 5 + i * 13) * wires.length);
      const [a, b] = wires[n];
      if (functions[b].locked || (!step && age < Math.max(seen[a], seen[b]) + 420)) continue;
      const [x, y] = along(lines[n], lap % 1);
      pen.rect(x - 1, y - 1, 2, 2, "#c8ffe6");
    }
  }

  // The hunter pays out a gold thread and winds it back in after a wrong turn.
  function thread(pen, { step, age, time, moving }) {
    if (!step) return;
    const spun = new Map();
    if (step > 1) plan.way.slice(1).forEach((name, i) => spun.set(wires.findIndex(([a, b]) => a === plan.way[i] && b === name), 1));
    else {
      plan.stops.slice(1).forEach(({ name, at }, i) => {
        const from = plan.stops[i].name;
        const t = during(age, at - jump, jump);
        const out = wires.findIndex(([a, b]) => a === from && b === name);
        if (out >= 0) spun.set(out, t);
        else if (t) spun.set(wires.findIndex(([a, b]) => a === name && b === from), 1 - t);
      });
    }
    for (const [n, t] of spun) {
      if (!t) continue;
      pen.line(lines[n], "#7a4a1c", 0, t, 3);
      pen.line(lines[n], gold, 0, t);
      if (moving) {
        const p = (time / 900 + n * .3) % 1;
        if (p < t) pen.rect(...along(lines[n], p).map(v => v - 1), 3, 3, cream);
      }
    }
  }

  const caught = (step, age) => step > 1 || (step === 1 && age >= plan.found);

  function block(pen, name, { step, age, time, moving }, hot, shake) {
    const node = nodes[name];
    const [w, h] = shape.box;
    const { locked } = functions[name];
    const bad = name === plan.bug && caught(step, age);
    const shine = moving ? clamp(1 - since(node, time) / 1500) : .3;
    const color = bad ? rose : locked ? "#c08a98" : phosphor;
    const [x, y] = [Math.round(node.x - w / 2 + shake), Math.round(node.top)];
    pen.glow(node.x, node.y, w * .85, color, (hot || bad ? .5 : .1) + shine * .28);
    pen.rect(x + 2, y + 3, w, h, "#010d0a90");
    pen.card(x, y, w, h, bad ? "#4a1430" : locked ? "#251b2b" : hot ? "#155a45" : "#0b3329", bad ? rose : locked ? "#80566a" : hot ? "#e2fff0" : shine > .5 ? "#7df5c0" : "#39a87d");
    pen.rect(x + 1, y + 1, w - 2, 1, bad ? "#ff9aa5" : locked ? "#4a3546" : "#2f8f6b");
    pen.rect(x + 1, y + h - 4, w - 2, 3, bad ? "#2c0a1e" : locked ? "#170f1c" : "#07211a");
    const label = `${name}()`;
    const roomy = wide();
    if (locked) {
      pen.icon("lock", roomy ? node.x - 6 : x + 6, roomy ? y + 15 : y + 4, "#e0a9b6");
      pen.text(label, roomy ? node.x + 1 : x + 21, y + (roomy ? 4 : 5), "#d6a3b0", roomy ? .5 : 0);
      return;
    }
    pen.text(label, node.x + 1 + shake, y + (roomy ? 5 : 3), bad ? "#ffe3e6" : hot ? "#ffffff" : "#c9ffe6", .5);
    for (let i = 0; i < (roomy ? 2 : 1); i++) {
      const tint = bad ? "#b8405e" : hot ? "#6ff0b4" : "#2f8f6b";
      pen.rect(x + 7 + i * 4, y + (roomy ? 19 : 14) + i * 5, Math.round((w * .55) * (.35 + .65 * hash(node.x + i * 3))), 2, tint);
    }
  }

  function critter(pen, x, y, frame, turn = 0) {
    pen.ctx.save();
    pen.ctx.translate(Math.round(x), Math.round(y));
    pen.ctx.rotate(turn * Math.PI / 2);
    pen.sprite("bug", -12, -10, frame);
    pen.ctx.restore();
  }

  // The bug scurries under the boxes until it is inside its new home.
  function scurry(pen, { step, age, time, moving }) {
    if (!moving) return;
    const home = nodes[plan.bug];
    const den = [home.x + 8, home.y + 4];
    const start = step === 0 ? [home.x + 8, pen.ctx.canvas.height + 14] : [nodes[plan.from]?.x + 8, nodes[plan.from]?.y];
    const t = step === 0 ? during(age, 4500, 1100) : plan.from && step === 1 ? during(age, 100, 1000) : 0;
    if (!t || t === 1) return;
    const [dx, dy] = [den[0] - start[0], den[1] - start[1]];
    const turn = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 1 : 3) : dy > 0 ? 2 : 0;
    const sway = Math.sin(t * 16) * 3;
    critter(pen, start[0] + dx * t + (turn % 2 ? 0 : sway), start[1] + dy * t + (turn % 2 ? sway : 0), Math.floor(time / 70) % 2, turn);
  }

  // Eyes in the dark until the hunter gets there, then a jar over the bug.
  function culprit(pen, { step, age, time, moving }, kick) {
    const node = nodes[plan.bug];
    const [w] = shape.box;
    if (!caught(step, age)) {
      if (moving && (step ? plan.from && age < 1100 : age < 5600)) return;
      const [x, y] = [Math.round(node.x + w / 2 - 19), Math.round(node.y + (wide() ? 4 : 0))];
      const twitch = moving ? Math.round(Math.sin(time / 130)) : 0;
      pen.rect(x + 3, node.top - 3, 1, 3, ink);
      pen.rect(x + 11, node.top - 3, 1, 3, ink);
      pen.rect(x + 2 + twitch, node.top - 5, 2, 2, "#ffb3a8");
      pen.rect(x + 11 + twitch, node.top - 5, 2, 2, "#ffb3a8");
      pen.card(x, y, 15, 7, ink, "#5a1230");
      if (moving && time % 2700 < 150) return;
      for (const u of [3, 9]) {
        pen.rect(x + u, y + 2, 3, 3, "#ffe680");
        pen.rect(x + u + 1 + twitch, y + 3, 1, 1, ink);
      }
      return;
    }
    const [x, y] = [node.x + 18, node.top - 9];
    const late = step === 1 ? age - plan.found : 9999;
    const out = during(late, 0, 340);
    const drop = during(late, 520, 220);
    const awake = step === 1 || step === 3 || kick > 0;
    const frame = out < 1 || kick > .5 ? 2 : awake ? (moving ? Math.floor(time / 170) % 2 : 0) : 3;
    const [bx, by] = [node.x + (x - node.x) * out, node.y + (y - node.y) * out - 22 * Math.sin(out * Math.PI) - Math.max(0, kick) * 3];
    critter(pen, bx, by, frame);
    if (drop) pen.sprite("jar", x - 13, node.top - 24 - 46 * (1 - drop * drop));
    pen.burst(x, node.top, late - 740, cream, 12, 500);
  }

  function waves(pen, x, y, age, color) {
    for (let i = 0; i < 3; i++) {
      const t = during(age, i * 170, 900);
      if (t && t < 1) pen.fade(.9 * (1 - t), () => circle(pen, x, y, 14 + t * 90, color));
    }
  }

  function foothold(name, role) {
    const { x, top } = nodes[name];
    return [name === "camp" ? x + (crew.indexOf(role) - 1.5) * shape.slot : x - 10, top];
  }

  const scripts = [
    () => ({ scout: [[0, "camp"], [300, "app"], [4100, "pay"], [6700, "app"]] }),
    () => ({ scout: [[0, "app"], [0, "camp"]], hunter: [[0, "camp"], ...plan.stops.map(({ name, at }) => [at - jump, name])] }),
    () => ({ hunter: [[0, plan.bug], [0, "camp"]], prover: [[0, "camp"], [400, "app"]] }),
    () => ({ prover: [[0, "app"], [0, "camp"]], hunter: [[0, "camp"], [100, plan.bug]], critic: [[0, "camp"], [500, plan.beside]] }),
    () => ({ hunter: [[0, plan.bug], [200, "camp"]], critic: [[0, plan.beside], [0, "camp"]] }),
  ];

  function stand(role, script, age) {
    const moves = script[role] ?? [[0, "camp"]];
    const i = moves.findLastIndex(([at]) => at <= age);
    const [at, name] = moves[i];
    const goal = foothold(name, role);
    if (!i) return { name, x: goal[0], y: goal[1], landed: -1 };
    const from = foothold(moves[i - 1][1], role);
    const far = Math.hypot(goal[0] - from[0], goal[1] - from[1]);
    const length = jump + Math.max(0, far - 130) * 1.5;
    const t = clamp((age - at) / length);
    const high = shape.hop + far * .12;
    return { name, x: from[0] + (goal[0] - from[0]) * t, y: from[1] + (goal[1] - from[1]) * t - 4 * high * t * (1 - t), air: t < 1, landed: age - at - length };
  }

  function mini(pen, role, spot, { step, age, time, moving }) {
    const joy = (role === "hunter" && step === 1 && age > plan.found) || (step === 4 && age > 4700) || (role === "prover" && step === 2 && age > 8000);
    const busy = !spot.air && spot.name !== "camp";
    const bounce = joy && moving ? Math.abs(Math.sin(time / 150 + crew.indexOf(role))) * 5 : 0;
    const frame = spot.air ? 1 + Math.floor(age / 90) % 2 : joy ? 3 : busy && moving ? Math.floor(time / 260) % 2 : 0;
    if (busy) pen.glow(spot.x, spot.y - 14, 30, "#ffaf3f", .4);
    pen.sprite(`${role}Mini`, spot.x - 14, spot.y - 31 + shape.sink - bounce, frame);
    if (moving && spot.landed > 0) pen.burst(spot.x, spot.y, spot.landed, "#a5ffd8", 7, 300);
  }

  function say(pen, words, { x, y }) {
    const head = y - 33 + shape.sink;
    if (head > 21) pen.bubble(words, x, head);
    else pen.bubble(words, x, y + shape.box[1] + 3, true);
  }

  function talk(pen, { step, age }, spots) {
    const wrong = plan.stops.find(stop => stop.wrong);
    const lines = [
      [["scout", 900, 3300, "what may I touch?"], ["scout", 4700, 6600, "hands off this one"]],
      [["hunter", 1000 + (plan.from ? 900 : 0), 1700 + (plan.from ? 900 : 0), "follow it"], ["hunter", wrong.at + 350, wrong.at + 1000, "fine here"], ["hunter", plan.found + 250, 99999, "got you!"]],
      [["prover", 800, 1700, "let me try"], ["prover", 8000, 99999, "it's real"]],
      [...doubts.map(([at, words]) => ["critic", at - 250, at + 1000, words]), ["critic", 6300, 99999, "fine, it's real"]],
      [],
    ][step];
    for (const [role, from, to, words] of lines) {
      if (age >= from && age < to && !spots[role].air) say(pen, words, spots[role]);
    }
  }

  function attempts(pen, { step, age, moving }) {
    if (step !== 2 || !moving) return;
    shots.forEach((at, i) => {
      const t = during(age, at, flight);
      if (!t || t === 1) return;
      const color = i < 3 ? "#ff8a5c" : mint;
      const p = trail.length > 80 ? ease(t) : t;
      const [x, y] = along(trail, p);
      pen.line(trail, color, p - 70 / trail.length, p, 3);
      pen.glow(x, y, 22, color, .9);
      pen.card(x - 4, y - 4, 9, 9, color);
      pen.rect(x - 2, y - 2, 3, 2, "#fffaf0");
    });
  }

  function questions(pen, { step, age, moving }, spots) {
    if (step !== 3 || !moving) return;
    const jar = [nodes[plan.bug].x + 18, nodes[plan.bug].top - 12];
    const from = [spots.critic.x, spots.critic.y - 24 + shape.sink];
    for (const [at] of doubts) {
      const t = during(age, at, 520);
      const off = age - at - 520;
      if (t && t < 1) {
        const [x, y] = [from[0] + (jar[0] - from[0]) * t, from[1] + (jar[1] - from[1]) * t - 30 * Math.sin(t * Math.PI)];
        pen.glow(x, y, 18, "#c79bff", .9);
        pen.card(Math.round(x) - 6, Math.round(y) - 7, 13, 14, "#c79bff");
        pen.text("?", x - 2, y - 4, "#2c1446");
      } else if (off > 0 && off < 700) {
        const side = Math.sign(from[0] - jar[0]) || -1;
        pen.fade(1 - off / 700, () => {
          circle(pen, jar[0], jar[1], 18 + off / 90, mint);
          circle(pen, jar[0], jar[1], 19 + off / 90, mint);
          pen.text("?", jar[0] + side * (20 + off / 14), jar[1] - off / 9 + off * off / 7000, "#dcbcff");
        });
        pen.burst(jar[0], jar[1], off, mint, 10, 500);
      }
    }
  }

  function frame(pen, box, title, color = phosphor) {
    const [x, y, w, h] = place(box);
    pen.rect(x + 3, y + 3, w, h, "#010d0a90");
    pen.card(x, y, w, h, "#a3504f");
    pen.rect(x + 1, y + 1, w - 2, 1, "#ffcf87");
    pen.rect(x + 1, y + h - 2, w - 2, 1, "#5e2844");
    pen.card(x + 3, y + 3, w - 6, h - 6, "#062019");
    pen.rect(x + 4, y + 4, w - 8, 12, "#0e4030");
    pen.text(title, x + 8, y + 5, color);
    return [x + 7, y + 20, w - 14];
  }

  function item(pen, x, y, icon, words, color, t = 1) {
    pen.fade(t, () => {
      pen.icon(icon, x - 1, y - 1 - Math.round((1 - t) * 5), color);
      pen.text(words, x + 14, y, "#d5ffea");
    });
  }

  function rules(pen, age) {
    const [x, y] = frame(pen, shape.lens, "rules of the program");
    [["check", "the app", mint], ["check", "my own accounts", mint], ["cross", "payments", rose], ["cross", "other people's data", rose]].forEach(([icon, words, color], i) => {
      const t = during(age, 1100 + i * 420, 200);
      if (t) item(pen, x, y + i * (wide() ? 18 : 15), icon, words, color, t);
    });
  }

  function lens(pen, { step, age, time, moving }) {
    const stop = step === 1 ? plan.stops.findLast(({ at }) => age >= at) ?? plan.stops[0] : plan.stops.at(-1);
    const late = step === 1 ? age - stop.at : 9999;
    const home = stop === plan.stops.at(-1);
    const bad = home && caught(step, age);
    const { lines, bad: row, flaw } = functions[stop.name];
    const [x, y, w] = frame(pen, shape.lens, `${stop.name}()`, bad ? "#ffb0ba" : "#ffffff");
    if (!home && late > stop.stay * .6) pen.icon("check", x + w - 12, y - 16, mint);
    const gap = wide() ? 13 : 12;
    const look = clamp(late / (home ? 800 : stop.stay * .6));
    if (look < 1 && late > 0) pen.rect(x - 2, y - 1 + Math.floor(look * lines.length) * gap, w + 4, 11, "#17664b");
    if (bad) {
      pen.rect(x - 2, y - 1 + row * gap, w + 4, 11, "#8c1f3c");
      pen.rect(x - 2, y - 1 + row * gap, 2, 11, rose);
    }
    lines.forEach((words, i) => pen.text(words, x + 2, y + i * gap, bad && i === row ? "#ffffff" : "#a5e8c8"));
    if (!bad) return;
    const words = wrap(flaw, Math.floor((w - 2) / 6));
    const top = y + lines.length * gap + (wide() ? 9 : 2);
    words.forEach((part, i) => pen.text(part, x + 2, top + i * (wide() ? 12 : 10), rose));
  }

  function log(pen, { step, age }, seen) {
    if (step === 0) {
      const [x, y] = frame(pen, shape.file, "map");
      const count = names.filter(name => !functions[name].locked && age >= seen[name]).length;
      item(pen, x, y, "check", `${count} function${count === 1 ? "" : "s"} open`, mint);
      const t = during(age, 4600, 200);
      if (t) item(pen, x, y + 18, "lock", "1 locked", "#ffb0ba", t);
      return;
    }
    const [x, y] = frame(pen, shape.file, "checked so far");
    const visited = [...plan.stops.filter(({ name }) => name !== plan.bug), plan.stops.at(-1)];
    const once = visited.filter(({ name }, i) => visited.findIndex(stop => stop.name === name) === i);
    once.forEach(({ name, at, stay }, i) => {
      const bug = name === plan.bug;
      const t = during(age, bug ? plan.found : at + stay * .6, 200);
      if (!t) return;
      item(pen, x, y + i * 15, bug ? "cross" : "check", `${name}()`, bug ? rose : mint, t);
      pen.text(bug ? "bug!" : "fine", x + 135, y + i * 15, bug ? rose : "#7fc7a8", 1);
    });
  }

  function tries(pen, box, age) {
    const [x, y, w] = frame(pen, box, "does it happen again?");
    const { input, safe } = functions[plan.bug];
    const gap = wide() ? 17 : 12;
    shots.forEach((at, i) => {
      const t = during(age, at + flight, 200);
      if (!t) return;
      item(pen, x, y + i * gap, i < 3 ? "cross" : "check", i < 3 ? input : safe, i < 3 ? rose : mint, t);
      pen.fade(t, () => pen.text(i < 3 ? `${i + 1}/3` : "fine", x + w, y + i * gap, i < 3 ? "#ff9aa5" : mint, 1));
    });
    if (age > 8000) pen.text(wide() ? "3 of 3, so it's real" : "three of three, so it's real", x + 1, y + 4 * gap + (wide() ? 8 : 0), "#ffe680");
  }

  function answers(pen, box, age) {
    const [x, y] = frame(pen, box, "the critic asks");
    const gap = wide() ? 26 : 19;
    doubts.forEach(([at, question, answer = functions[plan.bug].harm], i) => {
      if (age < at - 250) return;
      const t = during(age, at + 700, 200);
      if (wide()) {
        pen.text(question, x + 1, y + i * gap, "#c79bff");
        if (t) item(pen, x + 6, y + 12 + i * gap, "check", answer, mint, t);
      } else if (t) item(pen, x, y + 2 + i * gap, "check", answer, mint, t);
      else pen.text(question, x + 14, y + 2 + i * gap, "#c79bff");
    });
  }

  function beam(pen, name, color, alpha) {
    const { ctx } = pen;
    const [x, y, w, h] = place(shape.lens);
    const node = nodes[name];
    const [bw, bh] = shape.box;
    const corners = wide()
      ? [[node.x + bw / 2, node.top + 2], [x, y + 2], [x, y + h - 2], [node.x + bw / 2, node.top + bh - 2]]
      : [[node.x - bw / 2 + 2, node.top + bh], [x + 2, y], [x + w - 2, y], [node.x + bw / 2 - 2, node.top + bh]];
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    ctx.globalAlpha = alpha * .13;
    ctx.fillStyle = color;
    ctx.beginPath();
    for (const corner of corners) ctx.lineTo(...corner);
    ctx.fill();
    ctx.restore();
    pen.fade(alpha * .4, () => {
      for (const [a, b] of [[corners[0], corners[1]], [corners[3], corners[2]]]) {
        pen.line(trace(t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]).filter((_, i) => i % 3), color);
      }
    });
  }

  function report(pen, { age, time, moving }) {
    const [x, y, w, h] = place(shape.page);
    const { kind, harm, input } = functions[plan.bug];
    const slide = Math.round((1 - ease(during(age, 0, 450))) * 60);
    const facts = [["where", `${plan.bug}()`], ["what", kind], ...(wide() ? [["input", input]] : []), ["proof", "3 of 3 tries"], ["harm", harm]];
    pen.fade(during(age, 0, 250), () => {
      pen.rect(x + 3, y + slide + 3, w, h, "#010d0a90");
      pen.card(x, y + slide, w, h, "#fff4dc");
      pen.rect(x + 1, y + slide + 1, w - 2, 14, "#e2455c");
      pen.text("bug report", x + 7, y + slide + 4, "#fff4dc");
    });
    let left = (age - 500) / (wide() ? 28 : 34);
    facts.forEach(([label, words], i) => {
      const shown = Math.floor(clamp(left, 0, words.length));
      left -= words.length + 3;
      if (!shown) return;
      const top = wide() ? y + 31 + i * 26 : y + 18 + i * 11;
      if (wide()) pen.text(label, x + 8, top - 11, "#b9705f");
      pen.text(words, x + 8, top, "#3b1830");
      if (shown < words.length) {
        pen.rect(x + 8 + shown * 6, top, (words.length - shown) * 6 + 2, 11, "#fff4dc");
        pen.rect(x + 9 + shown * 6, top, 4, 8, "#e2455c");
      }
    });
    const [sx, sy] = wide() ? [x + 12, y + h - 30] : [x + w - 50, y + h - 20];
    const drop = during(age, 3500, 150);
    if (drop) {
      const v = sy - 26 * (1 - drop);
      const words = wide() ? "I read this" : "read";
      pen.card(sx, Math.round(v), words.length * 6 + 15, 19, "#fff4dc", "#d9343f");
      pen.card(sx + 2, Math.round(v) + 2, words.length * 6 + 11, 15, "#fff4dc", "#d9343f");
      pen.text(words, sx + 8, v + 5, "#d9343f");
      pen.burst(sx + 30, sy + 10, age - 3650, "#e2455c", 14, 500);
    }
    const [cx, cy] = place(shape.cat);
    if (!wide()) pen.card(cx - 2, cy, 57, 5, "#a3504f");
    pen.part(412 + (moving && time % 1100 < 500 ? 56 : 0), 230, 56, 56, cx, cy - 31);
    if (age > 4000 && age < 6400) pen.bubble("I'll send it", cx + 26, cy - 32);

    const t = during(age, 4700, 1900);
    if (!t || t === 1) return;
    const route = bend(...shape.flight.map(place));
    const p = ease(t) * .4 + t * .6;
    const [u, v] = along(route, p);
    route.filter((_, i) => i % 7 < 2).forEach((dot, i, dots) => {
      const at = i / dots.length;
      if (at < p && at > p - .5) pen.fade(1 - (p - at) * 2, () => pen.rect(...dot, 2, 2, gold));
    });
    pen.glow(u, v, 30, cream, .7);
    pen.ctx.save();
    pen.ctx.translate(Math.round(u), Math.round(v));
    if (route.at(-1)[0] < route[0][0]) pen.ctx.scale(-1, 1);
    pen.sprite("plane", -10, -6);
    pen.ctx.restore();
  }

  function draw(pen, state) {
    const { step, age, time, moving } = state;
    if (step !== 1 && plan.from) plan = chart(plan.bug);
    const seen = Object.fromEntries(names.map(name => [name, step || !moving ? 0 : spotted(name, time - age)]));
    const script = scripts[step]();
    const spots = Object.fromEntries(crew.map(role => [role, stand(role, script, age)]));
    const actor = [spots.scout, spots.hunter, spots.prover, spots.hunter][step];
    const hits = step === 2 && moving ? shots.slice(0, 3).map(at => age - at - flight).filter(late => late > 0 && late < 600) : [];
    const kick = hits.length ? 1 - hits[0] / 600 : 0;
    const stopped = step === 1 && caught(step, age) ? during(age, plan.found, 500) : 1;

    pen.ctx.drawImage(tube.ctx.canvas, 0, 0);
    if (moving) radar(pen, time);
    web(pen, state, seen);
    thread(pen, state);
    scurry(pen, state);
    if (step === 1 && age > plan.stops[0].at) {
      const stop = plan.stops.findLast(({ at }) => age >= at);
      beam(pen, stop.name, caught(step, age) ? rose : phosphor, 1);
    } else if (step === 2 || step === 3) beam(pen, plan.bug, rose, .8);

    const people = () => crew.forEach(role => mini(pen, role, spots[role], state));
    if (!wide()) people();
    for (const name of names) {
      const t = step || !moving ? 1 : during(age, seen[name], 260);
      const node = nodes[name];
      if (t < 1) {
        pen.fade(.6 * (1 - t), () => pen.text("?", node.x - 2, node.y - 4, "#2fae80"));
        if (!t) continue;
        pen.glow(node.x, node.y, 50, phosphor, 1 - t);
      }
      const hot = !!actor && actor.name === name && !actor.air;
      const trouble = name === plan.bug ? Math.max(kick, step === 1 && stopped < 1 ? 1 - stopped : 0) : 0;
      const shake = trouble && moving ? Math.round(Math.sin(time / 22) * 2 * trouble) : 0;
      pen.fade(t, () => block(pen, name, state, hot, shake));
    }
    const camp = nodes.camp;
    const [w, h] = shape.box;
    pen.card(camp.x - w / 2, camp.top, w, h, "#4a2838", "#a3504f");
    pen.rect(camp.x - w / 2 + 1, camp.top + 1, w - 2, 1, "#ffcf87");
    pen.rect(camp.x - w / 2 + 1, camp.top + h - 4, w - 2, 3, "#2c1626");
    pen.text("crew", camp.x + 1, camp.top + (wide() ? 11 : 6), "#ffcf87", .5);
    if (wide()) people();

    const home = nodes[plan.bug];
    if (kick) pen.glow(home.x, home.y, 70, "#ff4a5c", kick * .8);
    culprit(pen, state, kick);
    if (step === 1 && moving) waves(pen, home.x, home.y, age - plan.found, rose);
    for (const late of hits) waves(pen, home.x + 18, home.top - 9, late, "#ff8a5c");

    if (step === 4) pen.fade(1 - during(age, 0, 250), () => lens(pen, state));
    else if (wide()) {
      if (step === 0) rules(pen, age);
      else lens(pen, state);
      if (step < 2) log(pen, state, seen);
      else if (step === 2) tries(pen, shape.file, age);
      else answers(pen, shape.file, age);
    } else [() => rules(pen, age), () => lens(pen, state), () => tries(pen, shape.lens, age), () => answers(pen, shape.lens, age)][step]();

    attempts(pen, state);
    questions(pen, state, spots);
    pen.ctx.drawImage(scan.ctx.canvas, 0, 0);
    if (step === 4) report(pen, state);
    talk(pen, state, spots);
  }

  function hide(bug) {
    plan = chart(bug, plan.bug === bug ? undefined : plan.bug);
    settle();
    return { step: 1, note: `You hid the bug in ${bug}(): ${functions[bug].flaw.replace("'", "’")}. Let’s see if they find it.` };
  }

  return {
    title: "How a bug gets caught",
    action: "Move the bug",
    steps,
    layout,
    draw,
    plain() {
      plan = chart(plan.bug);
    },
    act() {
      if (hideouts[next % hideouts.length] === plan.bug) next++;
      return hide(hideouts[next++ % hideouts.length]);
    },
    hit(x, y) {
      const [w, h] = shape.box;
      return names.find(name => Math.abs(x - nodes[name].x) < w / 2 + 3 && Math.abs(y - nodes[name].y) < h / 2 + 5);
    },
    pick(name) {
      if (!functions[name].locked) return hide(name);
      return { step: 0, note: "pay() is off limits, so nobody touches it. The scout checks the rules before anyone starts." };
    },
  };
}
