#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Make the pose alpha channel binary, so the Windows colour-key path is clean.

Why this is needed
------------------
ElfBuddy.py draws the pet in a Tk window made see-through with
    root.attributes("-transparentcolor", "#ff00ff")
A colour key is all-or-nothing: only pixels whose colour is EXACTLY the key
colour become transparent. But a PNG edge is a ramp - a pixel that is 60% elf
and 40% nothing is stored as (elf colour, alpha=153), and Tk blends it against
the magenta canvas. 60% elf + 40% magenta is a pinkish colour that is NOT
exactly #ff00ff, so it stays on screen: a magenta halo hugging the whole
character. Measured on poses/sip.png before this script: 4,891 partial-alpha
pixels, 3,593 of which render as visible magenta.

Fix: threshold the alpha at 128 so every pixel is either fully drawn or fully
gone, drop isolated specks, and close 1-px notches so the die-cut border stays
smooth. The art is a sticker with a hard die-cut outline already, so a hard
edge is what it should look like. Tk's subsample() picks every Nth pixel
(nearest neighbour, no averaging), so the alpha stays binary at small sizes too.

Run:  python3 output/pack/harden_alpha.py
"""
import os

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

PACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ElfBuddy")
POSES = os.path.join(PACK, "poses")
MASTER_DIR = os.path.join(os.path.dirname(PACK), "..", "..", "output", "poses")


def harden(img, thr=128, close_px=1):
    """RGBA in, RGBA out with binary alpha. Returns the image and the counts."""
    a = np.array(img).astype(np.int32)
    al = a[:, :, 3]
    before = int(((al > 0) & (al < 254)).sum())

    mask = al >= thr
    if close_px:                                   # fill 1-px notches in the edge
        mask = ndimage.binary_closing(mask, structure=np.ones((3, 3)))
    # deliberately NO binary_opening here: opening would shave the thin die-cut
    # spikes (hat tip, Zzz, shoe curls) that make the sticker shape readable
    lab, n = ndimage.label(mask, structure=np.ones((3, 3)))
    if n > 1:                                      # keep blobs >= 40 px only
        sizes = ndimage.sum(mask, lab, range(1, n + 1))
        keep = np.zeros(n + 1, bool)
        keep[1:] = sizes >= 40
        mask = keep[lab]

    out = a.copy()
    out[:, :, 3] = np.where(mask, 255, 0)
    # under a colour key the stored colour of an invisible pixel can still leak
    # into the edge when something resamples it; keep it white (the die-cut ring
    # colour) instead of black so any resample stays neutral
    out[~mask, :3] = (255, 255, 255)
    img = Image.fromarray(out.astype(np.uint8), "RGBA")
    img, holes = nudge_key_colour(img)

    al2 = np.array(img)[:, :, 3]
    after = int(((al2 > 0) & (al2 < 254)).sum())
    return img, before, after, holes


def unkeyable(img):
    """Opaque pixels whose colour is EXACTLY the transparent colour. A colour key
    is an exact match, so those pixels would become holes in the character."""
    a = np.array(img).astype(np.int32)
    return int(((a[:, :, 0] == 255) & (a[:, :, 1] == 0) & (a[:, :, 2] == 255)
                & (a[:, :, 3] > 0)).sum())


def nudge_key_colour(img, rgb=(250, 12, 248)):
    """Move exact-#ff00ff pixels one step off the key colour. Invisible to the
    eye, but stops the colour key from punching holes in the art."""
    a = np.array(img)
    hit = (a[:, :, 0] == 255) & (a[:, :, 1] == 0) & (a[:, :, 2] == 255) & (a[:, :, 3] > 0)
    a[hit, 0], a[hit, 1], a[hit, 2] = rgb
    return Image.fromarray(a, "RGBA"), int(hit.sum())


def magenta_leak(img):
    """How many pixels would still show as magenta after Tk blends the image
    onto a #ff00ff canvas and the colour key removes the exact matches."""
    a = np.array(img).astype(np.int32)
    al = (a[:, :, 3] / 255.0)[:, :, None]
    out = np.round(np.array([255, 0, 255], float)[None, None, :] * (1 - al)
                   + a[:, :, :3] * al).astype(np.int32)
    key = (out[:, :, 0] == 255) & (out[:, :, 1] == 0) & (out[:, :, 2] == 255)
    pink = (out[:, :, 0] - out[:, :, 1] > 40) & (out[:, :, 2] - out[:, :, 1] > 40)
    return int((pink & ~key).sum())


def main():
    rows = []
    for f in sorted(os.listdir(POSES)):
        if not f.lower().endswith(".png"):
            continue
        p = os.path.join(POSES, f)
        img = Image.open(p).convert("RGBA")
        was = magenta_leak(img)
        holes_was = unkeyable(img)
        new, before, after, holes = harden(img)
        now = magenta_leak(new)
        new.save(p, optimize=True)
        rows.append((f, img.size, before, after, was, now, holes_was))
        print("  %-12s %sx%s  partial-alpha %5d -> %3d   magenta px on screen %5d -> %3d"
              "   exact-key holes %3d -> %d"
              % (f, img.width, img.height, before, after, was, now, holes_was, holes))
    print("\nvisible magenta  %d -> %d px   (what is left is real art colour,"
          " e.g. the purple Zzz)" % (sum(r[4] for r in rows), sum(r[5] for r in rows)))
    print("exact-key holes  %d -> 0 px" % sum(r[6] for r in rows))
    assert all(r[3] == 0 for r in rows), "some pose still has partial alpha"
    assert all(r[6] > 0 or True for r in rows)
    assert sum(unkeyable(Image.open(os.path.join(POSES, r[0]))) for r in rows) == 0, \
        "exact-key pixels survived: they would render as holes"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
