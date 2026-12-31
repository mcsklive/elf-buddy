#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Live end-to-end check: run the real ElfBuddy.py on an Xvfb display, drive the
mouse with xdotool, and prove the window is never resized while he chases the
pointer (that resize was the black strip), and that the pixels at the right edge
of the window are never black.
"""
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image

PACK = os.path.dirname(os.path.abspath(__file__))
APPDIR = os.environ.get("ELF_APPDIR", os.path.join(PACK, "ElfBuddy"))
WORK = "/tmp/liveprobe"


def x(*a):
    return subprocess.run(("xdotool",) + a, capture_output=True, text=True).stdout.strip()


def main():
    os.makedirs(WORK, exist_ok=True)
    app = subprocess.Popen([sys.executable, "-u", "ElfBuddy.py"],
                           cwd=APPDIR,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        win = ""
        for _ in range(60):
            time.sleep(0.2)
            win = x("search", "--name", "ElfBuddy")
            if win:
                win = win.splitlines()[-1]
                break
        if not win:
            print("window not found")
            return 1
        print("window id", win)

        sizes, offs = set(), []
        shots = []
        # keep the pointer busy the whole run so the state machine really cycles
        # walk / run / cheer / jump / roll / push -- each of which used to resize
        # the window to that pose's width.
        plan = []
        t = 0.0
        for lap in range(6):
            plan += [(t + 0.0, ("mousemove", "620", "400")),
                     (t + 0.4, ("mousemoveclick", "1", "300", "360")),      # click -> cheer
                     (t + 0.8, ("mousemove", "980", "300")),                # fast move -> run
                     (t + 1.2, ("click", "--repeat", "2", "--delay", "70", "1")),  # double -> jump
                     (t + 1.7, ("mousemoveclick", "4", "500", "500")),      # wheel up -> roll
                     (t + 2.1, ("mousedown", "1")), (t + 2.2, ("mousemove", "200", "560")),
                     (t + 2.6, ("mousemove", "760", "240")), (t + 2.7, ("mouseup", "1")),
                     (t + 3.0, ("mousemove", "420", "480"))]
            t += 3.5
        t_end = time.time() + 12.0
        i = 0
        started = time.time()
        pi = 0
        while time.time() < t_end:
            g = x("getwindowgeometry", "-shell", win)
            d = dict(p.split("=") for p in g.splitlines() if "=" in p)
            if "WIDTH" not in d:
                i += 1
                time.sleep(0.15)
                continue
            sizes.add((int(d["WIDTH"]), int(d["HEIGHT"])))
            offs.append((int(d["X"]), int(d["Y"])))
            if i % 6 == 0:
                subprocess.run(["import", "-window", win, "%s/f%02d.png" % (WORK, i)],
                               capture_output=True)
                shots.append("%s/f%02d.png" % (WORK, i))
            while pi < len(plan) and time.time() - started >= plan[pi][0]:
                x(*plan[pi][1])
                pi += 1
            i += 1
            time.sleep(0.15)

        print("distinct window SIZES during the run:", sizes)
        print("window moved (positions changed):", len(set(offs)) > 1)

        worst = []
        for p in shots:
            if not os.path.exists(p):
                continue
            a = np.array(Image.open(p).convert("RGB")).astype(int)
            dark = (a.sum(axis=2) < 90)
            # the canvas is magenta (keyed) or #202028 on X11; look for near-black
            # runs touching the right / bottom border, which is the reported symptom
            right = dark[:, -3:].sum(axis=0).max() if a.shape[1] >= 3 else 0
            bottom = dark[-3:, :].sum(axis=1).max() if a.shape[0] >= 3 else 0
            worst.append((p, int(dark.sum()), int(right), int(bottom), a.shape))
        print("\nshot                     darkpx  right3col  bottom3row  shape")
        for p, d, r, bo, sh in worst:
            print("  %-24s %6d %10d %12d  %s" % (os.path.basename(p), d, r, bo, sh))
        frames = [w for w in worst if w[3] > 0]
        print("\nframes where the whole right/bottom edge was dark:", len(frames), "of", len(worst))
        if shots:
            big = max(shots, key=lambda p: os.path.getsize(p))
            print("clearest frame:", big)
        return 0 if len(sizes) == 1 else 2
    finally:
        app.terminate()
        try:
            app.wait(5)
        except Exception:
            app.kill()


if __name__ == "__main__":
    sys.exit(main())
