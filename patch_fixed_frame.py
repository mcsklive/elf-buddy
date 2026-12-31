#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One-off patch: fixed-size window + a flip that actually works (Tk 8.6).

Reason, in short: the poses are 279-456 px wide, so the old show() resized the
whole window on every trick. On Windows an overrideredirect window using
-transparentcolor shows garbage (black) in the freshly exposed area for a frame
before the repaint -> the black strip on the right that flickered.
"""
import io
import re
import sys

P = "ElfBuddy.py"
src = io.open(P, encoding="utf-8").read()
done = []


def rep(old, new, tag):
    global src
    if old not in src:
        raise SystemExit("ANCHOR MISSING: " + tag)
    if src.count(old) > 1:
        raise SystemExit("ANCHOR AMBIGUOUS: " + tag)
    src = src.replace(old, new, 1)
    done.append(tag)


# 1. struct for reading PNG IHDR
rep("import os\nimport sys\nimport time\n",
    "import os\nimport struct\nimport sys\nimport time\n",
    "import struct")

# 2. png_dims helper
rep("def subsample_for(src_h, target_h):",
    'def png_dims(path):\n'
    '    """(width, height) from the PNG IHDR, so the window can be sized to the\n'
    '    widest pose without pushing every pose through Tk first."""\n'
    '    try:\n'
    '        with open(path, "rb") as fh:\n'
    '            head = fh.read(24)\n'
    '    except OSError:\n'
    '        return 0, 0\n'
    '    if head[:8] != b"\\x89PNG\\r\\n\\x1a\\n" or head[12:16] != b"IHDR":\n'
    '        return 0, 0\n'
    '    return tuple(int(v) for v in struct.unpack(">II", head[16:24]))\n'
    '\n'
    '\n'
    'def subsample_for(src_h, target_h):',
    "png_dims")

# 3. constructor state
rep('        self.canvas = tk.Canvas(root, bg=bg, highlightthickness=0, bd=0)\n'
    '        self.canvas.pack()\n'
    '        self.cache = {}\n'
    '        self.shown_state = None\n'
    '        self.show("hello")',
    '        self.canvas = tk.Canvas(root, bg=bg, highlightthickness=0, bd=0)\n'
    '        self.canvas.pack(fill="both", expand=True)\n'
    '        self.cache = {}\n'
    '        self.mirrors = {}\n'
    '        self.shown_state = None\n'
    '        self.shown_dir = 1\n'
    '        self.item = (0, 0, 0, 0)\n'
    '        self._frame = None\n'
    '        self._frame_step = None\n'
    '        self.place_window()\n'
    '        self.show("hello")',
    "constructor state")

# 4. bindings go through a hit test
rep('        self.canvas.bind("<Button-3>", self.popup)\n'
    '        self.canvas.bind("<Double-Button-1>", lambda e: self.bump("jump"))\n'
    '        self.canvas.bind("<Button-4>", lambda e: self.bump("roll"))\n'
    '        self.canvas.bind("<Button-5>", lambda e: self.bump("roll"))\n'
    '        self.canvas.bind("<MouseWheel>", lambda e: self.bump("roll"))',
    '        self.canvas.bind("<Button-3>", self.on_right)\n'
    '        self.canvas.bind("<Double-Button-1>", self.on_double)\n'
    '        for seq in ("<Button-4>", "<Button-5>", "<MouseWheel>"):\n'
    '            self.canvas.bind(seq, self.on_wheel)',
    "hit-tested bindings")

# 5. show() -> fixed frame, plus mirror/frame/draw
start = src.index("    def show(self, state):")
end = src.index("    def bump(self, state, hold=0.9):")
new_block = '''    def mirror(self, pose_file, img):
        """Tk cannot mirror an image item on a canvas - canvas scale does nothing
        to images - so the PhotoImage itself is flipped, one column per Tcl copy,
        and cached per pose. Measured: 0.06 s for a 228 px pose at medium,
        0.46 s at large. Once per pose, on the first time he faces left."""
        if pose_file not in self.mirrors:
            w, h = img.width(), img.height()
            out = self.tk.PhotoImage(width=w, height=h)
            dst, srcname = str(out), str(img)
            for x in range(w):
                out.tk.call(dst, "copy", srcname, "-from", w - 1 - x, 0, w - x, h,
                            "-to", x, 0)
            self.mirrors[pose_file] = out
        return self.mirrors[pose_file]

    def frame(self):
        """The window is ONE fixed box, big enough for the widest pose.

        This is the fix for the black strip that flashed at the right edge while
        the buddy moved or changed pose. The poses are 279-456 px wide, so the old
        show() grew and shrank the window on every trick change. Windows paints a
        freshly exposed area of an overrideredirect window one frame late, and with
        -transparentcolor that un-painted frame is not the key colour, so it shows
        up as black. A constant-size window never exposes anything new: a trick
        change only redraws the sprite inside it.
        """
        step = size_step(self.s["size"])
        if self._frame is None or self._frame_step != step:
            ws = []
            for f in sorted(set(POSE_FILES.values())):
                w, h = png_dims(os.path.join(POSES_DIR, f))
                if w:
                    ws.append(max(1, w // step))
            self._frame = (max(ws) if ws else POSE_HEIGHT, POSE_HEIGHT // step)
            self._frame_step = step
        return self._frame

    def place_window(self):
        fw, fh = self.frame()
        self.canvas.configure(width=fw, height=fh)
        self.root.geometry("%dx%d" % (fw, fh))

    def draw(self):
        """Put the current pose inside the fixed frame: centred sideways, feet on
        the bottom edge so he does not float when the poses differ in height."""
        fw, fh = self.frame()
        img = self.image(self.pose)
        if self.dir < 0 and on(self.s["rotate"]):
            img = self.mirror(self.pose, img)
        w, h = img.width(), img.height()
        x, y = (fw - w) // 2, fh - h
        self.canvas.delete("all")
        self.canvas.create_image(x, y, anchor="nw", image=img, tags="buddy")
        self.item = (x, y, x + w, y + h)

    def show(self, state):
        # redraw only when something really changed, so the tick loop stays cheap
        if state == self.shown_state and self.dir == self.shown_dir:
            return
        self.shown_state = state
        self.state = state
        self.pose = pose_for(state)
        self.shown_dir = self.dir
        self.draw()

'''
src = src[:start] + new_block + src[end:]
done.append("show/mirror/frame/draw")

# 6. apply_flip -> set_dir
start = src.index("    def apply_flip(self):")
end = src.index("    # -- pointer ---")
new_dir = '''    def set_dir(self, d):
        """Turn to face the way the pointer travels. Only acts when the direction
        actually changes: the old code called a flip on every 30 ms tick (which
        would have strobed the sprite) and used canvas.scale with the wrong number
        of arguments, so it threw, was swallowed, and he never turned at all."""
        if d == self.dir:
            return
        self.dir = d
        if self.dir != self.shown_dir:
            self.draw()
            self.shown_dir = self.dir

'''
src = src[:start] + new_dir + src[end:]
done.append("set_dir")

# 7. move_to centres the sprite; add hit + handlers
old_move = '''    def move_to(self, x, y):
        w = self.canvas.winfo_width() or 160
        h = self.canvas.winfo_height() or 160
        self.root.geometry("+%d+%d" % (int(x - w / 2), int(y - h * 0.55)))'''
new_move = '''    def move_to(self, x, y):
        """Keep the sprite - not the clear margin around it - on target."""
        fw, fh = self.frame()
        x0, y0, x1, y1 = self.item
        self.root.geometry("+%d+%d" % (int(x - fw / 2),
                                       int(y - (y0 + (y1 - y0) * 0.55))))

    def hit(self, event):
        """The fixed frame is wider than most poses, so input that lands in the
        invisible margin is ignored. The box used here is the drawn sprite, which
        is exactly the area the old tight window covered."""
        try:
            bb = self.canvas.bbox("buddy")
        except Exception:
            return True
        if not bb:
            return True
        return bb[0] <= event.x <= bb[2] and bb[1] <= event.y <= bb[3]

    def on_right(self, e):
        if self.hit(e):
            self.popup(e)

    def on_double(self, e):
        if self.hit(e):
            self.bump("jump")

    def on_wheel(self, e):
        if self.hit(e):
            self.bump("roll")'''
rep(old_move, new_move, "move_to + hit")

# 8. step(): flip only on a real direction change
rep('        if abs(ox) > 60:\n'
    '            self.dir = 1 if ox > 0 else -1\n'
    '            self.apply_flip()',
    '        if abs(ox) > 60:\n'
    '            self.set_dir(1 if ox > 0 else -1)',
    "step uses set_dir")

# 9. set_size rebuilds the frame
rep('    def set_size(self, v):\n'
    '        self.s["size"] = v\n'
    '        save_settings(self.s)\n'
    '        self.cache.clear()\n'
    '        self.show(self.state)',
    '    def set_size(self, v):\n'
    '        self.s["size"] = v\n'
    '        save_settings(self.s)\n'
    '        self.cache.clear()\n'
    '        self.mirrors.clear()\n'
    '        self._frame = None\n'
    '        self.place_window()\n'
    '        self.shown_state = None\n'
    '        self.show(self.state)',
    "set_size rebuilds frame")

io.open(P, "w", encoding="utf-8").write(src)
print("patched: " + ", ".join(done))
assert "apply_flip" not in src, "apply_flip still referenced"
print("no apply_flip / canvas.scale left:", "canvas.scale" not in src)
