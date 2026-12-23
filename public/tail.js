const { PI, sin, cos, min, max, floor, ceil, round, exp, hypot } = Math;
const joints = 28;
const wide = 76;
const tall = 96;

const cats = {
  hero: {
    root: [782, 298],
    corner: [772, 236],
    length: 46,
    raised: 56,
    girth: [2.6, 3, 2.8, 2.3, 1.5],
    rest: [4, 4, 6, 18, 42, 46, 20, -40, -100],
    watch: [4, 4, 6, 18, 40, 44, 26, -18, -66],
    happy: [4, 0, -14, -70, -104, -94, -58, -130, -260],
    sweep: 58,
    lag: 600,
    rings: [.3, .46, .61, .75],
    colors: [
      "120e22", "ee7937/de7a52", "c44a38/b8453e", "842b39/772842",
      "a33a3a/96364a", "842b39/73283f", "4d1b33/421a38",
      "ffefaf/d1eaff", "ffb946/f2b45c",
    ],
  },
  station: {
    root: [368, 262],
    corner: [356, 196],
    length: 37,
    raised: 43,
    girth: [2.5, 2.9, 2.7, 2.2, 1.5],
    rest: [4, 6, 8, 8, 4, -4, -30, -74, -110],
    watch: [4, 6, 8, 8, 4, -2, -22, -56, -84],
    happy: [4, 0, -30, -84, -100, -92, -72, -140, -250],
    sweep: 44,
    lag: 520,
    rings: [.34, .52, .69],
    colors: [
      "311630", "ff9f42", "da5c28", "af493f",
      "af493f", "79303b", "5e2538",
      "ffe896", "ffcf68",
    ],
  },
};

function smooth(x) {
  const t = min(1, max(0, x));
  return t * t * (3 - 2 * t);
}

function hump(x) {
  return x > 0 && x < 1 ? sin(x * PI) ** 2 : 0;
}

function curve(list, s) {
  const at = s * (list.length - 1);
  const i = min(list.length - 2, floor(at));
  const t = at - i;
  const [b, c] = [list[i], list[i + 1]];
  const [a, d] = [list[i - 1] ?? b, list[i + 2] ?? c];
  return b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)));
}

const beats = [
  [.85, -.4, 1900, 2500, 1],
  [0, -.3, 2000, 120, 0],
  [.6, .5, 1700, 2200, 2],
  [-.2, .1, 2300, 3300, 1],
  [1, .2, 2100, 1300, 0],
  [.3, -.8, 1800, 2700, 1],
  [-.1, .4, 2000, 1500, 0],
  [.5, -.2, 1600, 120, 0],
  [-.15, .6, 1900, 3900, 2],
  [.9, .6, 2400, 2100, 0],
  [.45, -.6, 1600, 2300, 1],
  [0, 0, 2200, 2400, 0],
];
const twitches = [600, 930, 2300, 3500, 3830];
const sweeps = [{ at: 0, span: 1, from: [0, 0], to: [0, 0] }];
const flicks = [];
let cycle = 1300;
for (const [lift, curl, span, pause, count] of beats) {
  sweeps.push({ at: cycle, span, from: sweeps.at(-1).to, to: [lift, curl] });
  cycle += span + pause;
  for (let i = count; i > 0; i--) flicks.push(cycle - 420 - 380 * i);
}

function swing(clock, s, { sweep, lag }, lift, tip) {
  const latest = sweeps.findLastIndex(({ at }) => at <= clock);
  let angle = 0;
  for (const { at, span, from, to } of sweeps.slice(max(0, latest - 1), latest + 1)) {
    const age = clock - at;
    const [push, twist] = [to[0] - from[0], to[1] - from[1]];
    const moved = smooth((age - lag * s) / span);
    const late = .45 * hump((age - lag * s - .62 * span) / (.85 * span)) - .55 * hump(age / (.8 * span));
    angle -= sweep * push * (lift * moved + tip * late) - 30 * twist * tip * moved;
  }
  const [lifted, curled] = sweeps[max(0, latest - 1)].from;
  return angle - sweep * lift * lifted + 30 * tip * curled;
}

function snap(events, clock, out, back) {
  let sum = 0;
  for (const at of events) {
    const age = clock - at;
    if (age < 0) break;
    if (age < out) sum += sin(age / out * PI / 2);
    else if (age < out + back) sum += (1 + cos((age - out) / back * PI)) / 2;
  }
  return sum;
}

function blend(color, amount) {
  const [day, night = day] = color.split("/").map(hex => parseInt(hex, 16));
  const channels = [16, 8, 0].map(bit => {
    const from = day >> bit & 255;
    return round(from + ((night >> bit & 255) - from) * amount);
  });
  return `rgb(${channels.join()})`;
}

export function createTail(kind) {
  const cat = cats[kind];
  const [left, top] = cat.corner;
  const depth = new Float32Array(wide * tall);
  const paint = new Uint8Array(wide * tall);
  const x = new Float32Array(joints + 1);
  const y = new Float32Array(joints + 1);
  const girth = Float32Array.from(x, (_, i) => curve(cat.girth, i / joints));
  const joy = [0, 0, 0, 0, 0];
  const care = [0, 0, 0, 0, 0];
  let last = null;
  let clock = 0;
  let watched = 0;
  let shade = null;
  let palette = null;

  function feel(chain, target, lag, dt) {
    for (let rest = dt; rest > 0; rest -= 8) {
      const step = 1 - exp(-min(rest, 8) / lag);
      chain.forEach((level, i) => { chain[i] += ((i ? chain[i - 1] : target) - level) * step; });
    }
  }

  function bend(moving, age) {
    const calm = clock % cycle;
    const quiver = moving ? hump((age - 450) / 1100) * sin(age / 24) : 0;
    const bone = (cat.length + (cat.raised - cat.length) * joy[2]) / joints;
    [x[0], y[0]] = cat.root;
    for (let i = 0; i < joints; i++) {
      const s = (i + .5) / joints;
      const tip = smooth((s - .5) / .5);
      const end = smooth((s - .68) / .32);
      const happy = curve(joy, s);
      const alert = curve(care, s) * (1 - happy);
      const calmly = 1 - alert - happy;
      let angle = curve(cat.rest, s) * calmly + curve(cat.watch, s) * alert + curve(cat.happy, s) * happy;
      angle += swing(calm, s, cat, smooth((s - .14) / .48) * (1 - .3 * tip), tip) * (1 - happy) + 7 * quiver * s * happy;
      if (moving) {
        angle += 58 * end * calmly * snap(flicks, calm - 170 * (s - .7), 120, 220);
        angle += 34 * end * alert * snap(twitches, watched % 17000 - 120 * (s - .7), 90, 170);
      }
      x[i + 1] = x[i] + cos(angle * PI / 180) * bone;
      y[i + 1] = y[i] + sin(angle * PI / 180) * bone;
    }
  }

  function tone(s, light) {
    if (s > .87) return light > .2 ? 8 : 9;
    const ring = cat.rings.some(at => s > at - .035 && s < at + .035);
    return (ring ? 5 : 2) + (light > .25 ? 0 : light > -.55 ? 1 : 2);
  }

  function trace() {
    depth.fill(0);
    paint.fill(0);
    for (let i = 0; i < joints; i++) {
      const [ax, ay] = [x[i] - left, y[i] - top];
      const [dx, dy] = [x[i + 1] - x[i], y[i + 1] - y[i]];
      const right = min(wide - 2, floor(max(ax, ax + dx) + girth[i]));
      const bottom = min(tall - 2, floor(max(ay, ay + dy) + girth[i]));
      for (let v = max(1, ceil(min(ay, ay + dy) - girth[i])); v <= bottom; v++) {
        for (let u = max(1, ceil(min(ax, ax + dx) - girth[i])); u <= right; u++) {
          const t = min(1, max(0, ((u - ax) * dx + (v - ay) * dy) / (dx * dx + dy * dy)));
          const [nx, ny] = [u - ax - dx * t, v - ay - dy * t];
          const radius = girth[i] + (girth[i + 1] - girth[i]) * t;
          const reach = hypot(nx, ny) - radius;
          const k = v * wide + u;
          if (reach >= depth[k]) continue;
          depth[k] = reach;
          paint[k] = tone((i + t) / joints, (-.38 * nx - .92 * ny) / radius);
        }
      }
    }
  }

  function ink(k) {
    return paint[k] || Number(paint[k - 1] || paint[k + 1] || paint[k - wide] || paint[k + wide] ? 1 : 0);
  }

  function print(ctx) {
    for (let v = 0; v < tall; v++) {
      for (let u = 0, run = 1; u < wide; u += run, run = 1) {
        const color = ink(v * wide + u);
        while (u + run < wide && ink(v * wide + u + run) === color) run++;
        if (!color) continue;
        ctx.fillStyle = palette[color - 1];
        ctx.fillRect(left + u, top + v, run, 1);
      }
    }
  }

  return function draw(ctx, time, moving, { night = 0, mood = "calm", moodAge = Infinity } = {}) {
    const dt = last === null ? 0 : max(0, time - last);
    last = time;
    watched = mood === "alert" || care[4] > .01 ? watched + dt : 0;
    const happy = Number(mood === "happy" && moodAge < 1650);
    const alert = Number(mood === "alert" && watched % 17000 < 5000);
    feel(joy, happy, happy ? 95 : 170, moving ? dt : 9999);
    feel(care, alert, alert ? 90 : 200, moving ? dt : 9999);
    clock += dt * (1 - care[1]) * (1 - joy[1]);
    if (night !== shade) palette = cat.colors.map(color => blend(color, night));
    shade = night;
    bend(moving, mood === "happy" ? moodAge : 0);
    trace();
    print(ctx);
  };
}
