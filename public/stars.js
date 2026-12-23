const { floor, hypot, max, min, sin, PI } = Math;

// Stars painted in the art, grouped by the colour each one fades towards and back.
// The dark colour is the sky: those stars are bright already, so they dim.
const skies = {
  hero: [{
    light: "#ffe9d2",
    depth: .5,
    pause: 11000,
    crosses: [[517, 39], [763, 72], [593, 61], [745, 32], [678, 51]],
    dots: {
      "#e6efff": [
        [45, 93], [56, 13], [117, 6], [142, 77], [159, 23], [524, 23], [591, 50], [608, 55], [671, 85], [677, 70],
        [707, 38], [721, 48], [737, 70], [764, 10], [773, 64], [780, 32], [853, 38], [883, 37],
      ],
      "#ffe2c8": [
        [20, 44], [86, 15], [221, 51], [438, 30], [560, 45], [588, 36], [619, 34], [635, 53], [691, 46],
        [692, 60], [696, 80], [730, 8], [754, 77], [820, 28], [838, 4], [901, 5],
      ],
      "#ff9ed2": [
        [189, 75], [222, 105], [268, 88], [486, 53], [497, 13], [615, 86], [619, 65], [680, 38], [767, 44],
        [836, 31],
      ],
      "#2c2658": [
        [10, 17], [22, 78], [69, 55], [117, 39], [201, 18], [248, 9], [292, 24], [473, 24], [512, 52], [569, 59],
        [605, 29], [636, 39], [655, 31], [779, 47], [793, 30], [812, 36], [832, 46], [866, 34],
      ],
    },
  }, {
    light: "#d3e6ff",
    depth: .75,
    pause: 7000,
    crosses: [[678, 51], [791, 44], [517, 39], [763, 72], [593, 61]],
    dots: {
      "#e6efff": [
        [95, 141], [129, 42], [144, 156], [155, 86], [188, 5], [197, 99], [276, 137], [295, 21], [517, 54],
        [609, 46], [624, 28], [627, 4], [674, 87], [677, 42], [696, 84], [736, 28], [758, 77], [771, 31],
        [780, 62], [787, 53], [796, 71], [806, 46], [809, 92], [985, 133],
      ],
      "#ffe2c8": [
        [18, 164], [54, 150], [65, 80], [317, 114], [385, 15], [427, 178], [433, 18], [525, 25], [596, 36],
        [611, 35], [645, 28], [664, 28], [686, 83], [690, 67], [696, 5], [698, 42], [717, 61], [799, 37],
        [813, 5], [820, 53], [893, 31],
      ],
      "#ff9ed2": [
        [100, 48], [102, 110], [214, 23], [321, 7], [573, 48], [629, 57], [640, 62], [640, 76], [647, 49],
        [693, 57], [702, 29], [738, 62], [753, 29], [802, 57], [812, 69], [850, 9], [992, 168],
      ],
      "#101540": [
        [6, 122], [30, 89], [48, 111], [105, 72], [127, 89], [138, 120], [171, 163], [242, 14], [250, 98],
        [252, 143], [319, 164], [352, 147], [454, 31], [502, 3], [562, 60], [572, 33], [582, 53], [595, 53],
        [619, 56], [634, 89], [645, 86], [690, 34], [718, 38], [756, 45], [771, 51], [781, 44], [828, 38],
        [866, 39],
      ],
    },
  }],
  footer: [{
    light: "#c4e8ff",
    depth: .75,
    pause: 7000,
    crosses: [[511, 51], [292, 35], [637, 23], [393, 76], [479, 27], [351, 46]],
    dots: {
      "#d9e8ff": [
        [173, 19], [186, 34], [200, 35], [222, 42], [248, 26], [248, 43], [258, 60], [265, 28], [273, 42],
        [279, 29], [283, 40], [293, 24], [296, 46], [308, 32], [353, 82], [363, 31], [373, 58], [374, 95],
        [384, 47], [388, 36], [391, 23], [404, 28], [482, 69], [494, 65], [497, 47], [508, 80], [515, 63],
        [526, 89], [528, 26], [541, 43], [546, 22], [558, 61], [562, 86], [578, 58], [583, 77], [594, 37],
        [613, 49], [615, 62], [620, 97], [622, 25], [639, 71], [647, 59], [663, 51], [669, 30], [679, 53],
        [681, 35], [696, 73], [707, 66], [712, 29], [724, 72], [726, 59], [737, 28],
      ],
      "#171834": [
        [155, 26], [201, 24], [221, 23], [229, 32], [234, 47], [261, 45], [271, 20], [310, 20], [321, 46],
        [338, 22], [347, 37], [379, 79], [386, 59], [419, 21], [447, 29], [499, 36], [507, 24], [526, 57],
        [533, 35], [536, 69], [542, 82], [546, 67], [564, 44], [588, 24], [598, 48], [607, 25], [663, 20],
        [698, 34], [705, 46], [730, 40],
      ],
    },
  }],
};

function halo(color, radius) {
  const sprite = document.createElement("canvas");
  const size = sprite.width = sprite.height = 2 * radius + 1;
  const ctx = sprite.getContext("2d");
  ctx.fillStyle = color;
  for (let i = 0; i < size * size; i++) {
    const x = i % size;
    const y = floor(i / size);
    ctx.globalAlpha = max(0, 1 - hypot(x - radius, y - radius) / radius) ** 2;
    ctx.fillRect(x, y, 1, 1);
  }
  return sprite;
}

function cross(ctx, x, y, size, color) {
  ctx.fillStyle = color;
  ctx.fillRect(x, y - size - 1, 1, 2 * size + 3);
  ctx.fillRect(x - size, y, 2 * size + 1, 1);
}

export function shine(ctx, x, y) {
  cross(ctx, x, y, 1, "#ffd787");
  ctx.fillStyle = "#fff5d9";
  ctx.fillRect(x - 1, y - 1, 3, 3);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(x, y - 2, 1, 5);
}

function plant({ light, depth, pause, crosses, dots }) {
  const flare = halo(light, 9);
  const stars = Object.entries(dots)
    .flatMap(([color, spots]) => spots.map(([x, y]) => ({ color, x, y })))
    .map((star, i) => ({
      ...star,
      pace: (3000 + 6000 * (i * .6635 % 1)) / (2 * PI),
      phase: 2 * PI * (i * .8521 % 1),
      reach: depth * (.5 + .5 * (i * .618 % 1)),
    }));

  return function shimmer(ctx, time, strength) {
    for (const [i, { color, x, y, pace, phase, reach }] of stars.entries()) {
      const breath = time / pace + phase;
      ctx.fillStyle = color;
      ctx.globalAlpha = strength * reach * (.5 + .5 * sin(breath)) * (.62 + .38 * sin(breath * .37 + i));
      ctx.fillRect(x, y, 1, 1);
    }
    const turn = floor(time / pause) + .5;
    const age = (time % pause - turn * .7549 % 1 * (pause - 1800)) / 1800;
    if (age <= 0 || age >= 1) return;
    const [x, y] = crosses[floor(turn * .618 % 1 * crosses.length)];
    const level = strength * sin(PI * age ** .6) ** 2;
    ctx.globalCompositeOperation = "lighter";
    ctx.globalAlpha = level * .28;
    ctx.drawImage(flare, x - 9, y - 9);
    ctx.globalCompositeOperation = "source-over";
    ctx.globalAlpha = level * .3;
    for (let size = 3; size > 0; size--) cross(ctx, x, y, size, light);
  };
}

function wishingStar() {
  const flare = halo("#ffcf80", 17);

  return function glow(ctx, time, strength) {
    const level = .5 + .5 * sin(time / 1020);
    ctx.globalCompositeOperation = "lighter";
    ctx.globalAlpha = strength * (.13 + .19 * level);
    ctx.drawImage(flare, 643, 55);
    ctx.globalCompositeOperation = "source-over";
    ctx.globalAlpha = strength * .45;
    for (let size = 5; size > 1; size--) cross(ctx, 660, 72, size, "#ffd787");
    ctx.globalAlpha = strength * (.35 + .3 * level);
    ctx.fillStyle = "#ffe9b8";
    for (const x of [658, 662]) {
      for (const y of [70, 74]) ctx.fillRect(x, y, 1, 1);
    }
    ctx.globalAlpha = strength;
    shine(ctx, 660, 72);
  };
}

export function createStars(scene) {
  const [dusk, dark = dusk] = skies[scene].map(plant);
  const wish = scene === "hero" ? wishingStar() : null;
  let risen = 0;

  return function draw(ctx, time, moving, night = 1) {
    risen = moving ? max(risen, min(1, time / 1200)) : 1;
    if (night < 1) dusk(ctx, time, risen * (1 - night));
    if (night > 0) dark(ctx, time, risen * night);
    wish?.(ctx, time, risen);
    ctx.globalAlpha = 1;
  };
}
