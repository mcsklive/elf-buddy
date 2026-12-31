#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The picture that belongs on the 1.4.1 release page.

For each fixed pose, four tiles in a row: 1.4.0 over white, 1.4.0 over red, 1.4.1 over white,
1.4.1 over red. The red row is the point. A leftover ring from a bad cut is the colour of the
paper, which is white, so on a white background even a bad fix looks perfectly clean - that is
exactly how the 1.4.0 ghost got past an earlier look. On red, anything that should have been
deleted, or any edge that was painted instead of cut, shows up immediately.
"""
import os
import subprocess

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PACK_ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "elfbuddy-repo" else ROOT


def reference_140(tag):
    """The pose exactly as 1.4.0 published it, read out of git."""
    path = "/tmp/pose_140_%s.png" % tag
    if not os.path.isfile(path):
        r = subprocess.run(["git", "-C", os.path.join(PACK_ROOT, "elfbuddy-repo"), "show",
                            "v1.4.0:ElfBuddy/poses/%s.png" % tag], capture_output=True)
        assert r.returncode == 0, "cannot read the 1.4.0 pose from git: %s" % r.stderr[:200]
        open(path, "wb").write(r.stdout)
    return path
PACK = os.path.join(ROOT, "output", "pack", "ElfBuddy", "poses")
H = 430
MARGIN = 16
LABEL = 30
BACKS = [("white", (255, 255, 255)), ("red", (220, 30, 30))]
TAGS = ("dizzy", "lie")


def tile(path, back, w):
    """Fit the pose inside a w x H box. Scaling by width alone would let a narrow
    pose overflow the box and clip his hat off, which is a bug in this picture, not
    in the artwork - so take whichever axis is the tighter constraint."""
    im = Image.open(path).convert("RGBA")
    sc = min(w / im.width, H / im.height)
    im = im.resize((max(1, int(round(im.width * sc))), max(1, int(round(im.height * sc)))),
                   Image.LANCZOS)
    out = Image.new("RGBA", (w, H), back + (255,))
    out.alpha_composite(im, ((w - im.width) // 2, H - im.height))
    assert im.width <= w and im.height <= H, "tile overflowed its box"
    return out


def main():
    rows = []
    for tag in TAGS:
        old = reference_140(tag)
        new = os.path.join(PACK, tag + ".png")
        for p in (old, new):
            assert os.path.isfile(p), "missing %s - the 1.4.0 art is read with git show" % p
        w = 300
        cells = []
        for src, label in ((old, "1.4.0"), (new, "1.4.1")):
            ow, oh = Image.open(src).size
            for name, col in BACKS:
                cells.append((tile(src, col, w), "%s  on %s  %dx%d px" % (label, name, ow, oh)))
        row = Image.new("RGBA", (MARGIN + (w + MARGIN) * len(cells), LABEL * 2 + H + MARGIN * 2),
                        (40, 40, 46, 255))
        d = ImageDraw.Draw(row)
        d.text((MARGIN, 6), tag.upper() + "   the second elf hat, and its absence",
               fill=(255, 255, 255, 255))
        x = MARGIN
        for im, lab in cells:
            d.text((x, LABEL + H + 10), lab, fill=(210, 210, 215, 255))
            row.alpha_composite(im, (x, LABEL))
            x += w + MARGIN
        rows.append(row)
    out = Image.new("RGBA", (max(r.width for r in rows), sum(r.height for r in rows) + 8),
                    (40, 40, 46, 255))
    y = 0
    for r in rows:
        out.alpha_composite(r, (0, y))
        y += r.height + 8
    p = os.path.join(ROOT, "work", "release_141_preview.png")
    out.convert("RGB").save(p)
    print("wrote %s  %dx%d  %d bytes" % (p, out.width, out.height, os.path.getsize(p)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
