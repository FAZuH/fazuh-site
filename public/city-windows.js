import { houses, skyline, station } from "./city-windows-data.js";

const { floor, hypot, max, min, sin, sqrt } = Math;
const lap = 180000;
const clamp = value => max(0, min(1, value));

function hash(n) {
  const value = sin(n * 91.7 + 4.1) * 43758.5453;
  return value - floor(value);
}

function unpack(text, { lights, glass }) {
  const colors = lights.split(" ").map(pair => pair.split("/").map(color => `#${color}`));
  const tones = glass.split(" ").map(color => `#${color}`);
  return (text.match(/.{8}/g) ?? []).map(code => {
    const at = (from, to) => parseInt(code.slice(from, to), 36);
    const size = at(5, 6);
    const x = at(0, 2);
    const y = at(2, 4);
    const [day, night] = colors[at(6, 7)];
    const w = at(4, 5);
    const far = sqrt(min(1, hypot(x - 720, y - 215) / 460));
    const turn = hash(w === 5 ? x : x * 3 + y * 57);
    return {
      x, y, w, h: size >> 1, on: size % 2 === 1, day, night, dark: tones[at(7, 8)],
      delay: far * .85 + turn * .12, start: Infinity, hold: 0,
    };
  });
}

// One flip at a time: starts fall on the beat, returns halfway between two starts.
function schedule(scene) {
  const stories = text => text.split(" ").map(story => unpack(story, scene));
  const homes = stories(scene.homes);
  const beat = lap / homes.length;
  homes.forEach((rooms, k) => rooms.forEach(room => {
    const nights = 8 + (k % 8 * 5 + 3) % 8 - k % 8;
    room.start = 1300 + k * beat + (room.on ? 1100 : 0);
    room.hold = (nights + .5) * beat - (room.on ? 1100 : -1100);
  }));
  const floors = stories(scene.floors);
  const shift = lap / floors.length;
  floors.forEach((rooms, k) => rooms.forEach((room, i) => {
    room.start = 3100 + k * shift + (k % 2 ? rooms.length - 1 - i : i) * 600;
    room.hold = shift * 1.5;
  }));
  return [...homes, ...floors].flat();
}

function flipped(time, { start, hold }) {
  if (time < start) return 0;
  const age = (time - start) % lap;
  return clamp(age / 420) - clamp((age - hold) / 420);
}

function fill(ctx, { x, y, w, h }, color, alpha) {
  if (alpha < .02) return;
  ctx.globalAlpha = min(1, alpha);
  ctx.fillStyle = color;
  ctx.fillRect(x, y, w, h);
}

function createCity(scene, awake) {
  const screens = unpack(scene.screens, scene);
  const rooms = [...schedule(scene), ...screens, ...unpack(scene.lamps, scene)];

  return (ctx, time, moving, night) => {
    const wave = awake(time, moving, night);
    for (const room of rooms) {
      const flip = flipped(time, room);
      const level = room.on ? (1 - flip) * clamp((wave * 1.14 - room.delay) / .13) : flip;
      if (room.on) {
        fill(ctx, room, room.dark, (1 - level) * min(1, night * 3));
        fill(ctx, room, room.night, level * (1 - night));
      } else {
        fill(ctx, room, night > .5 ? room.night : room.day, level);
      }
      if (night > 0 || !room.on) fill(ctx, room, "#ff9a55", level * (1 - level) * 2.4);
    }
    const ramp = moving ? clamp((time - 1200) / 600) : 0;
    screens.forEach((screen, i) => {
      const glow = hash(floor(time / 430) + i * 31);
      fill(ctx, screen, "#3563c8", ramp * wave * night * (.25 + .55 * glow));
    });
    ctx.globalAlpha = 1;
  };
}

// Night falls in 850 ms, the lights take 2.5 s: the wave runs after the last change of `night`.
function createWave() {
  let wave = 0;
  let goal = 0;
  let last = 0;
  let clock = 0;
  return (time, moving, night) => {
    if (night !== last) goal = night > last ? 1 : 0;
    const step = (time - clock) / 2500;
    wave = moving ? max(wave - step, min(wave + step, goal)) : night;
    last = night;
    clock = time;
    return wave;
  };
}

export function createWindows(scene) {
  if (scene === "footer") return { far: createCity(station, () => 1) };
  const wave = createWave();
  return { far: createCity(skyline, wave), near: createCity(houses, wave) };
}
