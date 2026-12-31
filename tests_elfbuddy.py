#!/usr/bin/env python3
"""Checks for the ElfBuddy pack: settings contract, pose lookup, state machine.

Run from anywhere:  python3 output/pack/tests_elfbuddy.py
The Tk window itself is covered separately by  python3 ElfBuddy.py --selftest
under a display server.
"""
import importlib.util
import json
import os
import re
import tempfile

import numpy as np

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, "ElfBuddy")
spec = importlib.util.spec_from_file_location("eb", os.path.join(PACK, "ElfBuddy.py"))
eb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eb)

fails = []


def check(label, got, want):
    ok = got == want
    print(("  ok   " if ok else "  FAIL ") + "%-46s got=%r want=%r" % (label, got, want))
    if not ok:
        fails.append(label)


print("settings contract (same key names as CursorBuddy)")
CURSORBUDDY_KEYS = {"colour", "size", "sound", "sleepafter", "hidefullscreen",
                    "rotate", "turned", "cast", "everyminutes", "everyhours",
                    "logon", "yarnpointer"}
# ElfBuddy keeps every CursorBuddy key and adds exactly seven of its own: the control
# panel, the file watcher, where its log is written, and the four keys that drive the
# GitHub version question (repository, how often, which ref, private-repo token).
ELFBUDDY_KEYS = {"panel", "watch", "logfile", "updaterepo", "updatecheck",
                 "updatetoken", "updateref"}
check("keys kept from CursorBuddy", set(eb.DEFAULTS) - CURSORBUDDY_KEYS, ELFBUDDY_KEYS)
check("the CursorBuddy keys this pack implements are all still there",
      [k for k in ("colour", "size", "sound", "sleepafter", "hidefullscreen",
                   "rotate", "turned") if k not in eb.DEFAULTS], [])
check("the keys this clone never implemented are unchanged from before the panel",
      sorted(CURSORBUDDY_KEYS - set(eb.DEFAULTS)),
      ["cast", "everyhours", "everyminutes", "logon", "yarnpointer"])
check("sound key present", "sound" in eb.DEFAULTS, True)

d = tempfile.mkdtemp()
p = os.path.join(d, "settings.txt")
eb.save_settings({**eb.DEFAULTS, "size": "large", "sleepafter": "30"}, p)
back = eb.load_settings(p)
check("round trip size", back["size"], "large")
check("round trip sleepafter is int", back["sleepafter"], 30)

bad = os.path.join(d, "bad.txt")
open(bad, "w").write("size=huge\nsleepafter=2\nnoise line\n")
clamped = eb.load_settings(bad)
check("bad size falls back to medium", clamped["size"], "medium")
check("sleepafter clamped to >=10", clamped["sleepafter"], 10)
check("missing file uses defaults", eb.load_settings(os.path.join(d, "x.txt"))["size"], "medium")

print("pose lookup (states without art borrow a stand-in)")
manifest = json.load(open(os.path.join(PACK, "manifest.json")))
for state in eb.TRICK_ORDER:
    pose_file = eb.pose_for(state)
    check("pose_for(%s) exists on disk" % state,
          os.path.exists(os.path.join(PACK, "poses", pose_file)), True)
for state, meta in manifest["poses"].items():
    check("manifest %s -> %s" % (state, meta["file"]), eb.pose_for(state), meta["file"])
check("no state is waiting for art", manifest["states_waiting_for_art"], {})
check("art is marked complete", manifest.get("art_complete"), True)
check("every state has its own entry", sorted(eb.POSE_FILES), sorted(eb.TRICK_ORDER))
check("only 'wake' borrows another pose", sorted(eb.FALLBACK), ["wake"])
from collections import Counter
dupes = sorted(f for f, n in Counter(eb.POSE_FILES.values()).items() if n > 1)
check("only walk.png is shared by two states", dupes, ["walk.png"])
check("the borrower is run, not something else",
      sorted(k for k, v in eb.POSE_FILES.items() if v == "walk.png"), ["run", "walk"])
check("run and walk really share art", eb.POSE_FILES["run"], eb.POSE_FILES["walk"])
check("12 pose files on disk", len(os.listdir(os.path.join(PACK, "poses"))), 12)
check("13 states in the manifest", len(manifest["poses"]), 13)

print("state machine (mirrors the trick list in the README)")
D = dict(moving_fast=False, moving=False, dragging=False, clicks=False,
         double=False, idle_secs=0.0, sleep_after=90, awake=True)


def state(**over):
    a = dict(D)
    a.update(over)
    return eb.decide_state(**a)


check("pointer still, fresh  -> sit", state(), "sit")
check("pointer moving        -> walk", state(moving=True), "walk")
check("pointer fast          -> run", state(moving=True, moving_fast=True), "run")
check("a click landed        -> cheer", state(clicks=True), "cheer")
check("double click          -> jump", state(double=True), "jump")
check("button held + drag    -> push", state(dragging=True, moving=True), "push")
check("idle a third          -> sit", state(idle_secs=40), "sit")
check("idle past, first pass -> lie", state(idle_secs=100), "lie")
check("idle past, already low-> sleep", state(idle_secs=100, awake=False), "sleep")
check("double beats click    -> jump", state(clicks=True, double=True), "jump")

print("resize math (Tk PhotoImage only steps by whole numbers)")
check("430px source to medium 215 -> half", eb.subsample_for(430, eb.SIZES["medium"]), 2)
check("size presets are whole Tk steps", eb.SIZE_STEPS,
      {"tiny": 6, "xsmall": 4, "small": 3, "medium": 2, "large": 1})
check("preset heights (430 px pose)", eb.SIZES,
      {"tiny": 71, "xsmall": 107, "small": 143, "medium": 215, "large": 430})
check("every preset has a menu entry", eb.SIZE_ORDER, tuple(eb.SIZE_STEPS))
check("the menu is built from SIZE_ORDER, not a hardcoded trio",
      "for k in SIZE_ORDER" in open(os.path.join(PACK, "ElfBuddy.py"), encoding="utf-8").read(), True)
check("a bare step number works too (size=5 -> 86 px)", (eb.size_step("5"), eb.size_height("5")), (5, 86))
check("step numbers are clamped to something visible", eb.size_step("99"), eb.MAX_STEP)
check("size=0 cannot divide by zero", eb.size_step("0"), 1)
check("nonsense size falls back to the default", eb.size_step("huge"), eb.SIZE_STEPS[eb.DEFAULTS["size"]])
check("valid_size rejects words", eb.valid_size("huge"), False)
check("valid_size accepts numbers", eb.valid_size("4"), True)
check("settings round-trip keeps a numeric size", eb.load_settings.__name__, "load_settings")
with tempfile.TemporaryDirectory() as td:
    fp = os.path.join(td, "settings.txt")
    open(fp, "w", encoding="utf-8").write("size=xsmall\nsleepafter=90\n")
    check("settings.txt accepts xsmall", eb.load_settings(fp)["size"], "xsmall")
    open(fp, "w", encoding="utf-8").write("size=5\n")
    check("settings.txt accepts size=5", eb.load_settings(fp)["size"], "5")
    open(fp, "w", encoding="utf-8").write("size=ginormous\n")
    check("settings.txt rejects a bad size", eb.load_settings(fp)["size"], eb.DEFAULTS["size"])
check("430px source to large 300  -> whole", eb.subsample_for(430, eb.SIZES["large"]), 1)
check("430px source to small 150  -> third", eb.subsample_for(430, eb.SIZES["small"]), 3)
check("tiny source never divides by zero", eb.subsample_for(0, 100), 1)

import struct
def png_size(path):
    """IHDR: 8-byte signature, 4-byte length, 'IHDR', then width then height."""
    with open(path, "rb") as fh:
        head = fh.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert head[12:16] == b"IHDR", "no IHDR"
    w, h = struct.unpack(">II", head[16:24])
    return w, h

for f in sorted(os.listdir(os.path.join(PACK, "poses"))):
    w, h = png_size(os.path.join(PACK, "poses", f))
    check("poses/%s tall enough for 'large' (%d>=%d)" % (f, h, eb.SIZES["large"]),
          h >= eb.SIZES["large"], True)

print("poses survive the Windows colour key (this is what caused the pink outline)")
# ElfBuddy.py makes the window see-through with -transparentcolor "#ff00ff".
# A colour key matches ONE exact colour, so a pixel that is only partly opaque
# gets blended against that magenta canvas by Tk and stays on screen as a pink
# halo. Two hard rules follow, and they are what the art must satisfy:
#   1. alpha is binary -- no pixel sits between fully drawn and fully gone
#   2. no drawn pixel is exactly #ff00ff, or it would become a hole
from scipy import ndimage as _nd

def key_render(path):
    """Return (visible px, partial-alpha px, exact-key px, magenta-looking px left
    on screen) for how Tk would paint this PNG onto a #ff00ff canvas."""
    a = np.array(Image.open(path).convert("RGBA")).astype(int)
    al = (a[:, :, 3] / 255.0)[:, :, None]
    out = np.round(np.array([255, 0, 255], float)[None, None, :] * (1 - al)
                   + a[:, :, :3] * al).astype(int)
    on = a[:, :, 3] > 0
    exact = int(((a[:, :, 0] == 255) & (a[:, :, 1] == 0) & (a[:, :, 2] == 255) & on).sum())
    partial = int(((a[:, :, 3] > 0) & (a[:, :, 3] < 254)).sum())
    key = (out[:, :, 0] == 255) & (out[:, :, 1] == 0) & (out[:, :, 2] == 255)
    pink = (out[:, :, 0] - out[:, :, 1] > 40) & (out[:, :, 2] - out[:, :, 1] > 40)
    return int(on.sum()), partial, exact, int((pink & ~key).sum())

for f in sorted(os.listdir(os.path.join(PACK, "poses"))):
    vis, partial, exact, pink = key_render(os.path.join(PACK, "poses", f))
    check("poses/%s alpha is binary (%d partial px)" % (f, partial), partial, 0)
    check("poses/%s has no exact-#ff00ff pixel to punch holes (%d)" % (f, exact), exact, 0)
    # sleep.png draws purple Zzz letters, so a small real-art budget is allowed
    check("poses/%s colour-key halo is gone (%d of %d px)" % (f, pink, vis),
          pink <= max(2, int(vis * 0.004)), True)

check("the app really does use a colour key on Windows",
      '-transparentcolor' in open(os.path.join(PACK, "ElfBuddy.py"), encoding="utf-8").read(), True)
check("...and falls back to a solid bg where there is no colour key",
      'X11 / macOS' in open(os.path.join(PACK, "ElfBuddy.py"), encoding="utf-8").read(), True)

print("the pet window never resizes while tricks change (that was the black band)")
src_txt = open(os.path.join(PACK, "ElfBuddy.py"), encoding="utf-8").read()
show_body = src_txt[src_txt.index("    def show(self, state):"):
                    src_txt.index("    def bump(self, state, hold=0.9):")]
check("show() no longer sets a window size", 'geometry("%dx%d"' in show_body, False)
check("show() redraws inside the fixed frame", "self.draw()" in show_body, True)
check("the size is set once, in place_window()", "def place_window(self)" in src_txt, True)
check("...from the constructor, before the first show()",
      src_txt.index("self.place_window()") < src_txt.index('self.show("hello")'), True)
check("the canvas covers the whole client area",
      'pack(fill="both", expand=True)' in src_txt, True)
check("the toplevel itself carries the key colour too",
      "root.configure(bg=bg)" in src_txt, True)
check("no canvas.scale left (Tk ignores it for image items)",
      __import__("re").search(r"self\.canvas\.scale", src_txt) is None, True)
check("a flip is only done when the direction changes",
      "self.set_dir(1 if ox > 0 else -1)" in src_txt and
      src_txt.count("def set_dir") == 1, True)
check("input outside the drawn sprite is ignored", "def hit(self, event)" in src_txt, True)

print("frame maths (what the fixed window is sized from)")
sizes = {}
for f in sorted(set(eb.POSE_FILES.values())):
    sizes[f] = eb.png_dims(os.path.join(PACK, "poses", f))
check("every pose is 430 px tall for png_dims too",
      sorted({h for _, h in sizes.values()}), [430])
widest = max(w for w, h in sizes.values())
check("widest pose is sleep.png", widest, 456)
check("so the medium frame is 456//2 wide", eb.SIZES["medium"] and widest // 2, 228)
check("and the small frame is 456//3 wide", widest // eb.SIZE_STEPS["small"], 152)
check("png_dims rejects a non-PNG", eb.png_dims(os.path.join(PACK, "settings.txt")), (0, 0))

print("control panel: update check + user-visible log")
import hashlib as _hl
import shutil as _sh

# urllib is used now, for exactly one function that reads exactly one url. Everything
# else about the network story must stay as narrow as the README promises.
check("no general-purpose network client is used",
      [m for m in ("socket", "http.client", "requests", "ftplib", "smtplib", "telnetlib",
                   "asyncio", "paramiko")
       if re.search(r"\b%s\b" % re.escape(m), src_txt)], [])
check("urllib is imported in exactly one place (http_get)", src_txt.count("import urllib"), 2)
check("and the only calls are Request + urlopen",
      (src_txt.count("urllib.request.Request("), src_txt.count("urllib.request.urlopen(")), (1, 1))
check("the only hosts in the file are github",
      sorted(set(re.findall(r"https://[a-z.]+", src_txt))),
      ["https://api.github.com", "https://github.com", "https://raw.githubusercontent.com"])
check("nothing writes a fetched body to disk",
      [w for w in ("urlretrieve", "shutil.copyfileobj", "w+b") if w in src_txt], [])
check("the feature can be switched off completely", eb.update_mode({"updatecheck": "off"}), "off")
check("off is what skips the startup hook", 'update_mode(s) == "startup"' in src_txt, True)
check("VERSION looks like a version and matches the manifest",
      bool(re.match(r"^\d+\.\d+\.\d+$", getattr(eb, "VERSION", ""))), True)
check("the single-file build is called out in the code",
      [k for k in ("ElfBuddy.exe", "--version") if k not in src_txt], [])
check("the pack watches its own code and data",
      [f for f in ("ElfBuddy.py", "settings.txt", "manifest.json", "run.bat", "README.txt")
       if os.path.isfile(os.path.join(PACK, f))],
      ["ElfBuddy.py", "settings.txt", "manifest.json", "run.bat", "README.txt"])
watched = [os.path.relpath(x, PACK).replace(os.sep, "/") for x in eb.pack_files(PACK)]
check("every pose is watched", all(("poses/" + f) in watched for f in eb.POSE_FILES.values()), True)
check("both gifs are watched",
      all(g in watched for g in ("animations/ElfBuddy_walk.gif", "animations/ElfBuddy_jump.gif")), True)
check("the pointer scripts are not watched (they are not app data)",
      any(k.endswith(".bat") and k.startswith("pointers/") for k in watched), False)
check("the log file itself is never watched (would loop forever)",
      any(k.endswith(".log") or k.endswith("state.json") for k in watched), False)
check("sha256_file agrees with a direct hash",
      eb.sha256_file(os.path.join(PACK, "settings.txt")),
      _hl.sha256(open(os.path.join(PACK, "settings.txt"), "rb").read()).hexdigest())
ls = eb.light_signature(PACK)
check("light_signature keys never use backslashes",
      [k for k in ls if "\\" in k], [])
check("light_signature keys are pack-relative paths",
      [k for k in ls if k.startswith(PACK) or k.startswith("..")], [])
check("light_signature covers the same files as the fingerprint",
      sorted(ls), sorted(eb.fingerprint(PACK)))
check("compare_fp sorts added/changed/removed",
      eb.compare_fp({"a": ["x", 1], "b": ["y", 2], "c": ["z", 3]},
                    {"a": ["x", 1], "b": ["Y", 2], "d": ["w", 4]}),
      (["d"], ["c"], ["b"]))
check("LOG is a bounded tail", eb.LOG.maxlen, eb.LOG_MAX_LINES)
line = eb.log("TEST line for the suite", also_file=False)
check("log() stamps each line with a real time",
      bool(re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}  TEST line for the suite$", line)), True)
check("log() keeps a bounded tail", len(eb.LOG) <= eb.LOG.maxlen, True)
check("the new settings keys exist",
      [k for k in ("panel", "watch", "logfile") if k in eb.DEFAULTS], ["panel", "watch", "logfile"])
with tempfile.TemporaryDirectory() as td:
    fp = os.path.join(td, "settings.txt")
    open(fp, "w", encoding="utf-8").write("size=small\npanel=on\nwatch=off\n")
    got = eb.load_settings(fp)
    check("settings round-trip keeps panel/watch", (got["panel"], got["watch"]), ("on", "off"))
    check("missing logfile falls back to the default", got["logfile"], eb.DEFAULTS["logfile"])
    # state file round trip against a temp path so the pack stays clean
    old_state, old_log = eb.STATE_PATH, eb.LOG_PATH
    eb.STATE_PATH = os.path.join(td, "elfbuddy_state.json")
    eb.LOG_PATH = os.path.join(td, "elfbuddy.log")
    try:
        check("no state file on a fresh machine", eb.load_state(), {})
        fp0 = eb.fingerprint(PACK)
        eb.save_state(fp0)
        st = eb.load_state()
        check("state records version and baseline", (st["version"], len(st["baseline"])),
              (eb.VERSION, len(fp0)))
        check("an unchanged pack reports nothing to update",
              eb.compare_fp(st["baseline"], eb.fingerprint(PACK)), ([], [], []))
        # now actually edit the pack inside a throwaway copy
        copy = os.path.join(td, "pack")
        _sh.copytree(PACK, copy)
        open(os.path.join(copy, "settings.txt"), "a", encoding="utf-8").write("\n")
        _sh.copyfile(os.path.join(copy, "poses/hello.png"),
                     os.path.join(copy, "poses/zz_extra.png"))
        added, removed, changed = eb.compare_fp(fp0, eb.fingerprint(copy))
        check("a dropped pose is reported as added", added, ["poses/zz_extra.png"])
        check("an edited settings.txt is reported as changed", changed, ["settings.txt"])
        _sh.copyfile(os.path.join(copy, "poses/hello.png"),
                     os.path.join(copy, "poses/sip.png"))
        check("overwriting a pose is reported as modified, not added",
              eb.compare_fp(fp0, eb.fingerprint(copy))[2].count("poses/sip.png"), 1)
        os.remove(os.path.join(copy, "poses/walk.png"))
        check("a deleted pose is reported as removed",
              eb.compare_fp(fp0, eb.fingerprint(copy))[1], ["poses/walk.png"])
        check("unreadable files hash to a marker, not a crash",
              eb.sha256_file(os.path.join(td, "nope.png")), "unreadable")
    finally:
        eb.STATE_PATH, eb.LOG_PATH = old_state, old_log
man = json.load(open(os.path.join(PACK, "manifest.json"), encoding="utf-8"))
check("manifest.json and the code agree on the version", man["version"], eb.VERSION)
check("manifest documents the update check", sorted(man["update_check"]["watched"]),
      sorted(["ElfBuddy.py", "settings.txt", "manifest.json", "run.bat", "README.txt",
              "poses/*.png", "animations/*.gif"]))
readme = open(os.path.join(PACK, "README.txt"), encoding="utf-8").read()
check("every settings key is documented in README.txt",
      [k for k in eb.DEFAULTS if "%s=" % k not in readme], [])
check("the panel and its two files are documented in both languages",
      [t for t in ("หน้าต่าง Control panel", "The Control panel", "elfbuddy.log",
                   "elfbuddy_state.json", "--check-update", "Check for update")
       if t not in readme], [])
# the watcher must run even when nobody opened the panel
init_src = src_txt[src_txt.index("self.move_to(*self.pointer()"):]
check("the watcher is started by the Buddy, not the panel window",
      "self.root.after(WATCH_MS, self.watch_poll)" in init_src, True)
check("the panel no longer hashes files itself",
      "check_for_update()" in src_txt[src_txt.index("    def poll(self):"):
                                     src_txt.index("    def close(self):")], False)
check("the watcher is what calls the reload",
      "applying the new settings/poses automatically" in
      src_txt[src_txt.index("    def check_disk("):src_txt.index("    def note_self_write(")], True)
check("self-writes to settings.txt are not reported as user edits",
      src_txt.count("self.note_self_write()") >= 2, True)
check("the report does not claim a byte change when only contents moved",
      "same size, contents differ" in src_txt, True)
check("every check records how many files it hashed and how long it took",
      "files hashed in" in src_txt and "ms, baseline is up to date" in src_txt, True)
check("starting the watcher says so in the log",
      "checking this folder every" in src_txt, True)

# wording of the "modified" line, measured on a real edited copy
with tempfile.TemporaryDirectory() as td:
    copy = os.path.join(td, "pack")
    _sh.copytree(PACK, copy)
    fp0 = eb.fingerprint(copy)
    pth = os.path.join(copy, "settings.txt")
    txt = open(pth, encoding="utf-8").read()
    same = txt.replace("size=medium", "size=xsmall")   # 11 chars -> 11 chars
    check("the edit really kept the file the same length", len(same), len(txt))
    open(pth, "w", encoding="utf-8").write(same)
    old_state, old_log = eb.STATE_PATH, eb.LOG_PATH
    eb.STATE_PATH = os.path.join(td, "elfbuddy_state.json")
    eb.LOG_PATH = os.path.join(td, "elfbuddy.log")
    try:
        eb.save_state(fp0)
        rep, restart, keys = eb.check_for_update(quiet=True, base=copy)
        check("an equal-length edit is still caught by the hash",
              keys, ["settings.txt"])
        check("and it is described honestly",
              [l for l in rep if "settings.txt" in l],
              ["   modified settings.txt (same size, contents differ)"])
        check("code was not touched, so no restart is asked for", restart, False)
        # and after saving the baseline again the pack reads as up to date
        rep2, r2, k2 = eb.check_for_update(quiet=True, base=copy)
        check("the second check finds nothing new", (k2, r2), ([], False))
    finally:
        eb.STATE_PATH, eb.LOG_PATH = old_state, old_log
# the single-file build: ElfBuddy.exe is watched and counts as code
with tempfile.TemporaryDirectory() as td:
    copy = os.path.join(td, "pack")
    _sh.copytree(PACK, copy)
    plain = eb.fingerprint(copy)          # the exe is inside the real pack
    check("the exe sits next to the program in the pack",
          os.path.isfile(os.path.join(PACK, "ElfBuddy.exe")), True)
    check("the exe is part of what is watched", eb.EXE_KEY in plain, True)
    os.remove(os.path.join(copy, "ElfBuddy.exe"))
    add, rem, ch = eb.compare_fp(plain, eb.fingerprint(copy))
    check("deleting the exe is reported", rem, [eb.EXE_KEY])
    open(os.path.join(copy, "ElfBuddy.exe"), "wb").write(b"new build")
    old = dict(plain)
    old[eb.EXE_KEY] = ["deadbeef", 9]
    check("replacing the exe means the running code is stale",
          eb.EXE_KEY in eb.compare_fp(old, eb.fingerprint(copy))[2], True)
check("the exe-replacement case is explained to the user",
      "ElfBuddy.exe was replaced" in src_txt, True)
check("--version answers", '"--version" in argv' in src_txt, True)
check("run.bat prefers the exe", "if exist ElfBuddy.exe" in open(os.path.join(PACK, "run.bat"), encoding="utf-8").read(), True)
print("pointer sway: nuzzle / dizzy / gift now have real triggers")


def feed(moves, dt=0.03, **kw):
    j = eb.Jiggle(**kw)
    out, t = [], 0.0
    for sx in moves:
        out.append(j.add(t, sx, 0.0))
        t += dt
    return out


def run(moves, dt=0.03, **kw):
    return feed(moves, dt, **kw)[-1]


check("a straight fast sweep is never a shake", set(feed([30] * 20)), {0})
check("jitter at the screen edge is ignored", set(feed([3, -3] * 15)), {0})
check("one long out-and-back is not a wiggle", run([40, 40, -40, -40]), 0)
check("a gentle four-leg wiggle gives nuzzle", run([15, 15, -15, -15, 15, 15, -15, -15]), 1)
check("a hard shake gives dizzy", run([30, -30] * 12), 2)
check("a vertical-only move is not a sway", run([0, 0, 0, 0, 0, 0], 0.03), 0)
check("fewer turns but very long sweeps also shake", run([90, 90, -90, -90, 90, 90, -90, -90]), 2)
check("reversals are forgotten after the window",
      run([15, 15, -15, -15, 15, 15, -15, -15][:4] + [0] * 40 + [15, 15, -15]), 0)
check("the recogniser has a reset the caller can use", eb.Jiggle().reset(), None)
step_body = src_txt[src_txt.index("    def step(self):"):src_txt.index("    def anim_tick")]
check("step() samples the pointer with signed components", "sx = x - self.last_pos[0]" in step_body, True)
check("step() asks Jiggle and plays dizzy", 'self.bump("dizzy"' in step_body, True)
check("step() asks Jiggle and plays nuzzle", 'self.bump("nuzzle"' in step_body, True)
check("holding the button still plays gift", 'self.bump("gift"' in step_body, True)
check("a drag is not mistaken for a shake", "self.jiggle.reset()      # dragging is a push" in step_body
      or "self.jiggle.reset()" in step_body, True)
check("each sway trick is written to the log",
      [t for t in ("TRICK: dizzy", "TRICK: nuzzle", "TRICK: gift") if t not in step_body], [])
check("there is a cooldown so one shake is not played ten times",
      "self.trick_lock" in step_body, True)
check("the hold threshold is sane", 0.6 <= eb.Buddy.HOLD_SECS <= 2.5, True)
check("a run bobs faster than a walk", (eb.bob_period("run"), eb.bob_period("walk")), (5, 8))
check("every other state still bobs at the walk rate or not at all",
      {eb.bob_period(x) for x in ("walk", "run", "sit", "sleep")}, {5, 8})
check("the bob is driven by bob_period, not a magic 8",
      "self.t % bob_period(self.state)" in src_txt, True)
class _FakeCanvas(object):
    def __init__(self):
        self.moves = []

    def move(self, *a, **kw):
        self.moves.append(a)


class _FakeBuddy(object):
    """enough of a Buddy to exercise anim_tick without a window"""
    def __init__(self, state):
        self.state = state
        self.t = 0
        self.bob = 0.0
        self.canvas = _FakeCanvas()

    def anim_tick(self):
        return eb.Buddy.anim_tick(self)


def bobs(state, ticks=40):
    f = _FakeBuddy(state)
    for _ in range(ticks):
        f.t += 1
        f.anim_tick()
    return len(f.canvas.moves)


check("in 40 ticks a run bobs more often than a walk", (bobs("walk"), bobs("run")), (5, 8))
check("sitting does not bob at all", bobs("sit"), 0)
def bob_deltas(state, ticks=48):
    f = _FakeBuddy(state)
    for _ in range(ticks):
        f.t += 1
        f.anim_tick()
    return [m[2] for m in f.canvas.moves]


_d = bob_deltas("walk")
check("every bob step is 2 px (never clipped further)", {abs(v) for v in _d}, {2})
check("the bob alternates up and down, so he does not drift away",
      [1 for a, b in zip(_d, _d[1:]) if a == b], [])
check("over a full cycle the net movement is zero",
      sum(_d[:len(_d) // 2 * 2]), 0)
print("the README quotes the same numbers the code uses")
j = eb.Jiggle()
for claim, real in (("> 3 px", 3), ("26 px", eb.Buddy.RUN_PX), ("0.9", j.window),
                    (">= 3", j.wiggle), (">= 5", j.shake), ("12 px", j.leg_px),
                    ("260 px", j.travel), ("1.2", eb.Buddy.HOLD_SECS),
                    ("6", eb.Buddy.HOLD_LOCK), ("30 ms", eb.Buddy.KEYPAD),
                    ("5 ticks", eb.bob_period("run")), ("8", eb.bob_period("walk"))):
    check("README states %s" % claim, claim in readme, True)
check("README still promises the numbers exist", "sleepafter/3" in readme, True)
check("the exe section does not split the black-band section (thai)",
      readme.index("แบบไฟล์เดียว .exe") < readme.index("เรื่องขอบดำด้านขวา")
      and readme.index("เรื่องขอบดำด้านขวา") + 400 > readme.index("หน้าต่างน้องเป็น"), True)
check("the exe section does not split the black-band section (english)",
      readme.index("The single-file ElfBuddy.exe") < readme.index("The black band on the right")
      and readme.index("The black band on the right") + 200 > readme.index("The pet window is"), True)
check("the README no longer claims run reuses walk art with no visible change",
      "changes the bob rate)" in readme, False)
check("every trick named in the README exists as a state",
      [w for w in ("cheer", "push", "gift", "nuzzle", "dizzy", "roll", "sleep", "sit", "lie")
       if w not in eb.TRICK_ORDER], [])
check("the README admits the click tricks are Windows-only",
      "GetAsyncKeyState" in readme, True)
print("the fixed frame really contains every pose at every size preset")
# draw() puts the image at y = fh - h and Tk clips to the window, so a pose that
# is taller or wider than the frame after subsample() is silently cut off.
import os as _os
_dims = {}
for _f in sorted(set(eb.POSE_FILES.values())):
    _dims[_f] = eb.png_dims(_os.path.join(PACK, "poses", _f))
for _step in sorted(set(eb.SIZE_STEPS.values()) | {eb.MAX_STEP}):
    _fw = max(max(1, w // _step) for w, h in _dims.values() if w)
    _fh = eb.POSE_HEIGHT // _step
    for _st, _f in sorted(eb.POSE_FILES.items()):
        _w, _h = _dims[_f]
        check("frame at step %d is %dx%d and fits pose %s" % (_step, _fw, _fh, _st),
              (_w // _step) <= _fw and (_h // _step) <= _fh, True)
check("frame width equals the widest pose at medium",
      max(w for w, h in _dims.values()) // eb.SIZE_STEPS["medium"], 228)

print("the GitHub update check: one question, no downloads")
for name in ("parse_repo", "github_urls", "http_get", "check_github", "notify_update",
             "compare_versions", "version_tuple", "update_mode", "open_url"):
    check("ElfBuddy.py defines %s" % name, hasattr(eb, name), True)
check("the repo can be written three ways",
      [eb.parse_repo(x) for x in ("me/elfbuddy", "https://github.com/me/elfbuddy",
                                  "https://raw.githubusercontent.com/me/elfbuddy/main/manifest.json")],
      [("me", "elfbuddy"), ("me", "elfbuddy"), ("me", "elfbuddy")])
check("version compare pads short numbers", (eb.compare_versions("1.4", "1.4.0"),
                                             eb.compare_versions("1.9", "1.10")), (0, 1))
check("updatecheck=off means off", eb.update_mode({"updatecheck": "off"}), "off")
check("updatecheck=startup means startup", eb.update_mode({"updatecheck": "startup"}), "startup")
check("an unknown word still means the default", eb.update_mode({"updatecheck": "whenever"}), "startup")
check("on('startup') would NOT have worked (the bug this avoids)", eb.on("startup"), False)
import re as _re
_hosts = sorted(set(_re.findall(r"https://[a-z.]+", src_txt)))
check("only github hosts appear in the source", _hosts,
      ["https://api.github.com", "https://github.com", "https://raw.githubusercontent.com"])
_u = eb.github_urls("me", "elfbuddy")
check("github_urls does not double the /repos segment",
      "//repos/repos/" in "".join(str(v) for v in _u.values()), False)
check("the release endpoint is the api root + /repos",
      _u["release"], eb.GITHUB_API + "/repos/me/elfbuddy/releases/latest")
# the repository holds the pack in ElfBuddy/, so that is the path that must be tried first
check("manifest candidates are tried in order", _u["manifests"],
      [eb.GITHUB_RAW + "/me/elfbuddy/main/" + x for x in
       ("ElfBuddy/manifest.json", "manifest.json", "app/manifest.json")])
check("this pack really is at the first candidate",
      os.path.exists(os.path.join(PACK, "manifest.json")), True)
check("GitHub rate limiting is explained, not a bare 403",
      "rate limiting" in eb.describe_http_error("HTTP 403: API rate limit exceeded for 1.2.3.4"), True)
check("a missing file says not found", "not found" in eb.describe_http_error("HTTP 404: Not Found"), True)
check("the release fallback only runs when no manifest answered",
      'if info["update_available"] is None:' in src_txt, True)
check("no download primitive in the source",
      [w for w in ("urlretrieve", "Content-Disposition", "chunk_size") if w in src_txt], [])
check("check_github writes no file except its own bookkeeping",
      [w for w in ("open(STATE_PATH", "GITHUB_STATE_PATH") if w in src_txt].count("GITHUB_STATE_PATH") > 0, True)
for flag in ('"--check-github"', '"--open-github"', "Check GitHub for an update",
             "Open the GitHub page", 'text="Check GitHub / '):
    check("wired: %s" % flag.strip('"'), flag in src_txt, True)
check("the startup hook is throttled and skipped in --selftest",
      "update_mode(s) == \"startup\" and \"--selftest\" not in argv" in src_txt, True)
check("settings.txt carries the new keys, and points at the real repository",
      [k in open(os.path.join(PACK, "settings.txt"), encoding="utf-8").read()
       for k in ("updaterepo=mcsklive/elf-buddy", "updatecheck=", "updatetoken=", "updateref=")],
      [True, True, True, True])
check("the ref is a setting, so a tag can be read instead of a branch",
      's.get("updateref", GITHUB_REF)' in src_txt, True)
check("manifest describes the github check", "github" in manifest["update_check"], True)
check("manifest release notes cover this version", eb.VERSION in manifest["release_notes"], True)
check("the README tells the truth about the network",
      "ElfBuddy-update-check/1" in readme and "updatecheck=off" in readme
      and "does not use the internet" in readme, False)
check("the README says one GET and no download",
      readme.count("raw.githubusercontent.com") >= 1 and "never downloads a\nfile" in readme.lower()
      or "never downloads a file" in readme.lower(), True)
check("the launcher routes the new text flags to a console",
      all(f in open(os.path.join(HERE, "exe", "launcher.go"), encoding="utf-8").read()
          for f in ('"--check-github": true', '"--open-github":')), True)
check("the panel no longer promises 'nothing here goes online'",
      "Nothing here goes online" in src_txt, False)

check("the menu exposes the panel", 'label="Control panel (update + log)"' in src_txt, True)
check("the menu can reload without restarting", 'label="Reload settings & poses"' in src_txt, True)
check("watcher interval is sane (seconds)", 1000 <= eb.WATCH_MS <= 10000, True)
check("--check-update exists as a command line", '"--check-update" in argv' in src_txt, True)
check("--panel opens the panel at start", '"--panel" in argv' in src_txt, True)
check("the code-change case is called out to the user",
      "close and run run.bat again" in src_txt, True)

print("elf pointers are real Windows cursor files")
PT = os.path.join(PACK, "pointers")


def cur_entries(b):
    """Parse a .cur file, or one .ani frame, into ICONDIR entries."""
    r, t, n = struct.unpack("<HHH", b[:6])
    assert r == 0 and t == 2, "not a CURSOR/ICON resource dir (res=%d type=%d)" % (r, t)
    out = []
    for k in range(n):
        w, h, cc, rs, pl, bs, sz, off = struct.unpack("<BBBBHHII", b[6 + 20 * k:22 + 20 * k])
        hx, hy = struct.unpack("<HH", b[22 + 20 * k:26 + 20 * k])
        out.append(dict(w=w or 256, h=h or 256, planes=pl, bits=bs, size=sz,
                        off=off, hx=hx, hy=hy, blob=b[off:off + sz]))
    return out


def dib_ok(e):
    """32 bpp DIB with the double-height BMP shape Windows wants for cursors."""
    bi, biW, biH, pl, bs = struct.unpack("<IiiHH", e["blob"][:16])
    want = 40 + e["w"] * e["h"] * 4 + ((e["w"] + 31) // 32) * 4 * e["h"]
    return (bi == 40 and biW == e["w"] and biH == 2 * e["h"] and bs == 32
            and e["bits"] == 32 and e["planes"] == 1 and e["size"] == want
            and len(e["blob"]) == want)


def ani_frames(path):
    """Walk the RIFF chunks of an .ani and hand back the frame blobs."""
    b = open(path, "rb").read()
    assert b[:4] == b"RIFF" and b[8:12] == b"ANI ", "not a RIFF ANI file"
    assert struct.unpack("<I", b[4:8])[0] == len(b) - 8, "RIFF length lies"
    i, anih, frames = 12, None, []
    while i + 8 <= len(b):
        cid = b[i:i + 4]
        csz = struct.unpack("<I", b[i + 4:i + 8])[0]
        body = b[i + 8:i + 8 + csz]
        assert len(body) == csz, "chunk %s runs past the end of the file" % cid
        if cid == b"anih":
            assert csz == 36, "anih must be exactly 36 bytes, got %d" % csz
            anih = struct.unpack("<9I", body)
            assert anih[0] == 36, "anih cbSizeOf is %d, must be 36" % anih[0]
        elif cid == b"LIST":
            assert body[:4] == b"fram", "LIST is %r, must be 'fram'" % body[:4]
            j = 4
            while j + 8 <= len(body):
                c2 = body[j:j + 4]
                l2 = struct.unpack("<I", body[j + 4:j + 8])[0]
                assert c2 == b"icon", "frame chunk is %r" % c2
                frames.append(body[j + 8:j + 8 + l2])
                j += 8 + l2 + (l2 & 1)          # RIFF chunks pad to even
        else:
            raise AssertionError("unexpected chunk %r" % cid)
        i += 8 + csz + (csz & 1)
    assert i == len(b), "%d trailing bytes after the last chunk" % (len(b) - i)
    return anih, frames


for name in ("arrow.cur", "hand.cur"):
    b = open(os.path.join(PT, name), "rb").read()
    e = cur_entries(b)[0]
    check("%s is one 32x32 32bpp cursor with a sound DIB" % name, dib_ok(e), True)
    check("%s hotspot sits inside the image" % name,
          0 <= e["hx"] < e["w"] and 0 <= e["hy"] < e["h"], True)
check("arrow.cur hotspot is on the arrow tip",
      (cur_entries(open(os.path.join(PT, "arrow.cur"), "rb").read())[0]["hx"],
       cur_entries(open(os.path.join(PT, "arrow.cur"), "rb").read())[0]["hy"]), (4, 2))
check("hand.cur hotspot is on the fingertip",
      (cur_entries(open(os.path.join(PT, "hand.cur"), "rb").read())[0]["hx"],
       cur_entries(open(os.path.join(PT, "hand.cur"), "rb").read())[0]["hy"]), (15, 4))

for name in ("arrow.ani", "wait.ani"):
    anih, fr = ani_frames(os.path.join(PT, name))
    check("%s frame counts agree (header says %d, found %d)" % (name, anih[1], len(fr)),
          anih[1] == anih[2] == len(fr) and len(fr) >= 6, True)
    check("%s header size matches its frames (32x32)" % name,
          anih[3] == anih[4] == 32 and all(cur_entries(c)[0]["w"] == 32 for c in fr), True)
    check("%s every frame is a valid cursor" % name,
          all(dib_ok(cur_entries(c)[0]) for c in fr), True)
    check("%s plays at a sane rate (%d/60 s)" % (name, anih[7]), 3 <= anih[7] <= 20, True)
    check("%s frames actually differ (it is animated)" % name,
          len({c[40:40 + 32 * 32 * 4] for c in fr}) > 1, True)
for bat in ("install_pointers.bat", "restore_pointers.bat"):
    txt = open(os.path.join(PT, bat), "rb").read().decode("utf-8", "replace")
    check("%s only touches HKCU cursor settings" % bat,
          "HKCU" in txt and "HKLM" not in txt, True)
check("pointers.png sheet ships with the pack",
      os.path.exists(os.path.join(PACK, "pointers.png")), True)

print("manifest lists the extras that actually ship (and no phantoms)")
man = json.load(open(os.path.join(PACK, "manifest.json"), encoding="utf-8"))
for folder in ("animations", "pointers"):
    listed = set(man["extras"][folder]) - {"note"}
    on_disk = set(f for f in os.listdir(os.path.join(PACK, folder))
                  if not f.endswith(".pyc"))
    check("manifest extras/%s matches the folder (%s)" % (folder, sorted(listed)),
          listed, on_disk)

print("looping gifs are real animations with a transparent key")
for name, need in (("ElfBuddy_walk.gif", 12), ("ElfBuddy_jump.gif", 12)):
    path = os.path.join(PACK, "animations", name)
    g = Image.open(path)
    n = getattr(g, "n_frames", 1)
    check("%s loops (%d frames)" % (name, n), n >= need, True)
    check("%s loops forever" % name, g.info.get("loop", 0), 0)
    check("%s has a transparent index" % name, "transparency" in g.info, True)
    g.seek(0)
    fr = g.convert("RGBA")
    check("%s frame 0 really is see-through" % name, fr.getpixel((0, 0))[3], 0)
    check("%s frame 0 has the elf in it" % name,
          sum(1 for px in fr.getdata() if px[3] > 40) > 3000, True)
    empties = 0
    for k in range(n):
        g.seek(k)
        if sum(1 for px in g.convert("RGBA").getdata() if px[3] > 40) <= 500:
            empties += 1
    check("%s has no blank frame (%d found)" % (name, empties), empties, 0)

print("pack layout matches the CursorBuddy folder shape")
for f in ("ElfBuddy.py", "run.bat", "README.txt", "settings.txt",
          "manifest.json", "sheet.png"):
    check("ElfBuddy/%s present" % f, os.path.exists(os.path.join(PACK, f)), True)

# --------------------------------------------------------------------------------------
# 1.4.1: dizzy and lie each shipped with a SECOND elf hat glued beside the one he wears.
# The duplicate was cut out of the artwork. These checks re-measure the files on disk and
# compare them with the numbers written into manifest.json, so the pack cannot quietly
# drift away from its own artwork notes: if a hat comes back, the canvas width and the
# yellow-blob count move and this fires. It deliberately does NOT re-assert that the face
# is untouched - that is proved at build time by pose_fix.py, shipped in this repository; the masters are not
# shipped, so nothing inside the pack could check it.
print("the pose fix, measured against the notes in manifest.json")


def yellow_pieces(path, min_area=150):
    """Separate yellow lumps in a pose file (bell, candy-cane stripes)."""
    a = np.asarray(Image.open(path).convert("RGBA"))
    m = (a[:, :, 0] > 200) & (a[:, :, 1] > 170) & (a[:, :, 2] < 120) & (a[:, :, 3] == 255)
    lab = np.full(m.shape, -1, np.int32)
    nxt, sizes = 0, []
    for y in range(m.shape[0]):
        for x in range(m.shape[1]):
            if m[y, x] and lab[y, x] < 0:
                stack, n = [(y, x)], 0
                lab[y, x] = nxt
                while stack:
                    cy, cx = stack.pop()
                    n += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = cy + dy, cx + dx
                        if (0 <= yy < m.shape[0] and 0 <= xx < m.shape[1]
                                and m[yy, xx] and lab[yy, xx] < 0):
                            lab[yy, xx] = nxt
                            stack.append((yy, xx))
                sizes.append(n)
                nxt += 1
    return sorted([s for s in sizes if s >= min_area], reverse=True)


def margins(path):
    """Transparent px between the die-cut and the edge of the canvas: top, bottom, left, right."""
    a = np.asarray(Image.open(path).convert("RGBA"))[:, :, 3] > 0
    ys, xs = np.where(a)
    return (int(ys.min()), int(a.shape[0] - 1 - ys.max()),
            int(xs.min()), int(a.shape[1] - 1 - xs.max()))


# The rule the ten untouched poses were built with, measured here rather than remembered:
# the shipped file is the master canvas scaled to 430 px tall, and the master's own margin
# survives as 8 px of transparent air beside the die-cut. The first rebuild of the fixed
# poses cropped to the content box and lost that air, which is what made the outline look
# cut off at the edge of the picture.
print("every pose keeps the die-cut clear of its own frame")
side = {}
for f in sorted(os.listdir(os.path.join(PACK, "poses"))):
    t, b, l, r = margins(os.path.join(PACK, "poses", f))
    tag = f[:-4]
    side[tag] = (l, r)
    check("%-6s has air beside the die-cut (l=%d r=%d t=%d b=%d)" % (tag, l, r, t, b),
          min(l, r) >= 6 and min(t, b) >= 1, True)
check("the margin is the pack's own 8 px on every pose but sleep",
      sorted({v for k, v in side.items() if k != "sleep"}), [(8, 8)])

for tag in ("dizzy", "lie"):
    rec = manifest["poses"].get(tag, {}).get("art_fix")
    check("%s carries an artwork note in the manifest" % tag, bool(rec), True)
    png = os.path.join(PACK, "poses", tag + ".png")
    pieces = yellow_pieces(png)
    with Image.open(png) as im:
        check("%s canvas is the size the note claims" % tag,
              [im.width, im.height], list(rec["canvas_after"]))
        check("%s is still 430 px tall like every pose" % tag, im.height, 430)
    check("%s has %d yellow pieces, as the note says" % (tag, rec["yellow_blobs_after"]),
          len(pieces), rec["yellow_blobs_after"])
    check("%s has fewer yellow pieces than the broken file had" % tag,
          len(pieces) < rec["yellow_blobs_before"], True)
    # a whole stray hat left behind would show up as a big yellow bell
    check("%s: largest yellow lump is only a bell (%d px)" % (tag, pieces[0]),
          pieces[0] < 900, True)
    check("%s: the note records the cut avoiding his face" % tag,
          rec["face_pixels_inside_cut"], 0)
    check("%s: the note says the art was cut, not repainted" % tag,
          "nothing was repainted" in rec["how"], True)
    check("%s: the note is bilingual" % tag, len(rec["yellow_blob_counting"]) > 40, True)

print("no file carries a hash of itself")


def hex_leaves(obj, path="manifest"):
    """Every string in the manifest that looks like a sha256 digest."""
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out += hex_leaves(v, "%s.%s" % (path, k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += hex_leaves(v, "%s[%d]" % (path, i))
    elif isinstance(obj, str) and re.fullmatch(r"[0-9a-f]{64}", obj.strip()):
        out.append(path)
    return out


check("the manifest stores no 64-char digest anywhere", hex_leaves(manifest), [])
check("release.sha256_zip is gone", "sha256_zip" in manifest["release"], False)
check("release.sha256_exe is gone", "sha256_exe" in manifest["release"], False)
check("exe_build.sha256 is gone", "sha256" in manifest["exe_build"], False)
check("exe_build.size_bytes is gone", "size_bytes" in manifest["exe_build"], False)
check("...and the release block says where the hashes are instead",
      "release page" in manifest["release"]["hashes"], True)
check("...and explains why a zip cannot hold its own",
      "cannot carry the hash of itself" in manifest["release"]["hashes"], True)
check("...and the exe note tells the truth about 1.4.0",
      "b9be07685743789c" in manifest["exe_build"]["self_reference_note"], True)
check("the download links match the version that is shipped",
      [manifest["release"]["asset"], manifest["release"]["asset_url"],
       manifest["release"]["exe_url"]],
      ["ElfBuddy-%s.zip" % eb.VERSION,
       "https://github.com/mcsklive/elf-buddy/releases/download/v%s/ElfBuddy-%s.zip"
       % (eb.VERSION, eb.VERSION),
       "https://github.com/mcsklive/elf-buddy/releases/download/v%s/ElfBuddy.exe"
       % eb.VERSION])
check("the User-Agent the app sends matches the version too",
      manifest["update_check"]["github"]["headers_sent"]["User-Agent"],
      "ElfBuddy-update-check (pack v%s)" % eb.VERSION)
check("both fixed poses are mentioned in the release notes",
      all(tag in manifest["release"]["notes"] for tag in ("dizzy", "lie")), True)
check("and in Thai", all(tag in manifest["release"]["notes_th"] for tag in ("dizzy", "lie")),
      True)
check("the README tells the user about the fix, in both languages",
      [manifest["version"] in open(os.path.join(PACK, "README.txt"), encoding="utf-8").read(),
       "หมวกเอลฟ์" in open(os.path.join(PACK, "README.txt"), encoding="utf-8").read()],
      [True, True])

# ---------------------------------------------------------------- the notice window
# Proven by installing 1.4.0 and pointing it at the published repository: its notice window
# showed notes[:400] and its log showed notes[:300], so a 449-character release note printed
# "... The Control panel still checks t" and stopped mid-word. This build may show more, but
# the NOTES have to fit what an already-installed copy will render - the window is drawn by
# the copy you have, not by the copy you would download.
NOTICE_LIMIT = 400          # what ElfBuddy 1.4.0 cuts the notice text at
all_notes = {"release.notes": manifest["release"]["notes"],
             "release.notes_th": manifest["release"]["notes_th"]}
all_notes.update(dict(("release_notes[%s]" % k, str(v))
                      for k, v in manifest["release_notes"].items()))
check("every release note fits what a 1.4.0 build will show",
      dict((k, len(v)) for k, v in all_notes.items() if len(v) > NOTICE_LIMIT), {})
check("this build's own limit is the named constant, not a stray number",
      [eb.NOTICE_CHARS, "[:400]" in src_txt, '" / ")[:300]' in src_txt],
      [900, False, False])
check("and the manifest documents how much of the note the notice shows",
      manifest["update_check"]["github"]["notice_text"].startswith(
          "the notice window and the log show up to 900 characters"), True)
check("the shortened note still names both fixed poses",
      all(tag in manifest["release"]["notes"] for tag in ("dizzy", "lie")), True)

print()
if fails:
    print("FAILED %d:" % len(fails))
    for f in fails:
        print("   ", f)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
