import { trackPointer } from "./gaze.js";
import { createTail } from "./tail.js";

export const catArt = "art/hero/cat.webp";

const { PI, abs, cos, floor, max, min, round, sin } = Math;
const [turns, tilts] = [15, 9];
const [wide, tall, ears] = [44, 38, 16];
const strip = tall + ears;
const bodies = tilts * strip;
const ribbons = bodies + 3 * 32;
const rest = { x: -.6, y: 0 };
const ahead = { x: 0, y: 0 };
const [left, ground] = [773, 301];

function heart(ctx, x, y) {
  const pixel = (dx, dy, color, w = 1) => {
    ctx.fillStyle = color;
    ctx.fillRect(round(x) + dx, round(y) + dy, w, 1);
  };
  for (const [row, offset] of [2, 1, 0, 0, 0, 1, 2, 3, 4, 5].entries()) {
    pixel(offset, row, "#42132c", 11 - offset * 2);
    if (row && row < 9) pixel(offset + 1, row, "#ff4562", 9 - offset * 2);
  }
  pixel(4, 0, "#42132c", 3);
  pixel(5, 1, "#42132c");
  pixel(2, 2, "#fff1b8", 2);
}

function hearts(ctx, age, moving) {
  for (let i = 0; i < 3; i++) {
    const rise = moving ? (age - 235 * i) / 1430 : .45 - abs(i - 1) * .21;
    if (rise < 0 || rise > 1) continue;
    ctx.globalAlpha = min(1, (1 - rise) * 4);
    heart(ctx, 753 + i * 15 + 3 * sin(i * 2 + rise), 245 - rise * 34);
  }
  ctx.globalAlpha = 1;
}

function eye(ctx, x, y, w, side, lid) {
  const box = (dx, dy, dw, dh, color = "#120e22") => {
    ctx.fillStyle = color;
    ctx.fillRect(x + dx, y + dy, dw, dh);
  };
  if (lid === "happy") {
    box(0, 2, 1, 1);
    box(1, 1, w - 1, 1);
    box(w, 2, 1, 1);
    box(side < 0 ? -1 : w - 2, 4, 3, 1, "#ff6959");
  } else if (lid === "shut") {
    box(0, 3, w, 1);
  } else {
    const top = lid === "half" ? 2 : 0;
    const inner = w > 3 || side < 0 ? 1 : 0;
    box(inner, top, w > 3 ? 2 : w - 1, 5 - top);
    box(0, max(1, top), w, 4 - max(1, top));
    if (!top) box(w > 2 ? 1 : 0, 1, 1, 1, "#ffffff");
  }
}

export function createCat(sheet, button) {
  const follow = trackPointer(button, rest);
  const tail = createTail("hero");
  const half = sheet.height / 2;

  function meteor(age) {
    const head = 175 * age / 1450;
    const [dx, dy] = [50 - 2 * head, head - 265];
    return { x: Math.atan2(dx, 160) / 1.31, y: Math.atan2(dy, 220) / .79 };
  }

  return function draw(ctx, { time, dt, moving, night, petAge, wishAge }) {
    const petted = petAge < 1950;
    const wishing = wishAge < 2300;
    const visit = moving && time % 10900 > 9000 || button.matches(":focus-visible");
    const glance = wishing ? meteor(moving ? min(wishAge, 1450) : 740) : petted || visit ? ahead : null;
    const seen = follow(dt, moving, glance);
    const gaze = !moving && glance ? { x: glance.x, y: glance.y, eyeX: glance.x, eyeY: glance.y } : seen;
    const print = (sx, sy, w, h, x, y) => {
      if (night < 1) ctx.drawImage(sheet, sx, sy, w, h, x, y, w, h);
      if (night > 0) {
        ctx.globalAlpha = night;
        ctx.drawImage(sheet, sx, sy + half, w, h, x, y, w, h);
        ctx.globalAlpha = 1;
      }
    };

    const column = round((min(1, max(-1, gaze.x)) + 1) / 2 * (turns - 1));
    const row = round((min(1, max(-1, gaze.y)) + 1) / 2 * (tilts - 1));
    const turn = column / (turns - 1) * 2 - 1;
    const tilt = row / (tilts - 1) * 2 - 1;
    const breath = moving ? round((1 - cos(time / 2900 * 2 * PI)) * 2.5) : 0;
    const bob = breath > 2 ? -1 : 0;
    const lean = round(gaze.x);
    const x = left + round(2.4 * turn) + lean;
    const y = 268 + bob;

    tail(ctx, time, moving, { night, mood: petted ? "happy" : seen.active ? "alert" : "calm", moodAge: petAge });
    print(moving ? floor(time / 80) % 24 * 24 : 0, ribbons, 24, 16, left + lean + 6, ground - 30 + bob);
    print(breath * 36, bodies + (lean + 1) * 32, 36, 32, left - 14, ground - 30);

    const twitch = moving && time % 7300 > 7170;
    const sx = column * wide;
    const sy = row * strip;
    print(sx, sy + ears, wide, tall - ears, x - 22, y - 21 + ears);
    print(sx, sy + (petted ? tall : 0), 22, ears, x - 22, y - 21);
    print(sx + 22, sy + (petted || twitch ? tall : 0), 22, ears, x, y - 21);

    const beat = time % 3910;
    const lid = petted ? "happy" : !moving || beat < 3740 ? "open" : beat < 3775 || beat > 3875 ? "half" : "shut";
    const yaw = turn * .733;
    const pitch = tilt * .3665 * (1 - .18 * abs(turn));
    const dx = round(max(-1, min(1, (gaze.eyeX - gaze.x) * 2.5)));
    const dy = round(max(-1, min(1, (gaze.eyeY - gaze.y) * 2.5)));
    for (const side of [-1, 1]) {
      const facing = cos(yaw + side * .436);
      const w = facing > .8 ? 4 : facing > .5 ? 3 : 2;
      const u = side * 5.2 * cos(yaw) + (9.6 * cos(pitch) + .6 * sin(pitch)) * sin(yaw);
      const v = 9.6 * sin(pitch) - .6 * cos(pitch);
      const at = max(-9, min(9 - w, round(u - w / 2) + (petted ? 0 : dx)));
      eye(ctx, x + at, y + round(v - 2.5) + (petted ? 0 : dy), w, side, lid);
    }
    if (petted) hearts(ctx, petAge, moving);
  };
}
