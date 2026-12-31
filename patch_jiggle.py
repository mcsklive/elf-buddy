#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Give nuzzle, dizzy and gift a real trigger instead of leaving them as art.

  nuzzle  = the pointer wiggles side to side a few times (gentle)
  dizzy   = the pointer is shaken hard: more reversals, more travel
  gift    = a mouse button is held down without moving for a moment

The recogniser is a separate class (Jiggle) that takes (time, dx, dy) so it can be
tested without a mouse. A straight fast move across the screen - the normal way to
work - never fires either trick, because a reversal only counts after the pointer
has actually travelled a leg in the opposite direction. Anchored patch: it fails
loudly if the source moved.
"""
import io

P = "ElfBuddy/ElfBuddy.py"
s = io.open(P, encoding="utf-8").read()
done = []


def sub(old, new, tag):
    global s
    if s.count(old) != 1:
        raise SystemExit("ANCHOR PROBLEM (%d matches): %s" % (s.count(old), tag))
    s = s.replace(old, new, 1)
    done.append(tag)


# ----------------------------------------------------------------- Jiggle
sub("""# --------------------------------------------------------------------------
# The widget
# --------------------------------------------------------------------------
class Buddy:""",
    '''# --------------------------------------------------------------------------
# pointer sway: wiggling vs shaking
# --------------------------------------------------------------------------
class Jiggle(object):
    """Counts direction reversals of the pointer inside a short time window.

    add(t, sx, sy) -> 0 nothing, 1 a gentle wiggle, 2 a hard shake.

    Hysteresis rather than raw jitter: a reversal only counts once the pointer has
    come back ``leg_px`` from the furthest point it reached, so shaking the mouse at
    the edge of the screen is ignored and one long straight sweep (the normal way to
    cross a wide desktop) never counts as a shake at all.
    """

    def __init__(self, leg_px=12.0, window=0.9, wiggle=3, shake=5, travel=260.0):
        self.leg_px = float(leg_px)      # px of travel that makes a real leg
        self.window = float(window)      # seconds to remember reversals
        self.wiggle = int(wiggle)        # reversals for nuzzle
        self.shake = int(shake)          # reversals for dizzy
        self.travel = float(travel)      # px moved for dizzy on fewer, longer legs
        self.x = 0.0
        self.last = None
        self.mode = 0                    # +1 going right, -1 going left
        self.hits = []                   # reversal times
        self.moves = []                  # (t, distance) samples

    def reset(self):
        self.last = None
        self.mode = 0
        self.hits = []
        self.moves = []

    def _trim(self, t):
        cut = t - self.window
        self.hits = [h for h in self.hits if h >= cut]
        self.moves = [m for m in self.moves if m[0] >= cut]

    def add(self, t, sx, sy):
        mag = (sx * sx + sy * sy) ** 0.5
        self.x += sx
        self._trim(t)
        if self.last is None:
            self.last = self.x
        if mag >= 2.0:
            self.moves.append((t, mag))
        step = self.x - self.last
        if step >= self.leg_px:
            if self.mode == -1:
                self.hits.append(t)      # came back up after a leg to the left
                self.mode = 1
            elif self.mode >= 0:
                self.mode = 1            # just a longer leg the same way
            self.last = self.x
        elif step <= -self.leg_px:
            if self.mode == 1:
                self.hits.append(t)
                self.mode = -1
            elif self.mode <= 0:
                self.mode = -1
            self.last = self.x
        n = len(self.hits)
        gone = sum(m for _, m in self.moves)
        if n >= self.shake:
            return 2                                   # turned around a lot
        if n >= self.wiggle and gone >= self.travel:
            return 2                                   # fewer turns, but long sweeps
        if n >= self.wiggle:
            return 1                                   # a gentle side to side
        return 0
    # (the class body above is what lands in ElfBuddy.py)
''', "jiggle-class")

# ------------------------------------------------------------ new attributes
sub("""    KEYPAD = 30                      # ms between animation ticks
    RUN_PX = 26                      # pointer travel per tick that counts as running""",
    """    KEYPAD = 30                      # ms between animation ticks
    RUN_PX = 26                      # pointer travel per tick that counts as running
    HOLD_SECS = 1.2                  # button held without moving -> he offers a gift
    HOLD_LOCK = 6.0                  # and that only once every so often""", "class-attrs")

sub("""        self.double = False
        self.anim = None""",
    """        self.double = False
        self.anim = None
        self.jiggle = Jiggle()       # pointer sway -> nuzzle / dizzy
        self.hold_since = None       # button down without moving -> gift
        self.trick_lock = 0          # tick number before another sway trick may fire""",
    "init-attrs")

# --------------------------------------------------------------- the samples
sub("""        x, y = p
        if self.last_pos is None:
            dx = 0.0
        else:
            dx = ((x - self.last_pos[0]) ** 2 + (y - self.last_pos[1]) ** 2) ** 0.5
        self.last_pos = (x, y)""",
    """        x, y = p
        if self.last_pos is None:
            dx = 0.0
            sx = sy = 0.0
        else:
            sx = x - self.last_pos[0]
            sy = y - self.last_pos[1]
            dx = (sx * sx + sy * sy) ** 0.5
        self.last_pos = (x, y)""", "step-samples")

# ------------------------------------------------------------- fire the tricks
sub("""        dragging = down and dx > 1
        moving_fast = dx > self.RUN_PX""",
    """        # ---- sway tricks: nuzzle for a light wiggle, dizzy for a hard shake ----
        now = self.t * self.KEYPAD / 1000.0
        if down:
            self.jiggle.reset()      # dragging is a push, not a shake
        else:
            sway = self.jiggle.add(now, sx, sy)
            if sway and self.t >= self.trick_lock:
                self.trick_lock = self.t + int((1600 if sway == 2 else 1200) / self.KEYPAD)
                self.jiggle.reset()
                if sway == 2:
                    log("TRICK: dizzy -- you shook the pointer hard")
                    self.bump("dizzy", 1.6)
                else:
                    log("TRICK: nuzzle -- you wiggled the pointer side to side")
                    self.bump("nuzzle", 1.1)
                return

        # ---- press and hold without moving: he offers the gift ----
        if down and dx <= 2:
            if self.hold_since is None:
                self.hold_since = self.t
            elif (self.t - self.hold_since) * self.KEYPAD / 1000.0 >= self.HOLD_SECS \\
                    and self.t >= self.trick_lock:
                self.trick_lock = self.t + int(self.HOLD_LOCK * 1000 / self.KEYPAD)
                self.hold_since = None
                log("TRICK: gift -- you held the button without moving")
                self.bump("gift", 1.4)
        else:
            self.hold_since = None

        dragging = down and dx > 1
        moving_fast = dx > self.RUN_PX""", "step-fire")

io.open(P, "w", encoding="utf-8").write(s)
print("patched:", ", ".join(done))
