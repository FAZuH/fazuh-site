const { PI, abs, floor, hypot, max, min, round, sin } = Math;

const clamp = value => max(0, min(1, value));
const wrap = (value, span) => ((value % span) + span) % span;

function hash(n) {
  const value = sin(n * 78.233) * 43758.5453;
  return value - floor(value);
}

function noise(t, seed) {
  const step = floor(t);
  const f = t - step;
  const from = hash(step + seed * 57);
  return from + (hash(step + 1 + seed * 57) - from) * f * f * (3 - 2 * f);
}

function surface(width, height) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  return canvas.getContext("2d");
}

function shape(width, height, color, alpha) {
  const ctx = surface(width, height);
  ctx.fillStyle = color;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      ctx.globalAlpha = clamp(alpha(x, y));
      if (ctx.globalAlpha) ctx.fillRect(x, y, 1, 1);
    }
  }
  return ctx.canvas;
}

function glow(rx, ry, color, power = 1) {
  return shape(2 * rx + 1, 2 * ry + 1, color, (x, y) => {
    const d = hypot((x - rx) / rx, (y - ry) / ry);
    return d < 1 ? power * (1 - d) ** 2 : 0;
  });
}

// Halo that hugs a lit frame of w by h and leaves its inside mostly alone.
function aura(w, h, reach, color, inside) {
  return shape(w + 2 * reach, h + 2 * reach, color, (x, y) => {
    const dx = max(reach - x, x - reach - w + 1, 0);
    const dy = max(reach - y, y - reach - h + 1, 0);
    const d = hypot(dx, dy) / reach;
    return d ? max(0, 1 - d) ** 2 : inside;
  });
}

function sprite(rows, colors, flip = false) {
  const ctx = surface(rows[0].length, rows.length);
  rows.forEach((row, y) => [...row].forEach((key, x) => {
    if (key === ".") return;
    ctx.fillStyle = colors[key];
    ctx.fillRect(flip ? row.length - 1 - x : x, y, 1, 1);
  }));
  return ctx.canvas;
}

function stamp(ctx, light, x, y, alpha) {
  if (alpha < .01) return;
  ctx.globalAlpha = min(1, alpha);
  ctx.drawImage(light, round(x) - (light.width >> 1), round(y) - (light.height >> 1));
}

function rect(ctx, color, x, y, w, h, alpha = 1) {
  if (alpha < .01) return;
  ctx.globalAlpha = min(1, alpha);
  ctx.fillStyle = color;
  ctx.fillRect(round(x), round(y), w, h);
}

const entrance = (time, moving) => moving ? min(1, time / 1200) : 1;

// One clock, one slot per mast: two beacons can never be lit together.
function createBeacons(masts) {
  const beat = 2400;
  const slot = beat / masts.length;
  const halo = glow(9, 9, "#ff3448");

  return (ctx, time, moving, ramp) => {
    masts.forEach(([x, y, turn, every], i) => {
      const age = wrap(time - turn * slot, beat * every);
      const lit = !moving ? .55 : age < slot ? sin(PI * age / slot) ** 2 : 0;
      ctx.globalCompositeOperation = "source-over";
      rect(ctx, "#ff4a58", x - 1, y, 3, 1, ramp * (.25 + .75 * lit));
      rect(ctx, "#ff4a58", x, y - 1, 1, 3, ramp * (.25 + .75 * lit));
      rect(ctx, "#ffe9b8", x, y, 1, 1, ramp * lit);
      ctx.globalCompositeOperation = "lighter";
      stamp(ctx, halo, x, y, ramp * lit * .8);
    });
    ctx.globalCompositeOperation = "source-over";
  };
}

const bodies = [
  { d: "#2b2450", o: "#8a6fa6", w: "#3f5c86" },
  { d: "#4a3d6b", o: "#b493bd", w: "#33456f" },
  { d: "#251c3d", o: "#75587f", w: "#41527c" },
  { d: "#5a2a4c", o: "#c4708a", w: "#3c4a77" },
  { d: "#23456e", o: "#6fa6c4", w: "#2c3a63" },
];
const riders = [
  { d: "#1d1836", g: "#4fc07c", j: "#2f7f5c" },
  { d: "#1d1836", g: "#c9a7c9", j: "#5b4673" },
  { d: "#2a1a35", g: "#e07a6a", j: "#4a3a66" },
];
const coach = [{ d: "#8e3a4c", o: "#d98a86", w: "#ffd68c", p: "#a65a50", b: "#5d2541", a: "#ffb34d" }];

// Drawn heading right. r tail lamp, h headlight.
const fleet = {
  van: { paints: bodies, rows: [
    "..ooooooo..",
    ".dwwdwwdwd.",
    ".dwwdwwdwwd",
    "rdddddddddh",
    ".kk.....kk.",
  ] },
  sedan: { paints: bodies, rows: [
    "...ooooo...",
    "..dwwdwwd..",
    "rdddddddddh",
    ".kk.....kk.",
  ] },
  bike: { paints: riders, rows: [
    "..g..",
    ".jj..",
    "rdddh",
    ".k.k.",
  ] },
  bus: { paints: coach, rows: [
    ".oooooooooooooooooooooooo.",
    "dddddddddddddddddddddaaaad",
    "dwwwdwpwdwwwdwwpdwwwddwwwd",
    "dwpwdwpwdwwwdpwpdwwwddwwwd",
    "dddddddddddddddddddddddddd",
    "bbbbbbbbbbbbbbbbbbbbbbbbbb",
    "rddddddddddddddddddddddddh",
    "..kkk..............kkk....",
  ] },
};

// Vehicles run in loose groups. A slow wave through the lane bunches them up and spreads them again.
function createLane(fleet, { seed, direction, speed, bed, span, mix, rare }) {
  const lamps = { k: "#0d0b1d", r: "#ff5148", h: "#fff6d2" };
  const cars = [];
  let end = 0;
  while (end < span) {
    const group = 2 + floor(hash(seed + cars.length * 3.7) * 5);
    for (let i = 0; i < group; i++) {
      const key = seed * 13 + cars.length * 5.3;
      const { rows, paints } = fleet[cars.length === 4 && rare || mix[floor(hash(key) * mix.length)]];
      const colors = { ...lamps, ...paints[floor(hash(key + 1) * paints.length)] };
      const image = sprite(rows, colors, direction < 0);
      cars.push({ image, at: end, cool: hash(key + 2) > .6 });
      end += image.width + 5 + floor(hash(key + 3) ** 2 * 15);
    }
    end += 34 + floor(hash(seed + cars.length * 1.9) * 120);
  }
  const position = (car, time) => {
    const phase = 6 * PI * car.at / end - time / 1700;
    const x = wrap(car.at + time * speed + 5 * sin(phase), end) - 40;
    car.x = round(direction > 0 ? x : end - 80 - x);
    car.brake = clamp(sin(phase) * 2 - .6);
  };
  return { cars, position, direction, bed };
}

function createRoad(fleet, lanes, { from, to, halo, reach, height, drop, power }) {
  const traffic = lanes.map(lane => createLane(fleet, lane));
  const beam = color => [1, -1].map(direction => shape(reach, height, color, (x, y) => {
    const d = (direction > 0 ? x : reach - 1 - x) / reach;
    return max(0, 1 - abs(y - (height >> 1)) / (.6 + height / 2 * d)) * (1 - d) ** 1.6;
  }));
  const beams = [beam("#ffdc9c"), beam("#cfe6ff")];
  const front = ["#ffdf9e", "#cfe6ff"].map(color => glow(halo, halo, color));
  const rear = glow(halo, halo, "#ff2036");

  return (ctx, time, alpha) => {
    ctx.globalAlpha = alpha;
    for (const { cars, position, bed } of traffic) {
      for (const car of cars) {
        position(car, time);
        car.seen = car.x > from - 30 && car.x < to;
        if (car.seen) ctx.drawImage(car.image, car.x, bed - car.image.height + 1);
      }
    }
    ctx.globalCompositeOperation = "lighter";
    for (const { cars, bed, direction } of traffic) {
      const y = bed - drop;
      for (const { seen, x, image, cool, brake } of cars) {
        if (!seen) continue;
        const nose = direction > 0 ? x + image.width : x - 1;
        const tail = direction > 0 ? x : x + image.width - 1;
        stamp(ctx, front[Number(cool)], nose, y, alpha * power * .7);
        stamp(ctx, rear, tail - direction, y, alpha * power * (.5 + .5 * brake));
        ctx.globalAlpha = alpha * power * .55;
        ctx.drawImage(beams[Number(cool)][direction > 0 ? 0 : 1], direction > 0 ? nose : nose - reach + 1, y - (height >> 1));
      }
    }
    ctx.globalCompositeOperation = "source-over";
    ctx.globalAlpha = 1;
  };
}

// A light that is painted into the art can only be dimmed by putting shade over it.
function shade(rx, ry, power) {
  return shape(2 * rx + 1, 2 * ry + 1, "#0b0a20", (x, y) => {
    const d = hypot((x - rx) / rx, (y - ry) / ry);
    return d < 1 ? 1 - (1 - power * (1 - d) ** 2) ** 1.8 : 0;
  });
}

// Level of a faulty lamp: mostly 1, with a short dropout once per period. At most two dips a second.
function fault(time, period, offset, dips) {
  const age = wrap(time - offset, period);
  for (const [start, end, level] of dips) {
    if (age >= start && age < end) return level;
  }
  return 1;
}

const flameInks = { d: "#d9482f", o: "#f47744", l: "#ff9d57", y: "#ffe594", w: "#fffbd6" };
const flames = [
  [".............", ".............", ".............", "........o....", "........o....", ".......oo....", ".......oo....", ".......oo....", "......ooo.o..", "...o..oyooo..", "...ooooyooo..", "...oooyyooo..", "...ooowyyo...", "..oooyoyoo...", "..oooyoooo...", "..ooooyooo..."],
  [".............", ".............", ".......o.....", ".......oo....", "........o....", ".......oo....", "......ool....", "......olo.o..", "...o..ooo.o..", "...oo.oyooo..", "...ooolyloo..", "...oolyyooo..", "...ooywyyo...", "..ooyyoyoo...", "..oooywooo...", "..ooooyooo..."],
  [".............", "........o....", "........o....", ".......oo....", "........oo...", ".......olo...", ".......oo....", "...o...oo....", "...o..ooo.o..", "...oo.olooo..", "..oooolyooo..", "..ooooyyloo..", "...oooywyo...", "..ooyyyyoo...", "..ooyyoyoo...", "..oooyyooo..."],
  [".............", ".............", ".............", "........o....", ".......ooo...", ".......oo....", ".......oo.o..", ".......oo.o..", "...o..oooooo.", "...o..olyoo..", "...oooylooo..", "...oloyyyoo..", "...oowwyyo...", "..oooywyoo...", "..oooyyooo...", "..ooooyooo..."],
  [".............", ".............", "......o......", "........o....", "......o.o....", "......ooo....", ".......oo....", "......ooo....", "..o...ooo.o..", "...oo.oyooo..", "...ooolyyoo..", "...oooyyloo..", "...ooywyyo...", "..ooyyoyoo...", "..oooyooyo...", "..ooooyooo..."],
];

function createFlame() {
  const frames = flames.map(rows => sprite(rows, flameInks));
  const halo = glow(34, 30, "#ff8a45");
  const core = glow(13, 12, "#ffc46a");

  return (ctx, time, moving, ramp) => {
    const step = floor(time / 140);
    const frame = moving ? frames[(step + floor(hash(step) * 2)) % frames.length] : frames[0];
    const heat = moving ? .55 + .45 * noise(time / 310, 4) : .8;
    ctx.globalCompositeOperation = "lighter";
    stamp(ctx, halo, 493, 94, ramp * heat * .46);
    stamp(ctx, core, 493, 97, ramp * heat * .34);
    ctx.globalCompositeOperation = "source-over";
    ctx.globalAlpha = ramp;
    ctx.drawImage(frame, 487, 82);
    for (let i = 0; moving && i < 2; i++) {
      const clock = time / 1700 + i * .43;
      const age = clock % 1;
      const x = 493 + hash(floor(clock) * 2 + i) * 4 + age * 6;
      rect(ctx, age < .45 ? "#ffd98a" : "#ff7a48", x, 84 - age * 12, 1, 1, ramp * (1 - age));
    }
  };
}

const lamp = 192;
const cruise = .3; // px per ms, about the speed of an arriving train
const panes = [6, 110, 214, 330, 434, 538].flatMap(x => [[x + 3, 14], [x + 20, 14], [x + 43, 55]]);

function coneLight(d, dy, reach) {
  if (d < 0 || d >= reach) return 0;
  const v = dy < 0 ? -dy / (6 + d * .17) : dy / (7 + d * .2);
  return v < 1 ? (1 - v * v) * (1 - d / reach) ** 1.3 : 0;
}

function createHeadlights() {
  const length = 300;
  const top = lamp - 52;
  const height = 224 - top;
  const rails = [212, 214];
  const cone = shape(length, height, "#ffd28c", (x, y) => {
    const light = coneLight(x, y + top - lamp, length) * .6;
    return rails.includes(y + top) ? max(light, .75 * (1 - x / length) ** 1.5) : light;
  });
  const lens = glow(30, 22, "#ffce80");
  const tail = glow(15, 13, "#ff2036");
  const drops = Array.from({ length: 240 }, (_, i) => ({
    x: hash(i) * 960,
    speed: .11 + hash(i + 500) * .06,
    offset: hash(i + 900) * 92,
    size: 2 + i % 3,
  }));

  return (ctx, time, moving, ramp, { trainX, trainSpeed }) => {
    const back = round(trainX);
    const nose = back + 711;
    const rush = moving ? clamp(trainSpeed / cruise) : 0;
    const reach = 70 + 230 * rush;
    const power = ramp * (.45 + .55 * rush) * clamp((nose + 5) / 60);
    ctx.globalCompositeOperation = "lighter";
    stamp(ctx, tail, back + 1, 194, ramp * .75);
    for (let x = 0; x < min(reach, 864 - nose); x += 4) {
      ctx.globalAlpha = power * clamp((reach - x) / 110);
      ctx.drawImage(cone, x, 0, 4, height, nose + x, top, 4, height);
    }
    stamp(ctx, lens, nose - 8, lamp, power * .6);
    stamp(ctx, lens, nose - 43, lamp, power * .45);
    ctx.fillStyle = "#fff0cc";
    for (const { x, speed, offset, size } of drops) {
      const fall = time * speed + offset;
      const y = floor(fall % 92);
      const d = (x + floor(fall / 92) * 137) % 960 - floor(y / 8) - nose;
      const light = coneLight(d, y + top - lamp, reach);
      if (light < .06) continue;
      ctx.globalAlpha = min(.9, power * light * 1.4);
      ctx.fillRect(round(nose + d), y + top, 1, size);
    }
    for (let i = 0; i < 14; i++) {
      const x = wrap(hash(i + 40) * 1000 - time / 70, 1000) - 60;
      const y = lamp - 20 + floor(hash(i + 60) * 38);
      rect(ctx, "#ffe2ae", x, y, 8 + i % 5 * 5, 1, power * coneLight(x - nose, y - lamp, reach) * .55);
    }
    ctx.globalCompositeOperation = "source-over";
  };
}

// Each lit window lays a slanted patch on the ground beside the train.
function createWindowLight() {
  const strip = shape(740, 18, "#ff9a58", (x, row) => {
    const slant = x - row * .7;
    const inside = panes.some(([left, width]) => slant >= left && slant < left + width);
    return inside ? 1 - row / 30 : 0;
  });
  return (ctx, trainX, top, height, x, width, alpha) => {
    const from = max(x, trainX);
    const to = min(x + width, trainX + 740);
    if (to <= from || alpha < .01) return;
    ctx.globalAlpha = alpha;
    ctx.drawImage(strip, from - trainX, top - 216, to - from, height, from, top, to - from, height);
  };
}

function createTubes() {
  const tubes = [
    { x: 0, y: 76, w: 80, runs: [[0, 80]] },
    { x: 130, y: 87, w: 54, runs: [[130, 7], [148, 36]] },
    { x: 211, y: 90, w: 38, runs: [[219, 30]] },
  ].map(tube => ({
    ...tube,
    halo: glow(tube.w, 29, "#58d2ff"),
    off: shade(tube.w, 29, .8),
  }));
  const dips = [[0, 130, .12], [620, 1540, .06], [1700, 1800, .5]];

  return (ctx, time, moving, ramp) => {
    tubes.forEach(({ x, y, w, runs, halo, off }, i) => {
      const level = moving && i === 2 ? fault(time, 13700, 5200, dips) : 1;
      const hum = moving ? .5 + .5 * noise(time / 120, i + 9) : .6;
      const middle = x + (w >> 1);
      ctx.globalCompositeOperation = "multiply";
      stamp(ctx, off, middle, y + 1, (1 - level) * ramp);
      ctx.globalCompositeOperation = "source-over";
      for (const [from, length] of runs) {
        const drop = round(3 * (from - x) / w);
        rect(ctx, "#39607c", from, y + drop - 1, length, 4, (1 - level) * ramp * .85);
      }
      ctx.globalCompositeOperation = "lighter";
      stamp(ctx, halo, middle, y + 1, ramp * level * (.1 + .1 * hum));
      ctx.globalCompositeOperation = "source-over";
    });
  };
}

function createStation() {
  const road = surface(700, 24);
  const top = 184;
  const front = surface(700, 24);
  for (const [y, h] of [[194, 2], [197, 4], [207, 1]]) front.fillRect(0, y - top, 700, h);
  for (let x = 4; x < 700; x += 14) front.fillRect(x, 199 - top, 2, 9);
  for (let x = 0; x < 700; x += 43) front.fillRect(x, 0, 1, 205 - top);
  for (const x of [277, 645]) front.fillRect(x, 0, 8, 24);
  const lamplight = surface(700, 24);
  const pool = glow(17, 20, "#ffb765");
  for (let x = 0; x < 700; x += 43) stamp(lamplight, pool, x, 181 - top, .8);

  const traffic = createRoad(fleet, [
    { seed: 3, direction: 1, speed: .026, bed: 194 - top, span: 900, rare: "bus", mix: ["van", "sedan", "bike", "van", "bike", "sedan", "van"] },
    { seed: 8, direction: -1, speed: .036, bed: 206 - top, span: 900, mix: ["bike", "van", "bike", "sedan", "van", "bike", "sedan"] },
  ], { from: 0, to: 696, halo: 5, reach: 16, height: 5, drop: 1, power: 1 });
  const beacons = createBeacons([[251, 69, 0, 1], [339, 74, 3, 2], [359, 88, 1, 1], [571, 99, 4, 2], [608, 56, 2, 1], [643, 50, 5, 2]]);
  const flame = createFlame();
  const headlights = createHeadlights();
  const windows = createWindowLight();
  const tubes = createTubes();
  const sign = glow(92, 46, "#6cc6ff");
  let train = { trainX: -280, trainSpeed: 0 };

  function far(ctx, time, moving) {
    const ramp = entrance(time, moving);
    if (!ramp) return;
    ctx.save();
    beacons(ctx, time, moving, ramp);
    flame(ctx, time, moving, ramp);
    road.clearRect(0, 0, 700, 24);
    traffic(road, time, 1);
    road.globalCompositeOperation = "source-atop";
    road.drawImage(lamplight.canvas, 0, 0);
    road.globalCompositeOperation = "destination-out";
    road.drawImage(front.canvas, 0, 0);
    road.globalCompositeOperation = "source-over";
    ctx.globalAlpha = ramp;
    ctx.drawImage(road.canvas, 0, top);
    ctx.restore();
  }

  function track(ctx, time, moving, night, state) {
    train = state;
    const ramp = entrance(time, moving);
    if (!ramp) return;
    ctx.save();
    headlights(ctx, time, moving, ramp, state);
    ctx.globalCompositeOperation = "lighter";
    windows(ctx, round(state.trainX), 216, 8, 0, 864, ramp * (.08 + .12 * clamp(state.trainSpeed / cruise)));
    ctx.restore();
  }

  function near(ctx, time, moving) {
    const ramp = entrance(time, moving);
    if (!ramp) return;
    ctx.save();
    tubes(ctx, time, moving, ramp);
    const breath = moving ? .5 + .5 * sin(time / 1500) : .6;
    ctx.globalCompositeOperation = "lighter";
    stamp(ctx, sign, 217, 133, ramp * (.08 + .07 * breath));
    ctx.globalCompositeOperation = "color-dodge";
    rect(ctx, "#4b7fa4", 167, 120, 102, 25, ramp * (.08 + .14 * breath));
    ctx.globalCompositeOperation = "lighter";
    const x = round(train.trainX);
    const sweep = ramp * (.14 + .24 * clamp(train.trainSpeed / cruise));
    for (const [from, width] of [[136, 71], [219, 301], [567, 90]]) windows(ctx, x, 224, 3, from, width, sweep);
    for (const [from, width] of [[136, 69], [337, 182], [562, 95]]) windows(ctx, x, 229, 5, from, width, sweep);
    ctx.restore();
  }

  return { far, track, near };
}

const waterfrontFleet = {
  van: { paints: bodies, rows: [".oooo.", "rddddh"] },
  sedan: { paints: bodies, rows: ["..oo.", "rdddh"] },
  bike: { paints: riders, rows: [".g.", "rjh"] },
  bus: { paints: coach, rows: [".oooooooooo.", "owwpwwowpwao", "rddddddddddh"] },
};

function createPlane() {
  const image = sprite([
    "f.............",
    "ff....mmmm....",
    ".bbmmmwwwwwmm.",
    "..bbbbbbbbbbbb",
    ".....vvv......",
  ], { f: "#4c5a9c", m: "#a9bdf0", b: "#39427c", w: "#ffe7ae", v: "#262c5c" });
  const red = glow(6, 6, "#ff3448");
  const white = glow(7, 7, "#dcefff");

  return (ctx, time, moving, alpha) => {
    if (alpha < .01) return;
    const trip = wrap(time / 118 + 330, 1180) - 60;
    const x = round(trip);
    const y = round(92 - trip * .032);
    const beat = moving ? wrap(time, 1500) : 1100;
    ctx.globalAlpha = alpha;
    ctx.drawImage(image, x, y);
    ctx.globalCompositeOperation = "lighter";
    const strobe = Number(beat < 70 || beat > 210 && beat < 280);
    stamp(ctx, white, x, y, alpha * strobe);
    stamp(ctx, red, x + 7, y + 4, alpha * clamp(1 - abs(beat - 1100) / 160));
    ctx.globalCompositeOperation = "source-over";
    rect(ctx, "#ffffff", x, y, 1, 1, alpha * strobe);
    rect(ctx, "#8dffb0", x + 7, y + 3, 1, 1, alpha * .9);
  };
}

function createWaterfront() {
  const beacons = createBeacons([[626, 99, 0, 1], [649, 135, 2, 2], [765, 141, 3, 1], [805, 99, 1, 2]]);
  const traffic = createRoad(waterfrontFleet, [
    { seed: 5, direction: 1, speed: .014, bed: 229, span: 1070, rare: "bus", mix: ["van", "sedan", "bike", "van", "bike"] },
    { seed: 11, direction: -1, speed: .018, bed: 231, span: 1070, mix: ["bike", "van", "sedan", "bike", "van"] },
  ], { from: 570, to: 1024, halo: 2, reach: 5, height: 1, drop: 0, power: .75 });
  const lampHalo = glow(7, 6, "#ffb050");
  const plane = createPlane();
  const neon = aura(25, 27, 38, "#ff2460", .3);
  const neonShade = shade(44, 40, .75);
  const strip = aura(5, 27, 26, "#ff2a5c", .4);
  const spill = aura(25, 27, 44, "#9a3a30", .3);
  const stripSpill = aura(5, 27, 30, "#9a3a30", .5);

  function river(ctx, time, moving, alpha) {
    for (let i = 0; i < 54; i++) {
      const y = 246 + i * 29 % 62;
      const spread = 6 + (y - 246) * .5;
      const x = 652 + (y - 246) * .42 + spread * sin(i * 37) + 2 * sin(i + time / 760);
      const glint = clamp(sin(time / (420 + i * 7) + i * 2.4)) ** 2;
      rect(ctx, i % 3 ? "#ff3f7d" : "#ff9aa8", x, y, 1 + i % 6, 1, alpha * glint * .7 * (1 - (y - 246) / 90));
    }
    for (let i = 48; i < 86; i++) {
      for (let j = 0; j < 4; j++) {
        const glint = clamp(sin(time / (510 + j * 60) + i * 5 + j * 2));
        rect(ctx, "#ffb45c", i * 12 + sin(time / 900 + j * 2 + i) - 1, 252 + j * 5 + i % 3, 2 + (i + j) % 3, 1, alpha * glint * .3);
      }
    }
  }

  function far(ctx, time, moving, night) {
    const ramp = entrance(time, moving);
    if (!ramp) return;
    ctx.save();
    plane(ctx, time, moving, ramp * night);
    beacons(ctx, time, moving, ramp);
    ctx.globalCompositeOperation = "lighter";
    for (let i = 48; i < 86; i++) {
      const glint = moving ? noise(time / 700, i) : .6;
      stamp(ctx, lampHalo, i * 12, 219, ramp * (.12 + .3 * night) * (.5 + .5 * glint));
    }
    ctx.globalCompositeOperation = "source-over";
    traffic(ctx, time, ramp);
    river(ctx, time, moving, ramp * (.55 + .45 * night));
    ctx.restore();
  }

  function near(ctx, time, moving, night) {
    const ramp = entrance(time, moving);
    if (!ramp) return;
    ctx.save();
    const breath = moving ? .5 + .5 * sin(time / 1300) : .6;
    const buzz = moving ? noise(time / 80, 2) * .1 : .05;
    const level = moving ? fault(time, 17300, 7100, [[0, 110, .3], [640, 780, .45]]) : 1;
    const dusk = .6 + .4 * night;
    ctx.globalCompositeOperation = "multiply";
    stamp(ctx, neonShade, 628, 258, ramp * (1 - level));
    ctx.globalCompositeOperation = "color-dodge";
    stamp(ctx, spill, 628, 258, ramp * level * (.4 + .3 * breath + buzz) * dusk);
    ctx.globalCompositeOperation = "lighter";
    stamp(ctx, neon, 628, 258, ramp * level * (.07 + .08 * breath + buzz * .5) * dusk);
    const steam = floor(time / 460) % 3;
    ctx.globalCompositeOperation = "source-over";
    for (let j = 0; moving && j < 3; j++) {
      const x = 623 + j * 4;
      rect(ctx, steam === j ? "#ffe3cf" : "#8f2c4f", x, 248, 1, 2, ramp * .85);
      rect(ctx, steam === (j + 1) % 3 ? "#ffb3a4" : "#8f2c4f", x + 1, 250, 1, 2, ramp * .85);
    }
    const pulse = moving ? .5 + .5 * sin(time / 1700 + 2) : .6;
    ctx.globalCompositeOperation = "color-dodge";
    stamp(ctx, stripSpill, 490, 258, ramp * (.28 + .26 * pulse) * dusk);
    for (let j = 0; j < 5; j++) {
      const lit = moving ? clamp(1 - abs(wrap(time / 700 - j, 7) - 1)) : .5;
      rect(ctx, "#a86048", 489, 247 + j * 6, 3, 4, ramp * lit);
    }
    ctx.globalCompositeOperation = "lighter";
    stamp(ctx, strip, 490, 258, ramp * (.03 + .05 * pulse) * dusk);
    ctx.restore();
  }

  return { far, near };
}

export function createStreets(scene) {
  return scene === "hero" ? createWaterfront() : createStation();
}
