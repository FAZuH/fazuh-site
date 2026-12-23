"""Scenery behind the four chapters, and the masks that dissolve the edges of their art."""

import json
from math import hypot, sin

import dusk
import night
import strait
import wall
from kit import ROOT, Image, save, threshold


def edge(w, h, left, top, right, bottom):
    """Opaque in the middle, dithered away towards each side, the corners first."""
    mask = Image.new("RGBA", (w, h))
    pixels = mask.load()
    for y in range(h):
        for x in range(w):
            across = max(0, 1 - x / left if left else 0, 1 - (w - 1 - x) / right if right else 0)
            down = max(0, 1 - y / top if top else 0, 1 - (h - 1 - y) / bottom if bottom else 0)
            ragged = 0.16 * sin(x / 7 + y / 19) * sin(y / 6 - x / 23)
            if 1.12 - hypot(across, down) + (ragged if across or down else 0) > threshold(x, y):
                pixels[x, y] = (0, 0, 0, 255)
    return mask


def points():
    """Where things are in the art, for scenery.js to animate."""
    x, y = night.CAT
    data = {
        "cable": strait.CABLE,
        "bulbs": night.bulbs(),
        "sleeper": {"stars": [(x + u, y + v) for u, v in night.STARS], "lines": night.LINES},
    }
    lines = ["// Written by art-src/scenery/backdrops.py."]
    lines += [f"export const {name} = {json.dumps(value)};" for name, value in data.items()]
    (ROOT / "public/scenery-data.js").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    for name, image in {
        "dusk": dusk.strip(),
        "clouds": dusk.drift(),
        "strait": strait.strip(),
        "bricks": wall.tile(),
        "risers": wall.risers(),
        "girder": wall.girder(),
        "bench": wall.bench(),
        "gears": wall.sheet(),
        "haze": night.haze(),
        "stars": night.stars(),
        "festoon": night.festoon(),
        "constellation": night.constellation(),
        "edge-projects": edge(280, 204, 15, 8, 11, 17),
        "edge-lab": edge(280, 280, 17, 17, 17, 17),
        "edge-agents": edge(528, 220, 17, 14, 17, 0),
        "edge-about": edge(240, 216, 14, 14, 14, 14),
    }.items():
        save(image, name)
    points()
