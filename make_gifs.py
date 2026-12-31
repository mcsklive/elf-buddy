#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the walking and jumping GIFs from the pack's pose files.

Nothing is redrawn: one pose per key, animated with the classic squash-and-
stretch toolkit (bob, tilt, scale, flip, ground shadow).

    ElfBuddy_walk.gif   walks to the right edge, turns, walks back, loops
    ElfBuddy_jump.gif   cheer.png crouches -> jump.png flies -> cheer.png lands

Transparency is done by hand. Pillow will not keep an RGBA alpha channel in a
GIF, so each frame is flattened onto a magenta key and the palette index that
holds that key is marked transparent (the artwork contains no magenta at all,
which the keying check already proved, so no holes can appear inside the elf).

Run:  python3 output/pack/make_gifs.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw

PACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ElfBuddy")
POSES = os.path.join(PACK, "poses")
OUT = os.path.dirname(os.path.abspath(__file__))
KEY = (255, 0, 255)          # chroma key, same colour used to key the poses


def pose(name):
    return Image.open(os.path.join(POSES, name)).convert("RGBA")


def fit(im, h):
    return im.resize((max(1, int(round(im.width * h / float(im.height)))), h),
                     Image.LANCZOS)


def stamp(canvas, sprite, cx, foot_y, dx=0, dy=0, angle=0.0, sx=1.0, sy=1.0,
          flip=False):
    art = sprite.transpose(Image.FLIP_LEFT_RIGHT) if flip else sprite
    if (sx, sy) != (1.0, 1.0):
        art = art.resize((max(1, int(art.width * sx)), max(1, int(art.height * sy))),
                         Image.LANCZOS)
    if angle:
        art = art.rotate(angle, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(art, (int(cx - art.width / 2 + dx),
                                 int(foot_y - art.height + dy)))


def shadow(canvas, cx, ground_y, w, alpha):
    d = ImageDraw.Draw(canvas, "RGBA")
    for ww, hh, a in ((w, w * 0.26, 0.42), (w * 0.70, w * 0.19, 0.34),
                      (w * 0.42, w * 0.12, 0.24)):
        d.ellipse([cx - ww / 2, ground_y - hh / 2, cx + ww / 2, ground_y + hh / 2],
                  fill=(28, 28, 38, int(alpha * a)))


def key_frame(rgba):
    """RGBA -> palette image whose magenta-key index is flagged transparent."""
    flat = Image.new("RGBA", rgba.size, KEY + (255,))
    flat.alpha_composite(rgba)
    p = flat.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255,
                                    dither=Image.FLOYDSTEINBERG)
    pal = np.array(p.getpalette()[:255 * 3], dtype=int).reshape(-1, 3)
    idx = int(np.argmin(((pal - np.array(KEY)) ** 2).sum(axis=1)))
    p.putpalette(p.getpalette()[:255 * 3] + list(KEY))   # index 255 = key colour
    p.info["transparency"] = idx
    return p, idx


def save_gif(path, frames, durations):
    first, rest = frames[0], frames[1:]
    first.save(path, save_all=True, append_images=rest, duration=durations,
               loop=0, disposal=2, optimize=False)
    return path


# ---------------------------------------------------------------- walk cycle --
def build_walk(path):
    sprite = fit(pose("walk.png"), 190)
    W, H = 300, 250
    ground, edge = H - 22, 58
    frames = []

    def leg(xs, flip):
        for i, x in enumerate(xs):
            f = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            step = i % 3                        # 3-frame stride
            bob = (0, -7, -4)[step]
            tilt = (2.5, 0, -2.5)[step]
            sx = (1.03, 1.0, 0.97)[step]
            shadow(f, x, ground, int(sprite.width * 0.60), 150)
            stamp(f, sprite, x, ground, dy=bob, angle=tilt, sx=sx, sy=2.0 - sx,
                  flip=flip)
            frames.append(f)

    right = [int(edge + i * ((W - edge - edge) / 8.0)) for i in range(9)]
    turn_r = [W - edge + 12]                    # pause while he spins round
    left = [int(W - edge - i * ((W - edge - edge) / 8.0)) for i in range(9)]
    turn_l = [edge - 12]
    leg(right, False)
    for x in turn_r:                            # facing right, flat frame
        f = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shadow(f, x, ground, int(sprite.width * 0.60), 150)
        stamp(f, sprite, x, ground, sy=0.96, sx=1.04)
        frames.append(f)
    leg(list(reversed(left)), True)
    for x in turn_l:
        f = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shadow(f, x, ground, int(sprite.width * 0.60), 150)
        stamp(f, sprite, x, ground, sy=0.96, sx=1.04, flip=True)
        frames.append(f)
    keyed, idx = zip(*[key_frame(f) for f in frames])
    return save_gif(path, list(keyed), [90] * len(keyed)), len(keyed), idx[0]


# ---------------------------------------------------------------- jump cycle --
KEYS = [   # pose, dy, sy, sx, ms, shadow scale
    ("cheer.png",   0, 1.00, 1.00, 120, 1.00),   # stand
    ("cheer.png",   7, 0.84, 1.14,  70, 1.10),   # anticipation
    ("cheer.png",   3, 0.90, 1.08,  60, 1.05),
    ("jump.png", -26, 1.10, 0.92,  70, 0.70),   # launch, stretched
    ("jump.png", -76, 1.06, 0.96,  85, 0.50),   # rising
    ("jump.png", -98, 1.00, 1.00, 115, 0.42),   # apex hang time
    ("jump.png", -66, 1.04, 0.97,  85, 0.55),   # falling
    ("jump.png", -18, 1.12, 0.90,  70, 0.75),
    ("cheer.png",  11, 0.80, 1.18,  85, 1.15),   # landing squash
    ("cheer.png",   4, 0.94, 1.06,  70, 1.05),
    ("cheer.png",   0, 1.00, 1.00, 150, 1.00),   # settle
]


def build_jump(path, loops=2):
    ground_art = fit(pose("cheer.png"), 190)
    air_art = fit(pose("jump.png"), 190)
    W, H = 240, 330
    ground, cx = H - 20, W / 2
    frames, durs = [], []
    for _ in range(loops):
        for i, (name, dy, sy, sx, ms, sh) in enumerate(KEYS):
            f = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            shadow(f, cx, ground, int(ground_art.width * 0.58 * sh), 165)
            stamp(f, air_art if name == "jump.png" else ground_art,
                  cx, ground, dy=dy, sx=sx, sy=sy,
                  angle=(-4 if name == "jump.png" and dy < -60 else
                         4 if name == "jump.png" and dy > -60 and dy < 0 else 0))
            frames.append(f)
            durs.append(ms)
    keyed, idx = zip(*[key_frame(f) for f in frames])
    return save_gif(path, list(keyed), durs), len(keyed), idx[0]


def main():
    for build, name in ((build_walk, "ElfBuddy_walk.gif"),
                        (build_jump, "ElfBuddy_jump.gif")):
        path, n, idx = build(os.path.join(OUT, name))
        print("wrote %-20s %2d frames, transparent index %d, %s bytes"
              % (name, n, idx, f'{os.path.getsize(path):,}'))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
