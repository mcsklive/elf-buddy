#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prove the new sway tricks fire on a real pointer, and that gift fires when a
mouse button is held without moving. Run under Xvfb:

    xvfb-run -a python3 output/pack/live_sway_probe.py

nuzzle / dizzy use the real xdotool pointer, so nothing about the detection is
mocked. gift needs a pressed button, which only Windows reports (GetAsyncKeyState),
so that one part drives step() with the button state faked and the pointer still
tracked for real.
"""
import importlib.util
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "ElfBuddy")
LOG = os.path.join(APP, "elfbuddy.log")


def move(dx, dy=0):
    subprocess.run(["xdotool", "mousemove_relative", "--", str(dx), str(dy)],
                   capture_output=True)


def wiggle(root, legs, step_px, gap):
    """Move the real pointer back and forth. Tk has to be pumped between the steps,
    otherwise the app gets no tick while the mouse moves and sees nothing."""
    for _ in range(legs):
        move(step_px)
        _pump(root, gap)
        move(-step_px)
        _pump(root, gap)


def tail():
    try:
        return open(LOG, encoding="utf-8").read()
    except OSError:
        return ""


def main():
    for junk in ("elfbuddy.log", "elfbuddy_state.json", "elfbuddy.pid"):
        p = os.path.join(APP, junk)
        if os.path.exists(p):
            os.remove(p)
    spec = importlib.util.spec_from_file_location("eb", os.path.join(APP, "ElfBuddy.py"))
    eb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(eb)

    import tkinter as tk
    root = tk.Tk()
    buddy = eb.Buddy(root, eb.load_settings())
    pump = lambda secs: _pump(root, secs)

    fails = []
    print("pointer starts at", buddy.pointer())

    # ---- nuzzle: a few gentle legs of about 15 px ----
    wiggle(root, 5, 15, 0.035)
    pump(0.35)
    print("after a gentle wiggle  state =", buddy.state)
    if "TRICK: nuzzle" not in tail():
        fails.append("nuzzle never fired on a real wiggle")

    # ---- dizzy: fast, wide, repeated ----
    time.sleep(1.6)                            # let the cooldown pass
    wiggle(root, 10, 45, 0.012)
    pump(0.3)
    print("after a hard shake     state =", buddy.state)
    if "TRICK: dizzy" not in tail():
        fails.append("dizzy never fired on a real shake")

    # ---- normal work must NOT upset him: one long straight sweep each way ----
    time.sleep(2.2)
    before = tail().count("TRICK:")
    for _ in range(4):
        move(320)
        _pump(root, 0.06)
        move(-320)
        _pump(root, 0.06)
    pump(0.3)
    after = tail().count("TRICK:")
    print("sweeping across the screen added %d trick line(s) (want 0)" % (after - before))
    if after != before:
        fails.append("a straight sweep was mistaken for a shake")

    # ---- gift: button held, pointer still (only Windows reports a real press) ----
    time.sleep(2.2)
    eb.global_click = lambda: True             # the pointer is still, the button down
    buddy.last_pos = buddy.pointer()
    t0 = time.time()
    while time.time() - t0 < 2.0:
        pump(0.05)
    print("after holding still    state =", buddy.state)
    if "TRICK: gift" not in tail():
        fails.append("gift never fired while the button was held")
    eb.global_click = lambda: False
    root.destroy()

    print("---- log ----")
    for line in tail().splitlines():
        if "TRICK" in line or "START" in line:
            print(line)
    if fails:
        print("LIVE SWAY PROBE FAILED")
        for f in fails:
            print("   ", f)
        return 1
    print("LIVE SWAY PROBE PASSED")
    return 0


def _pump(root, secs):
    end = time.time() + secs
    while time.time() < end:
        root.update()
        time.sleep(0.01)


if __name__ == "__main__":
    raise SystemExit(main())
