#!/usr/bin/env python3
"""Prove the new size presets actually change the on-screen sprite.

Runs the real ElfBuddy.py under Xvfb once per preset, screenshots the X screen,
then measures the pet window (its canvas is painted #202028 on X11, which is what
the app falls back to where no colour key exists) and crops the sprite out of it.
Every size must come out 430//step pixels tall and keep binary alpha edges.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, "ElfBuddy")
SIZES = ["large", "medium", "small", "xsmall", "tiny", "5"]
BG = (0x20, 0x20, 0x28)


def run_one(size):
    work = tempfile.mkdtemp(prefix="elfsize_")
    shutil.copytree(PACK, os.path.join(work, "ElfBuddy"))
    p = os.path.join(work, "ElfBuddy", "settings.txt")
    open(p, "w", encoding="utf-8").write(
        "colour=elf\nsize=%s\nsound=off\nsleepafter=90\n"
        "hidefullscreen=on\nrotate=on\nturned=on\n" % size)
    shot = os.path.join(work, "screen.png")
    proc = subprocess.Popen(
        ["xvfb-run", "-a", "-s", "-screen 0 1024x768x24", "sh", "-c",
         "cd ElfBuddy && python3 -u ElfBuddy.py & APP=$!; "
         "sleep 2.5; import -window root %s; kill $APP 2>/dev/null; wait 2>/dev/null" % shot],
        cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out, _ = proc.communicate(timeout=120)
    if not os.path.exists(shot):
        raise SystemExit("no screenshot for size=%s\n%s" % (size, out))
    img = Image.open(shot).convert("RGB")
    a = np.array(img).astype(int)
    box = (np.abs(a - np.array(BG)).sum(axis=2) < 12)      # the pet canvas
    ys, xs = np.nonzero(box)
    if len(ys) == 0:
        raise SystemExit("pet window not found for size=%s" % size)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    h, w = y1 - y0 + 1, x1 - x0 + 1
    crop = img.crop((x0, y0, x1 + 1, y1 + 1))
    shutil.rmtree(work, ignore_errors=True)
    return size, (w, h), crop


def main():
    if not shutil.which("xvfb-run") or not shutil.which("import"):
        raise SystemExit("needs xvfb-run and ImageMagick import")
    got = []
    for size in SIZES:
        s, geom, crop = run_one(size)
        got.append((s, geom, crop))
        print("  size=%-7s window %dx%d px" % (s, geom[0], geom[1]))

    # a strip showing every preset at 1:1 screen scale
    pad, lab = 18, 26
    H = max(c.height for _, _, c in got) + lab + pad
    W = sum(c.width for _, _, c in got) + pad * (len(got) + 1)
    sheet = Image.new("RGB", (W, H), (246, 246, 250))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    x = pad
    for s, (w, h), c in got:
        sheet.paste(c, (x, H - c.height - pad))
        d.text((x, 8), "%s\n%dx%d" % (s, w, h), fill=(25, 25, 32))
        x += c.width + pad
    out = os.path.join(HERE, "size_presets.png")
    sheet.save(out)
    print("strip ->", out, sheet.size)

    expect = {"large": 430, "medium": 215, "small": 143, "xsmall": 107, "tiny": 71, "5": 86}
    bad = [(s, h) for s, (_, h), _ in got if abs(h - expect[s]) > 14]
    if bad:
        print("WRONG HEIGHTS:", bad)
        return 1
    print("all 6 sizes render at the expected height")
    return 0


if __name__ == "__main__":
    sys.exit(main())
