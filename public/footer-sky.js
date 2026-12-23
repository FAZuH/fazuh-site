export const skyArt = "art/footer/sky.webp";

const width = 864;
const roofs = 168;
const ceiling = 152;
const moonlit = { x: 217, width: 460 };
const banks = [
  { row: 392, span: 1008, height: 92, top: 60, speed: 1.5 },
  { row: 668, span: 1104, height: 94, top: 58, speed: 2.2 },
  { row: 950, span: 1200, height: 100, top: 52, speed: 3 },
  { row: 1250, span: 1344, height: 78, top: 18, speed: 5 },
];

function surface(width, height) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  return canvas.getContext("2d");
}

// Every bank is painted three times: in the dark, lit from its left, lit from its right.
// The lit ones show only near the moon, so a cloud changes as it drifts through the light.
export function createSky(sheet) {
  const scene = surface(width, ceiling);
  const glow = surface(moonlit.width, ceiling);
  let painted = "";

  function drift(target, light, offsets, left) {
    for (const [i, { row, span, height, top }] of banks.entries()) {
      for (let x = -offsets[i] - left; x < target.canvas.width; x += span) {
        target.drawImage(sheet, 0, row + light * height, span, height, x, top, span, height);
      }
    }
  }

  function back(ctx) {
    ctx.drawImage(sheet, 0, 0, width, roofs, 0, 0, width, roofs);
  }

  function clouds(ctx, time) {
    const offsets = banks.map(({ span, speed }) => Math.floor(time / 1000 * speed) % span);
    if (offsets.join() !== painted) {
      painted = offsets.join();
      scene.clearRect(0, 0, width, ceiling);
      drift(scene, 0, offsets, 0);
      for (const light of [1, 2]) {
        glow.globalCompositeOperation = "source-over";
        glow.clearRect(0, 0, moonlit.width, ceiling);
        drift(glow, light, offsets, moonlit.x);
        glow.globalCompositeOperation = "destination-in";
        glow.drawImage(sheet, width, (light - 1) * ceiling, moonlit.width, ceiling, 0, 0, moonlit.width, ceiling);
        scene.drawImage(glow.canvas, moonlit.x, 0);
      }
    }
    ctx.drawImage(scene.canvas, 0, 0);
  }

  function city(ctx) {
    ctx.drawImage(sheet, 0, roofs, width, 224, 0, 0, width, 224);
  }

  return { back, clouds, city };
}
