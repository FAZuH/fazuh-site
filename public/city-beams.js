const { PI, abs, atan2, ceil, cos, floor, hypot, max, min, sin, tan } = Math;
const grain = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(n => (n + .5) / 16);

const cool = tint([["78b4ff", .07], ["8cc8ff", .125], ["a4d8ff", .175], ["bee6ff", .22], ["d6f1ff", .26], ["ebf9ff", .3], ["ffffff", .33]]);
const warm = tint([["ffa27c", .05], ["ffb685", .09], ["ffc890", .13], ["ffdaa2", .17], ["ffe9bd", .205], ["fff5dc", .235]]);

// roofs: the skyline's first solid row per run of columns, as base 36 triplets (run length, row).
const scenes = {
  footer: {
    moon: [447, 63, 22, 34],
    box: [296, 8, 424, 160],
    ceiling: 40,
    fade: [8, 20],
    lamps: [
      { x: 397, y: 170, lean: 1, swing: 31, period: 37000, phase: -1.35 },
      { x: 551, y: 170, lean: -3, swing: 29, period: 43000, phase: 1.75 },
    ],
    roofs: "22n12o12p12q32d129125f2952d52y23h14914b12a22712511z12262512412522712a33y12o22l12j22g62j12i12j22l12o33i137138e3e53i13yc3r14h94a14b44654434633y63x13w63y541c3h13o13l13b33l53o23s74042s12n12j22k12i12f12d12j12i42s23o34083z14834033613412x73453653y32o12n12gf2n52o14713a33222r82z33023223x12y12s12n12j12g12d12a12812522412312111z11x11v11t11r11p11n11k12a12c12e12g12i12k12m12o12kc3ha2r31p11e11fe1o51p22n31t11i11je1q51t23k24944633b137130c3732z12y12v",
  },
  hero: {
    moon: [720, 145, 35, 46],
    box: [600, 0, 340, 206],
    ceiling: 42,
    fade: [-26, 24],
    lamps: [
      { x: 656, y: 206, lean: 12, swing: 18, period: 37000, phase: -.9 },
      { x: 806, y: 206, lean: -11, swing: 20, period: 43000, phase: 1.2 },
    ],
    roofs: "34h14c14614c24e14h13u13r13o13m13k13i13g13f13e13c13b13a13813713513413212r13113713h13r24u84s54p24b13x13r13x24b14p14t14x24m44j74m25215025234z14t14z15225524j14i14g14f24b14914714514914b14f14g14i24j15l15k15j15i25j15i25j15k15i15j15i15j15k15j15l15m15n15m15l15m25o15n25o15p15q25p25o25d15a25d15k15l35k15i35835565114u14n14u14y34t14h14g14313x14314g14h44q34f44c84654313d23b13713223753212r43223753b13f23y44113w43v13q13j13q63uc3v23w74f14c14714114723y53v23y73v63s33v23b238633a30133132c33b3d45d14w24t",
  },
};

function tint(steps) {
  return new Uint32Array([0, ...steps.map(([color, alpha]) => {
    const value = parseInt(color, 16);
    return (Math.round(alpha * 255) << 24 | (value & 255) << 16 | value & 0xff00 | value >> 16) >>> 0;
  })]);
}

function ease(t) {
  const x = max(0, min(1, t));
  return x * x * (3 - 2 * x);
}

function hash(n) {
  const v = sin(n * 127.1 + 11.7) * 43758.5453;
  return v - floor(v);
}

// Flat bands with a narrow dithered seam between two levels.
function level(value, x, y, seam = 5) {
  const whole = floor(value);
  return whole + Number((value - whole - .5) * seam + .5 > grain[(y & 3) * 4 + (x & 3)]);
}

function plate(left, top, width, height) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const sheet = canvas.getContext("2d");
  const image = sheet.createImageData(width, height);
  return {
    pixels: new Uint32Array(image.data.buffer),
    shine(ctx, alpha = 1) {
      sheet.putImageData(image, 0, 0);
      this.paint(ctx, alpha);
    },
    paint(ctx, alpha) {
      ctx.globalAlpha = alpha;
      ctx.globalCompositeOperation = "source-over";
      ctx.drawImage(canvas, left, top);
      ctx.globalCompositeOperation = "source-over";
      ctx.globalAlpha = 1;
    },
  };
}

function skylineTops(code, width) {
  const tops = new Uint8Array(width);
  for (let i = 0, x = 0; i < code.length; i += 3) {
    const run = parseInt(code[i], 36);
    tops.fill(parseInt(code.slice(i + 1, i + 3), 36), x, x += run);
  }
  return tops;
}

function searchlights({ box, ceiling, fade: [end, fade], lamps, roofs }) {
  const [left, top, width, height] = box;
  const light = plate(...box);
  const { pixels } = light;
  const tops = skylineTops(roofs, width);
  const air = new Float32Array(height);
  const keep = new Float32Array(height);
  const haze = new Uint8Array(height * 256);
  const glow = new Float32Array(width);
  for (let row = 0; row < height; row++) {
    const y = row + top;
    air[row] = 1.1 + 1.9 * ease((y - end) / 60) + 1.5 * (row / height) ** 2;
    keep[row] = (y - end) / fade;
  }
  for (let i = 0; i < 210; i++) {
    const row = floor(i < 80 ? ceiling - top + (hash(i) + hash(i + 500) - 1) * 9 : hash(i + 40) * height);
    const start = floor(hash(i + 90) * 256);
    const length = 6 + floor(hash(i + 700) ** 2 * 40);
    for (let k = 0; k < length; k++) haze[row * 256 + (start + k & 255)] = 1;
  }

  return function draw(ctx, time, power) {
    pixels.fill(0);
    const beams = lamps.map(({ x, lean, swing, period, phase }) => {
      const angle = (lean + swing * sin(time / period * 2 * PI + phase)) * PI / 180;
      return { x, slope: tan(angle), widen: .075 / cos(angle) };
    });
    const base = lamps[0].y;
    const reach = power * (base - top) * 1.4;
    for (let row = 0; row < height; row++) {
      const rise = base - top - row;
      const strength = ease((reach - rise) / 40);
      if (!strength) continue;
      const wind = floor(time * (.002 + row % 3 * .0011));
      const depth = abs(row + top - ceiling) / 7;
      glow.fill(0);
      for (const { x, slope, widen } of beams) {
        const middle = x - left + rise * slope;
        const half = 1.5 + rise * widen;
        const end = min(width - 1, floor(middle + half * 1.8));
        for (let i = max(0, ceil(middle - half * 1.8)); i <= end; i++) {
          if (row + top >= tops[i] || keep[row] * strength <= grain[(row & 3) * 4 + (i & 3)]) continue;
          const streak = haze[row * 256 + (i + wind & 255)];
          const edge = abs(i - middle) / half;
          let add = edge < 1 ? air[row] + streak + (edge < .3 ? 1 : edge < .74 ? 0 : -1) : 0;
          if (streak && depth < 1) add += 2.2 * max(0, 1 - hypot(edge / 1.8, depth));
          if (add) pixels[row * width + i] = cool[min(7, level(glow[i] += add, i, row))];
        }
      }
    }
    light.shine(ctx);
  };
}

function moonlight([x, y, inner, spread]) {
  const size = inner + spread;
  const light = plate(x - size, y - size, size * 2, size * 2);
  for (let j = 0, i = 0; j < size * 2; j++) {
    for (let k = 0; k < size * 2; k++, i++) {
      const r = hypot(k + .5 - size, j + .5 - size);
      if (r >= inner && r < size) light.pixels[i] = cool[level((1 - (r - inner) / spread) ** 1.3 * 4, k, j, 1.6)];
    }
  }
  let ready = false;
  return (ctx, time, power) => {
    const breath = power * (.5 - .5 * cos(time / 12000 * 2 * PI));
    if (ready) light.paint(ctx, breath);
    else light.shine(ctx, breath);
    ready = true;
  };
}

function sunShafts() {
  const box = [560, 0, 464, 214];
  const [left, top, width, height] = box;
  const light = plate(...box);
  const { pixels } = light;
  const turn = new Uint16Array(width * height);
  const fall = new Float32Array(width * height);
  for (let j = 0, i = 0; j < height; j++) {
    for (let k = 0; k < width; k++, i++) {
      const dx = left + k + .5 - 720;
      const dy = top + j + .5 - 145;
      const r = hypot(dx, dy);
      const text = hypot(max(0, left + k - 626), max(0, 82 - top - j));
      turn[i] = floor((atan2(dx, -dy) / PI + 1) * 1024) & 2047;
      fall[i] = r < 42 ? 0 : (1 - ease((r - 50) / 200)) * ease(text / 46);
    }
  }
  const rays = new Float32Array(2048);
  return function draw(ctx, time, power) {
    rays.fill(0);
    for (let i = 0; i < 14; i++) {
      const middle = (i * 15 + hash(i) * 8 + time * .0004) % 210 - 105;
      const life = ease(.5 + .75 * sin(time / 2300 + i * 2.4)) * ease((98 - abs(middle)) / 20);
      if (!life) continue;
      const half = (1.7 + hash(i + 90) * 3.2) / 180 * 1024;
      const at = (middle / 180 + 1) * 1024;
      for (let k = ceil(at - half); k <= at + half; k++) rays[k & 2047] += life * (abs(k - at) < half * .5 ? 4.6 : 3);
    }
    for (let j = 0, i = 0; j < height; j++) {
      for (let k = 0; k < width; k++, i++) {
        const glow = rays[turn[i]] * fall[i];
        pixels[i] = glow ? warm[min(6, level(glow * power, k, j, 3))] : 0;
      }
    }
    light.shine(ctx);
  };
}

export function createBeams(scene) {
  const place = scenes[scene];
  const halo = moonlight(place.moon);
  const sweep = searchlights(place);
  const shafts = scene === "hero" ? sunShafts() : null;
  const start = (time, moving) => moving ? ease(time / 1200) : 1;
  return {
    sky(ctx, time, moving, night) {
      const power = start(time, moving);
      if (shafts && night < 1) shafts(ctx, time, power * (1 - night));
      if (night > 0) halo(ctx, time, power * night);
    },
    far(ctx, time, moving, night) {
      if (night > 0) sweep(ctx, time, start(time, moving) * night);
    },
  };
}
