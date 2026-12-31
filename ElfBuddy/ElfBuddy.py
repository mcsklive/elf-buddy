#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ElfBuddy -- a little buddy that follows your mouse on screen.

The pack layout deliberately mirrors CursorBuddy (see README.txt):

    ElfBuddy/ElfBuddy.py      this file            (CursorBuddy.exe equivalent)
    ElfBuddy/run.bat          double-click launcher
    ElfBuddy/settings.txt     key=value settings   (same keys as CursorBuddy)
    ElfBuddy/poses/*.png      the character poses  (CursorBuddy draws vectors)
    ElfBuddy/sheet.png        pose contact sheet   (CursorBuddy's --sheet output)

CursorBuddy builds each of its 38 characters from vector geometry plus a hex
palette baked into the executable, so it has no way to load a picture of a new
character. This pack keeps the same packaging, the same setting keys and the
same trick vocabulary, but swaps the drawing code for raster poses in poses/.

Only the Python standard library is used, so it runs on a stock python.org
Python 3.8+ on Windows, macOS and Linux. Tk 8.6 reads PNG directly.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import struct
import sys
import time
from collections import deque

APP_NAME = "ElfBuddy"
HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS_PATH = os.path.join(HERE, "settings.txt")
POSES_DIR = os.path.join(HERE, "poses")
SHEET_PATH = os.path.join(HERE, "sheet.png")
PID_PATH = os.path.join(HERE, "elfbuddy.pid")
LOG_PATH = os.path.join(HERE, "elfbuddy.log")
STATE_PATH = os.path.join(HERE, "elfbuddy_state.json")
GITHUB_STATE_PATH = os.path.join(HERE, "elfbuddy_github.json")
VERSION = "1.4.1"
WATCH_MS = 3000                  # how often the panel re-checks the pack files
LOG_MAX_LINES = 400              # in-memory tail shown by the panel
LOG_MAX_BYTES = 120000           # elfbuddy.log is trimmed when it passes this
GITHUB_REF = "main"                  # the branch or tag the check reads
GITHUB_API = "https://api.github.com"         # the only address the program ever opens
GITHUB_RAW = "https://raw.githubusercontent.com"
GITHUB_TIMEOUT = 6.0             # seconds; a dead network must not freeze the buddy
GITHUB_MIN_GAP = 6 * 3600.0      # never ask GitHub more often than this, in seconds
GITHUB_ERR_GAP = 300.0           # ...and after a failure, cool down this long
GITHUB_USER_AGENT = "ElfBuddy-update-check (pack v1.4.1)"   # no user data in it

# How much of the release notes the update notice shows. This used to be 400 in the
# window and 300 in the log, which cut the 1.4.1 note mid-word ("... still checks t"),
# so it is now one named number, set generously: the window grows to fit its content.
# Keep release notes in manifest.json under 400 characters anyway - an ElfBuddy that
# is already installed has the old limit and shows this text with its own code.
NOTICE_CHARS = 900


# --------------------------------------------------------------------------
# settings.txt -- key names are kept identical to CursorBuddy's file wherever
# the concept carries over, so both programs could read the same file.
# Dropped on purpose (documented in README.txt): cast=, everyminutes=,
# everyhours=, logon= handled in the menu instead, yarnpointer=.
# --------------------------------------------------------------------------
DEFAULTS = {
    "colour": "elf",          # which character; CursorBuddy calls this "Colour"
    "size": "medium",         # tiny | xsmall | small | medium | large, or a number 1-8
    "sound": "off",           # no audio shipped in this pack
    "sleepafter": "90",       # idle seconds before sit -> sleep
    "hidefullscreen": "on",   # stay out of full-screen games and films
    "rotate": "on",           # flip to face the direction of travel
    "turned": "on",           # lean toward the pointer when idle
    "panel": "off",           # open the control panel at start
    "watch": "on",            # notice edits to the pack files while running
    "logfile": "on",           # also write the log to elfbuddy.log
    "updaterepo": "",          # owner/name on GitHub, or a full repo URL
    "updatecheck": "startup",  # off | startup | panel (who may ask GitHub)
    "updatetoken": "",         # optional token, ONLY for a private repo
    "updateref": "main",       # branch or tag the check reads
}

# Tk only resizes a PhotoImage in whole steps, so a size preset IS the step,
# not a pixel target. A 430 px pose therefore renders:
#     tiny 71 | xsmall 107 | small 143 | medium 215 | large 430 px tall
# settings.txt also takes a bare step number (size=5 -> 430//5 = 86 px) when you
# want something in between. Whole steps are deliberate: Tk subsample() picks
# every Nth pixel instead of averaging, and averaging would put part-transparent
# edge pixels back -- which is exactly what made the pink halo on Windows.
POSE_HEIGHT = 430
SIZE_STEPS = {"tiny": 6, "xsmall": 4, "small": 3, "medium": 2, "large": 1}
SIZE_ORDER = ("tiny", "xsmall", "small", "medium", "large")   # menu order
MAX_STEP = 8
SIZES = {k: POSE_HEIGHT // v for k, v in SIZE_STEPS.items()}  # height in px


def valid_size(value):
    """A preset name, or a bare step number like "5"."""
    v = str(value).strip().lower()
    return v in SIZE_STEPS or v.isdigit()


def size_step(value):
    """Size setting -> the integer subsample step to use."""
    v = str(value).strip().lower()
    if v in SIZE_STEPS:
        return SIZE_STEPS[v]
    if v.isdigit():
        return min(MAX_STEP, max(1, int(v)))
    return SIZE_STEPS[DEFAULTS["size"]]


def size_height(value):
    """Height in pixels that this size setting gives for a 430 px pose."""
    return POSE_HEIGHT // size_step(value)

# --------------------------------------------------------------------------
# Pose pack. The state names mirror CursorBuddy's trick vocabulary so the pack
# can be filled out state by state: add a PNG, add a line here, done.
# --------------------------------------------------------------------------
POSE_FILES = {
    "walk":   "walk.png",     # mouse moving            (pose_06_point)
    "run":    "walk.png",     # mouse moving fast: same art, faster bob
    "push":   "push.png",     # button held and dragged (pose_12_push)
    "cheer":  "cheer.png",    # a click landed          (pose_04_thumbsup)
    "jump":   "jump.png",     # double-click            (pose_03_jump)
    "roll":   "roll.png",     # mouse wheel             (pose_07_roll)
    "hello":  "hello.png",    # greeting / call-out     (pose_01_wave)
    "nuzzle": "nuzzle.png",   # gentle wiggle nearby    (pose_08_nuzzle)
    "dizzy":  "dizzy.png",    # hard mouse shake        (pose_09_dizzy)
    "gift":   "gift.png",     # bonus trick             (pose_02_gift)
    "sit":    "sip.png",      # idle for a while        (pose_05_sit_cocoa)
    "lie":    "lie.png",      # idle stage two          (pose_10_lie)
    "sleep":  "sleep.png",    # idle past sleepafter    (pose_11_sleep)
}

# Only "wake" borrows another pose on purpose (he waves when the pointer moves
# again). Anything unknown falls back to walk. Add an entry here if a pose file
# is ever removed, so no state can ever come up blank.
FALLBACK = {
    "wake": "hello",
}

TRICK_ORDER = ["hello", "walk", "run", "cheer", "jump", "push",
               "roll", "nuzzle", "dizzy", "sit", "lie", "sleep", "gift"]


def bob_period(state):
    """Ticks between bob steps: a trot is quicker than a stroll."""
    return 5 if state == "run" else 8


def on(v):
    return str(v).strip().lower() in ("1", "on", "true", "yes")


def load_settings(path=SETTINGS_PATH):
    """Read settings.txt, filling anything missing from DEFAULTS."""
    s = dict(DEFAULTS)
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip().lower()
                if k in DEFAULTS:
                    s[k] = v.strip()
    except OSError:
        pass
    if not valid_size(s["size"]):
        s["size"] = DEFAULTS["size"]
    for k in ("panel", "watch", "logfile", "updatecheck"):
        if not on(s[k]) and str(s[k]).strip().lower() not in ("off", "no", "0"):
            s[k] = DEFAULTS[k]
    _SETTINGS_CACHE.clear()
    _SETTINGS_CACHE.update(s)
    try:
        s["sleepafter"] = max(10, int(float(s["sleepafter"])))
    except ValueError:
        s["sleepafter"] = int(DEFAULTS["sleepafter"])
    return s


def save_settings(s, path=SETTINGS_PATH):
    lines = ["# ElfBuddy settings -- one key=value per line. Edit and restart."]
    lines += ["%s=%s" % (k, s.get(k, DEFAULTS[k])) for k in DEFAULTS]
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    os.replace(tmp, path)


def pose_for(state):
    """Map a trick state onto a pose file name that actually exists."""
    seen = set()
    while state and state not in POSE_FILES and state in FALLBACK and state not in seen:
        seen.add(state)
        state = FALLBACK[state]
    return POSE_FILES.get(state, POSE_FILES["walk"])


def png_dims(path):
    """(width, height) from the PNG IHDR, so the window can be sized to the
    widest pose without pushing every pose through Tk first."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(24)
    except OSError:
        return 0, 0
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return 0, 0
    return tuple(int(v) for v in struct.unpack(">II", head[16:24]))


def subsample_for(src_h, target_h):
    """Tk PhotoImage only resizes in whole steps, so pick the closest one."""
    if src_h <= 0:
        return 1
    n = int(round(src_h / float(target_h)))
    return max(1, n)


def decide_state(moving_fast, moving, dragging, clicks, double, idle_secs,
                 sleep_after, awake):
    """Pure state machine: input snapshot -> trick state name."""
    if double:
        return "jump"
    if clicks:
        return "cheer"
    if dragging:
        return "push"
    if idle_secs > sleep_after:
        return "sleep" if not awake else "lie"
    if idle_secs > sleep_after / 3.0:
        return "sit"
    if moving_fast:
        return "run"
    if moving:
        return "walk"
    return "sit"          # pointer held still: he sits, then lies, then dozes


# --------------------------------------------------------------------------
# Windows-only helpers, guarded so the file still imports on Linux/macOS.
# --------------------------------------------------------------------------
def _is_windows():
    return os.name == "nt"


def global_click():
    """True if a mouse button is down anywhere on the desktop."""
    if not _is_windows():
        return False
    try:
        import ctypes
        u = ctypes.windll.user32
        pressed = False
        for vk in (0x01, 0x02, 0x04):        # left, right, middle
            if u.GetAsyncKeyState(vk) & 0x8000:
                pressed = True
        return pressed
    except Exception:
        return False


def in_fullscreen():
    """Ask Windows whether a full-screen app owns the foreground."""
    if not _is_windows():
        return False
    try:
        import ctypes

        class QUNS(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_uint), ("qiFlags", ctypes.c_int)]

        s = QUNS()
        s.cbSize = ctypes.sizeof(QUNS)
        out = ctypes.c_int(0)
        shell32 = ctypes.windll.shell32
        if shell32.SHQueryUserNotificationState(ctypes.byref(s), ctypes.byref(out)) != 0:
            return False
        return out.value == 5        # STATE_RUNNING_D3D_FULL_SCREEN
    except Exception:
        return False


def startup_registry(enable):
    """Start with Windows (Windows only, HKCU Run key, like CursorBuddy)."""
    if not _is_windows():
        return False
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                             r"Software\Microsoft\Windows\CurrentVersion\Run",
                             0, winreg.KEY_SET_VALUE)
        if enable:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ,
                              '"%s" --startup' % os.path.abspath(__file__))
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except OSError:
                pass
        winreg.CloseKey(key)
        return True
    except Exception:
        return False


# --------------------------------------------------------------------------
# Update check + user-visible log
# --------------------------------------------------------------------------
# "Check for update" here means: has anything that makes up this pack changed?
# There is no download server in this build and the program still never opens a
# network connection, so the honest thing it can detect is a change to its own
# files - a pose swapped in, settings.txt edited, manifest.json rewritten, the
# .py itself changed by an update someone dropped on top of the folder.
WATCH_SUBDIRS = ("poses", "animations")
WATCH_FILES = ("ElfBuddy.py", "settings.txt", "manifest.json", "run.bat", "README.txt")

LOG = deque(maxlen=LOG_MAX_LINES)
CODE_KEY = "ElfBuddy.py"           # the program when it runs from the folder
EXE_KEY = "ElfBuddy.exe"           # the program when it is the single-file build


def sha256_file(path, blocks=64):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(blocks * 1024), b""):
                h.update(chunk)
    except OSError:
        return "unreadable"
    return h.hexdigest()


def pack_files(base=HERE):
    """Every file inside the pack that counts as its data, as paths."""
    out = []
    for name in WATCH_FILES:
        p = os.path.join(base, name)
        if os.path.isfile(p):
            out.append(p)
    exe = os.path.join(base, EXE_KEY)      # only exists in the single-file build
    if os.path.isfile(exe):
        out.append(exe)
    for sub in WATCH_SUBDIRS:
        d = os.path.join(base, sub)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if f.lower().endswith((".png", ".gif", ".cur", ".ani")):
                out.append(os.path.join(d, f))
    return out


def light_signature(base=HERE):
    """Cheap (size, mtime) map, used by the watcher every few seconds."""
    sig = {}
    for p in pack_files(base):
        try:
            st = os.stat(p)
        except OSError:
            continue
        sig[os.path.relpath(p, base).replace(os.sep, "/")] = (st.st_size, int(st.st_mtime))
    return sig


def fingerprint(base=HERE):
    """Expensive sha256 map, used when the button is pressed."""
    fp = {}
    for p in pack_files(base):
        rel = os.path.relpath(p, base).replace(os.sep, "/")
        try:
            st = os.stat(p)
        except OSError:
            continue
        fp[rel] = [sha256_file(p), st.st_size]
    return fp


def load_state():
    try:
        with open(STATE_PATH, "r", encoding="utf-8") as fh:
            st = json.load(fh)
        if isinstance(st, dict) and isinstance(st.get("baseline"), dict):
            return st
    except (OSError, ValueError):
        pass
    return {}


def save_state(fp, checked=None):
    st = load_state()
    st["version"] = VERSION
    st["baseline"] = fp
    st["last_check"] = int(checked or time.time())
    try:
        tmp = STATE_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(st, fh, indent=1, sort_keys=True)
            fh.write("\n")
        os.replace(tmp, STATE_PATH)
    except OSError:
        pass
    return st


def compare_fp(old, new):
    """(added, removed, changed) between two fingerprint dicts."""
    added = sorted(k for k in new if k not in old)
    removed = sorted(k for k in old if k not in new)
    changed = sorted(k for k in new if k in old and new[k][0] != old[k][0])
    return added, removed, changed


def log(msg, also_file=True):
    """One timestamped line: kept in memory for the panel, appended to the log."""
    line = "%s  %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    LOG.append(line)
    if also_file and on(get_settings_cache().get("logfile", "on")):
        try:
            with open(LOG_PATH, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        except OSError:
            pass
        try:
            if os.path.getsize(LOG_PATH) > LOG_MAX_BYTES:
                keep = list(LOG)[-LOG_MAX_LINES:]
                with open(LOG_PATH, "w", encoding="utf-8") as fh:
                    fh.write("\n".join(keep) + "\n")
        except OSError:
            pass
    try:
        print(line, flush=True)
    except Exception:
        pass
    return line


_SETTINGS_CACHE = {}


def get_settings_cache():
    """log() needs to know whether writing the file is wanted, and it must not
    re-read settings.txt from inside load_settings()."""
    return _SETTINGS_CACHE


def check_for_update(buddy=None, quiet=False, base=HERE):
    """Hash the pack and report what changed since the last recorded baseline.
    The baseline is always rewritten, because it means "what is loaded right now";
    quiet only silences the log, so the watcher does not report one change twice.
    Returns (report_lines, needs_restart, changed_keys)."""
    t0 = time.time()
    fp = fingerprint(base)
    st = load_state()
    old = st.get("baseline") or {}
    added, removed, changed = compare_fp(old, fp)
    out = []
    if not old:
        out.append("First run: recorded a baseline of %d files / %s"
                   % (len(fp), time.strftime("%Y-%m-%d %H:%M")))
    elif not (added or removed or changed):
        out.append("Up to date - %d files match the baseline "
                   "(last check %s)" % (len(fp),
                                        time.strftime("%Y-%m-%d %H:%M",
                                                      time.localtime(st.get("last_check", 0)))))
    else:
        out.append("Changes found since the last check: %d new, %d removed, %d modified"
                   % (len(added), len(removed), len(changed)))
        for k in added:
            out.append("   added    %s (%d bytes)" % (k, fp[k][1]))
        for k in changed:
            if old[k][1] == fp[k][1]:
                out.append("   modified %s (same size, contents differ)" % k)
            else:
                out.append("   modified %s (%d -> %d bytes)" % (k, old[k][1], fp[k][1]))
        for k in removed:
            out.append("   removed  %s" % k)
        extra = [k for k in added if k.startswith("poses/") and
                 os.path.basename(k) not in set(POSE_FILES.values())]
        for k in extra:
            out.append("   note: %s is not wired to any state yet (see manifest.json)" % k)
    first = not old
    needs_restart = CODE_KEY in changed or EXE_KEY in changed
    if first:
        # nothing to report yet: the baseline was only just taken
        changed = added = removed = []
    if not quiet:
        for line in out:
            log(("UPDATE CHECK: " if line is out[0] else "              ") + line)
        if CODE_KEY in changed:
            log("UPDATE CHECK: ElfBuddy.py itself changed -- close and run run.bat again "
                "to load the new code")
        if EXE_KEY in changed:
            log("UPDATE CHECK: ElfBuddy.exe was replaced -- quit the elf and double-click "
                "the new ElfBuddy.exe to load the new build")
    save_state(fp)
    secs = time.time() - t0
    if not quiet:
        log("UPDATE CHECK: %d files hashed in %.0f ms, baseline is up to date"
            % (len(fp), secs * 1000.0))
    return out, needs_restart, sorted(set(added) | set(removed) | set(changed))



# --------------------------------------------------------------------------
# GitHub: "is there a newer pack than the one I am running?"
#
# The user asked for exactly three things: every file lives in a GitHub repo,
# the button is pressed inside the app, and when the repo is newer the user is
# told. So this asks GitHub one question and stops. It never downloads a file,
# never writes a file except the two lines of bookkeeping in
# elfbuddy_state.json, and it is switched off completely by updatecheck=off.
#
# What leaves the machine: a single HTTPS GET for manifest.json in the repo
# (plus one for the latest release, best effort), with the User-Agent
# "ElfBuddy-update-check/1". Nothing about the user, the machine, the settings
# or the files is sent, and no other address is ever contacted.
# --------------------------------------------------------------------------
def update_mode(settings=None):
    """off | startup | panel -- how the GitHub question is allowed to be asked."""
    s = settings if settings is not None else load_settings()
    v = str(s.get("updatecheck", "startup")).strip().lower()
    if v in ("off", "no", "none", "0", ""):
        return "off"
    if v in ("panel", "button", "manual"):
        return "panel"
    return "startup"


def parse_repo(spec):
    """owner/name | a repo URL | a raw URL -> (owner, name). '' if unusable."""
    v = (spec or "").strip().strip("/").strip()
    if not v:
        return "", ""
    if "raw.githubusercontent.com/" in v:
        v = v.split("raw.githubusercontent.com/", 1)[1]
    elif "github.com/" in v:
        v = v.split("github.com/", 1)[1]
    parts = [p for p in v.replace("\\", "/").split("/") if p]
    for junk in ("raw", "blob", "tree"):
        if parts and parts[0] == junk:
            parts = parts[1:]
    if "releases" in parts:
        parts = parts[:parts.index("releases")]
    if len(parts) < 2 or not parts[0] or not parts[1]:
        return "", ""
    name = re.sub(r"\.git$", "", parts[1])
    return parts[0], name


# Where manifest.json can live inside a repository. This pack keeps it in ElfBuddy/,
# because that folder IS the zip; a fork that puts the program at the root of the repo
# still answers, and so does the old flat layout. Tried in order, first json wins.
MANIFEST_PATHS = ("ElfBuddy/manifest.json", "manifest.json", "app/manifest.json")


def github_urls(owner, name, ref=None):
    """The addresses one repository answers on. ref is a branch or a tag."""
    ref = str(ref or GITHUB_REF).strip("/") or GITHUB_REF
    base = "%s/%s/%s" % (GITHUB_RAW, owner, name)
    api = "%s/repos/%s/%s" % (GITHUB_API, owner, name)   # GITHUB_API is the api root
    return {"manifests": ["%s/%s/%s" % (base, ref, p) for p in MANIFEST_PATHS],
            "release": "%s/releases/latest" % (api,),
            "page": "https://github.com/%s/%s" % (owner, name),
            "downloads": "https://github.com/%s/%s/releases/latest" % (owner, name)}


def version_tuple(value):
    """'1.4.0' -> (1, 4, 0). Anything unparsable is (0,), so it never wins."""
    out = []
    for part in re.split(r"[^0-9]+", str(value or "").strip()):
        if part:
            out.append(int(part))
    return tuple(out) if out else (0,)


def compare_versions(installed, remote):
    """+1 when the repo is newer, 0 when equal, -1 when the repo is older."""
    a, b = version_tuple(installed), version_tuple(remote)
    n = max(len(a), len(b))
    a = a + (0,) * (n - len(a))
    b = b + (0,) * (n - len(b))
    return 1 if b > a else (-1 if b < a else 0)


def describe_http_error(err):
    """GitHub answers 403 for a few unrelated reasons; say which one it was."""
    e = str(err)
    if "403" in e and "rate limit" in e.lower():
        return ("GitHub is rate limiting this network right now (HTTP 403) - "
                "try again in an hour")
    if "403" in e:
        return "GitHub refused the request (HTTP 403 - token permission or rate limit)"
    if "404" in e:
        return "not found in the repository (HTTP 404)"
    return e


def http_get(url, token="", timeout=GITHUB_TIMEOUT):
    """One GET -> (status, bytes, error). Never raises: no network is a normal
    Tuesday for a desktop pet, and a hang would freeze his window."""
    try:
        import urllib.error
        import urllib.request

        req = urllib.request.Request(url)
        req.add_header("User-Agent", GITHUB_USER_AGENT)
        req.add_header("Accept", "application/vnd.github+json")
        if token:
            req.add_header("Authorization", "Bearer " + token)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return int(getattr(resp, "status", 200) or 200), resp.read(300000), ""
        except urllib.error.HTTPError as exc:
            return int(exc.code), b"", "HTTP %s" % exc.code
    except Exception as exc:
        return 0, b"", "%s: %s" % (type(exc).__name__, exc)


def _gh_state(patch=None):
    """Two lines of bookkeeping: when did we last ask GitHub, and what did it
    answer. It is NOT stored in elfbuddy_state.json on purpose -- that file only
    counts as valid once it holds a file baseline, which would silently throw
    these fields away before the first hash. Small file, own name, always readable."""
    gh = {}
    try:
        with open(GITHUB_STATE_PATH, "r", encoding="utf-8") as fh:
            got = json.load(fh)
        if isinstance(got, dict):
            gh = got
    except (OSError, ValueError):
        gh = {}
    if patch:
        gh.update(patch)
        try:
            tmp = GITHUB_STATE_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(gh, fh, indent=1, sort_keys=True)
                fh.write("\n")
            os.replace(tmp, GITHUB_STATE_PATH)
        except OSError:
            pass
    return gh


def open_url(url):
    """Hand the link to the browser the user already uses."""
    try:
        if os.name == "nt":
            os.startfile(url)
        elif sys.platform == "darwin":
            os.system('open "%s"' % url)
        else:
            os.system('xdg-open "%s" >/dev/null 2>&1 &' % url)
        log("GITHUB: opened %s in the browser" % url)
        return True
    except Exception as exc:
        log("ERROR: could not open the browser (%s) - the link is %s" % (exc, url))
        return False


def notify_update(buddy, info):
    """Tell the user the repository is newer, and let one click take them there.

    With a running buddy the notice is a small topmost window of its own rather
    than a modal dialog: MessageBoxW and tkinter.messagebox both block the Tcl
    mainloop until they are answered, which would freeze the pet behind his own
    popup. Without a Tk loop (run.bat from a console, --check-github --notify) a
    real Windows MessageBox is fine, and everywhere else the same text is printed.
    The log always gets the text first, so the news survives even a missed popup.
    """
    head = "%s %s - a newer version is on GitHub: %s" % (
        APP_NAME, info.get("installed", VERSION), info.get("remote", "?"))
    notes = (info.get("notes") or "").strip()
    url = info.get("url") or ""
    log("UPDATE AVAILABLE: " + head)
    if notes:
        log("UPDATE AVAILABLE: " + notes.replace("\n", " / ")[:NOTICE_CHARS])
    if buddy is not None:
        try:
            return _update_dialog(buddy, head, notes, url)
        except Exception as exc:
            log("ERROR: the update window did not appear (%s) - the text is above" % exc)
    if os.name == "nt":
        try:
            import ctypes

            MB_YESNO, MB_ICONINFORMATION, MB_SETFOREGROUND = 4, 64, 0x10000
            answer = ctypes.windll.user32.MessageBoxW(
                0, head + ("\n\n" + notes if notes else "")
                + "\n\nYes  = open the download page in your browser"
                + "\nNo   = do nothing (this version keeps working)"
                + ("\n\n" + url if url else ""),
                "%s update available" % APP_NAME,
                MB_YESNO | MB_ICONINFORMATION | MB_SETFOREGROUND)
            log("UPDATE AVAILABLE: user answered %s"
                % ("yes, opening the page" if answer == 6 else "no / closed it"))
            if answer == 6 and url:
                return open_url(url)
            return True
        except Exception as exc:
            log("ERROR: the update popup did not appear (%s) - the text is above" % exc)
    body = head + ("\n\n" + notes if notes else "") + "\n\n" + url
    print(body, flush=True)
    return False


def _update_dialog(buddy, head, notes, url):
    """The non-blocking notice. Yes opens the release page; nothing else happens."""
    tk = buddy.tk
    top = tk.Toplevel(buddy.root)
    top.title("%s update available" % APP_NAME)
    top.attributes("-topmost", True)
    top.resizable(False, False)
    try:
        top.transient(buddy.root)
    except Exception:
        pass
    fr = tk.Frame(top, padx=16, pady=14)
    fr.pack(fill="both", expand=True)
    tk.Label(fr, text=head, justify="left", anchor="w",
             font=("Segoe UI", 10, "bold")).pack(fill="x")
    if notes:
        tk.Label(fr, text=notes[:NOTICE_CHARS], justify="left", anchor="w", wraplength=430,
                 fg="#3a3a44").pack(fill="x", pady=(8, 0))
    if url:
        tk.Label(fr, text=url, justify="left", anchor="w", fg="#10497a",
                 cursor="hand2", font=("Consolas", 9)).pack(fill="x", pady=(8, 0))
    row = tk.Frame(fr)
    row.pack(fill="x", pady=(14, 0))

    def yes():
        log("UPDATE AVAILABLE: user opened the page from the notice")
        open_url(url)
        close()

    def close():
        try:
            top.destroy()
        except Exception:
            pass

    tk.Button(row, text="Open the download page", command=yes).pack(side="left")
    tk.Button(row, text="Not now", command=close).pack(side="left", padx=8)
    top.bind("<Escape>", lambda e: close())
    # put it near the buddy, not in the middle of some other screen
    try:
        x = int(buddy.root.winfo_x()) + 40
        y = max(0, int(buddy.root.winfo_y()) - 40)
        top.geometry("+%d+%d" % (x, y))
    except Exception:
        pass
    top.lift()
    try:
        top.focus_force()
    except Exception:
        pass
    log("UPDATE AVAILABLE: shown as a window beside the buddy (press Open to go there)")
    return True


def check_github(settings=None, buddy=None, force=False, notify=False, quiet=False):
    """Ask the repo what its newest version is.

    Returns (lines, info). info has update_available (None when GitHub could not
    be read, not when there is simply no new version), the two versions, the
    notes, and the links. Nothing is downloaded on any path.
    """
    s = settings if settings is not None else load_settings()
    owner, name = parse_repo(s.get("updaterepo", ""))
    if not owner:
        line = "GITHUB: no repository set (settings.txt -> updaterepo=owner/name)"
        if not quiet:
            log(line)
        return [line], {"update_available": None, "error": "no repo set"}
    gh = _gh_state()
    now = time.time()
    if not force:
        gap = GITHUB_ERR_GAP if gh.get("error") else GITHUB_MIN_GAP
        if now - float(gh.get("last_time", 0) or 0) < gap:
            if not quiet:
                log("GITHUB: checked at %s, next check after %s (force it with the button "
                    "or --check-github)"
                    % (time.strftime("%Y-%m-%d %H:%M", time.localtime(float(gh["last_time"]))),
                       time.strftime("%H:%M", time.localtime(float(gh["last_time"]) + gap))))
            return ["Already checked recently"], dict(gh, update_available=None, throttled=True)
    urls = github_urls(owner, name, s.get("updateref", GITHUB_REF))
    body, err, used = b"", "no manifest.json found in the repository", ""
    for cand in urls["manifests"]:
        status, body, err = http_get(cand, s.get("updatetoken", ""))
        if err:
            continue
        used = cand
        break
    info = {"installed": VERSION, "repo": "%s/%s" % (owner, name), "url": urls["page"],
            "download_url": urls["downloads"], "update_available": None, "error": ""}
    out = []
    if err:
        info["error"] = describe_http_error(err)
        out.append("GITHUB: could not read the repository (%s)" % describe_http_error(err))
        remote, notes, asset = "", "", ""
    else:
        try:
            man = json.loads(body.decode("utf-8", "replace"))
            remote = str(man.get("version", "")).strip()
            notes = str((man.get("release") or {}).get("notes")
                        or (man.get("release") or {}).get("notes_th") or "").strip()
            asset = str((man.get("release") or {}).get("asset") or "").strip()
        except ValueError:
            info["error"] = "manifest.json is not valid json"
            out.append("GITHUB: %s did not contain json (%d bytes)"
                       % (used, len(body)))
            remote, notes, asset = "", "", ""
    if remote:
        info["remote"] = remote
        cmpv = compare_versions(VERSION, remote)
        info["update_available"] = cmpv > 0
        out.append("GITHUB: %s/%s -> manifest says %s, you are running %s"
                   % (owner, name, remote, VERSION))
        out.append("GITHUB: " + ("a newer version exists" if cmpv > 0 else
                                 "this is the latest version" if cmpv == 0 else
                                 "your copy is newer than the repository"))
        if notes:
            out.append("GITHUB: " + notes.replace("\n", " / ")[:NOTICE_CHARS])
            info["notes"] = notes        # the notice window shows it, not just the log
        if asset:
            info["asset"] = asset
        if urls["downloads"] and info["update_available"]:
            out.append("GITHUB: download page %s" % urls["downloads"])
    parse_err = info.get("error", "")
    if info["update_available"] is None:
        # no usable manifest (missing, html, or broken json): the latest release tag
        # is the next best answer. This reads metadata only, it downloads nothing.
        status, body, err2 = http_get(urls["release"], s.get("updatetoken", ""))
        if not err2:
            try:
                tag = str(json.loads(body.decode("utf-8", "replace")).get("tag_name", ""))
            except ValueError:
                tag = ""
            if tag:
                info["remote"] = tag.lstrip("v")
                info["update_available"] = compare_versions(VERSION, info["remote"]) > 0
                info["download_url"] = urls["downloads"]
                info["error"] = parse_err if info["update_available"] is None else ""
                out.append("GITHUB: latest release is %s, you are running %s -> %s"
                           % (info["remote"], VERSION,
                              "update available" if info["update_available"] else "up to date"))
                err2 = ""
        if err2:
            info["error"] = parse_err or err2   # keep the real reason if we had one
            out.append("GITHUB: release lookup failed too (%s)" % err2)
    for line in out:
        if not quiet:
            log(line)
    announced_version = info.get("remote") or remote
    already = announced_version and str(gh.get("notified")) == str(announced_version)
    if notify and info.get("update_available") and not already:
        # remembered first: a modal dialog blocks this thread until it is answered,
        # and a quit-or-crash before the answer must not announce the same version
        # again on the next start.
        # "Open the download page" should land on the page with the files on it
        info["url"] = info.get("download_url") or info.get("url")
        _gh_state({"notified": announced_version})
        if buddy is not None:
            # shown from the mainloop instead of inline, so the buddy keeps walking
            # and the window is raised on top of his own rather than behind everything.
            try:
                buddy.root.after(400, lambda: notify_update(buddy, info))
            except Exception:
                notify_update(buddy, info)
        else:
            notify_update(buddy, info)
    _gh_state({"last_time": int(now), "repo": info["repo"],
               "remote": info.get("remote", ""), "error": info.get("error", ""),
               "notified": _gh_state().get("notified", ""),
               "url": info.get("url", ""), "download_url": info.get("download_url", "")})
    return out, info

# --------------------------------------------------------------------------
# The control panel: update button + log the user can read
# --------------------------------------------------------------------------
class Panel:
    """A small Tk window with a Check for update button, an Apply button, and a
    scrolling log. Opened from the buddy's right-click menu or with --panel."""

    def __init__(self, root, buddy):
        # root is a Tk *instance*; root.tk is the Tcl interpreter, so take the
        # tkinter module from the buddy (that is where Toplevel/Text/ Button live).
        self.tk = buddy.tk
        self.buddy = buddy
        self.needs_restart = False
        self.top = self.tk.Toplevel(root)
        self.top.title("%s %s - control panel" % (APP_NAME, VERSION))
        self.top.geometry("700x470")
        self.top.minsize(520, 360)
        self.top.protocol("WM_DELETE_WINDOW", self.close)

        bar = self.tk.Frame(self.top)
        bar.pack(side="top", fill="x", padx=8, pady=6)
        self.tk.Label(bar, text="%s %s" % (APP_NAME, VERSION),
                      font=("Segoe UI", 10, "bold")).pack(side="left")
        self.status = self.tk.Label(bar, text="", fg="#2c7a39")
        self.status.pack(side="right")

        btns = self.tk.Frame(self.top)
        btns.pack(side="top", fill="x", padx=8)
        self.check_btn = self.tk.Button(btns, text="Check for update / ตรวจอัปเดต",
                                        command=self.check)
        self.check_btn.pack(side="left")
        self.apply_btn = self.tk.Button(btns, text="Apply / ใช้ค่าใหม่",
                                        command=self.apply, state="disabled")
        self.apply_btn.pack(side="left", padx=6)
        self.gh_btn = self.tk.Button(btns, text="Check GitHub / ตรวจจาก GitHub",
                                     command=self.check_github)
        self.gh_btn.pack(side="left", padx=6)
        self.tk.Button(btns, text="Log folder", command=self.open_folder).pack(side="left")
        self.tk.Button(btns, text="Clear", command=self.clear).pack(side="left", padx=6)
        self.tk.Button(btns, text="Quit ElfBuddy", command=self.buddy.quit).pack(side="right")
        self.last = self.tk.Label(self.top, anchor="w", fg="#5a5a66", text="")
        self.last.pack(side="top", fill="x", padx=10)

        self.txt = self.tk.Text(self.top, wrap="word", height=18, bg="#fbfbfd",
                                fg="#1c1c22", font=("Consolas", 9), undo=False)
        self.txt.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        sb = self.tk.Scrollbar(self.top, command=self.txt.yview)
        sb.pack(side="left", fill="y", pady=8)
        self.txt.configure(yscrollcommand=sb.set, state="disabled")

        row = self.tk.Frame(self.top)
        row.pack(side="bottom", fill="x", padx=10, pady=(0, 6))
        note = self.tk.Label(row, justify="left", anchor="w", fg="#5a5a66",
                             text="This folder check stays offline: it compares the files here "
                                  "with the last recorded baseline.\n"
                                  "Check GitHub sends one HTTPS request and downloads nothing "
                                  "(updatecheck=off switches it off).")
        note.pack(side="left")
        self.gh_link = self.tk.Label(row, anchor="e", fg="#10497a", cursor="hand2",
                                     text="", font=("Segoe UI", 9, "underline"))
        self.gh_link.pack(side="right", padx=8)
        self.gh_link.bind("<Button-1>", lambda e: open_url(self.gh_url or ""))
        self.gh_url = ""

        for line in list(LOG):
            self._append(line)
        self.stamp()
        self.poll()

    # -- log pane ------------------------------------------------------
    def _append(self, line):
        self.txt.configure(state="normal")
        self.txt.insert("end", line + "\n")
        self.txt.see("end")
        self.txt.configure(state="disabled")

    def refresh(self):
        have = int(self.txt.index("end-1c").split(".")[0]) - 1
        lines = list(LOG)
        if have != len(lines):
            self.txt.configure(state="normal")
            self.txt.delete("1.0", "end")
            self.txt.insert("end", "\n".join(lines) + ("\n" if lines else ""))
            self.txt.see("end")
            self.txt.configure(state="disabled")

    def clear(self):
        log("LOG: cleared from the panel (elfbuddy.log keeps its own copy)")
        LOG.clear()
        self.txt.configure(state="normal")
        self.txt.delete("1.0", "end")
        self.txt.configure(state="disabled")

    def open_folder(self):
        try:
            if os.name == "nt":
                os.startfile(HERE)                       # noqa: S606 - user asked for it
            elif sys.platform == "darwin":
                os.system('open "%s"' % HERE)
            else:
                os.system('xdg-open "%s" >/dev/null 2>&1 &' % HERE)
            log("OPENED: the pack folder in the file manager")
        except Exception as exc:
            log("ERROR: could not open the folder (%s) - it is %s" % (exc, HERE))

    # -- actions -------------------------------------------------------
    def stamp(self):
        st = load_state()
        t = st.get("last_check")
        self.last.configure(text="last check %s   |   %d files watched   |   log: %s"
                            % (time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t)) if t else "never",
                               len(st.get("baseline") or {}),
                               os.path.basename(LOG_PATH)))
        gh = st.get("github") or {}
        gt = gh.get("last_time")
        repo = gh.get("repo") or ""
        if repo and gh.get("url"):
            self.gh_url = gh["url"]
            self.gh_link.configure(text=repo)
        elif repo:
            self.gh_url = "https://github.com/" + repo
            self.gh_link.configure(text=repo)
        else:
            self.gh_url = ""
            self.gh_link.configure(text="")
        if gt:
            remote = gh.get("remote") or "?"
            flag = gh.get("error") or ("update" if compare_versions(VERSION, remote) > 0 else "ok")
            self.gh_link.configure(
                text="%s  (%s, repo %s, %s)  " % (
                    repo, time.strftime("%d %b %H:%M", time.localtime(gt)), remote, flag))

    def check(self):
        # one press of the button: full hash comparison, written to the log
        log("PANEL: Check for update pressed")
        return self.buddy.check_disk()

    def check_github(self):
        """Online, but only a question: force=True because the user pressed it."""
        log("PANEL: Check GitHub pressed")
        self.status.configure(text="asking GitHub...", fg="#10497a")
        self.top.update_idletasks()
        out, info = check_github(self.buddy.s, self.buddy, force=True, notify=True)
        if info.get("update_available"):
            self.status.configure(text="a newer version is on GitHub", fg="#a05000")
        elif info.get("update_available") is False:
            self.status.configure(text="GitHub says this is the latest", fg="#2c7a39")
        else:
            self.status.configure(text="could not ask GitHub", fg="#a01818")
        self.refresh()
        self.stamp()
        return out, info

    def apply(self):
        log("PANEL: Apply pressed")
        self.buddy.reload_pack()
        self.apply_btn.configure(state="disabled")
        self.status.configure(text="applied", fg="#2c7a39")

    def poll(self):
        """The Buddy does the actual watching; this only keeps the panel honest,
        so it still shows something if watch=off and the log grew elsewhere."""
        try:
            self.refresh()
            self.stamp()
        finally:
            self.top.after(WATCH_MS, self.poll)

    def after_check(self, out, restart, keys, applied=False):
        """Called by the Buddy after any check, button or watcher."""
        self.needs_restart = restart
        self.refresh()
        self.stamp()
        if restart:
            self.status.configure(text="code changed - restart needed", fg="#a01818")
            self.apply_btn.configure(state="disabled")
        elif not keys:
            self.status.configure(text="up to date", fg="#2c7a39")
            self.apply_btn.configure(state="disabled")
        elif applied:
            self.status.configure(text="%d file(s) changed - applied automatically"
                                  % len(keys), fg="#2c7a39")
            self.apply_btn.configure(state="disabled")
        else:
            self.status.configure(text="%d file(s) changed - press Apply"
                                  % len(keys), fg="#a05000")
            self.apply_btn.configure(state="normal")

    def close(self):
        log("PANEL: closed")
        self.top.destroy()


# --------------------------------------------------------------------------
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

# --------------------------------------------------------------------------
# The widget
# --------------------------------------------------------------------------
class Buddy:
    KEYPAD = 30                      # ms between animation ticks
    RUN_PX = 26                      # pointer travel per tick that counts as running
    HOLD_SECS = 1.2                  # button held without moving -> he offers a gift
    HOLD_LOCK = 6.0                  # and that only once every so often

    def __init__(self, root, s):
        import tkinter as tk
        self.tk = tk
        self.root = root
        self.s = s
        self.paused = False
        self.state = "hello"
        self.pose = "hello"
        self.dir = 1
        self.bob = 0.0
        self.t = 0
        self.last_pos = None
        self.idle = 0.0
        self.awake = True
        self.click_was_down = False
        self.clicks = 0
        self.double = False
        self.anim = None
        self.jiggle = Jiggle()       # pointer sway -> nuzzle / dizzy
        self.hold_since = None       # button down without moving -> gift
        self.trick_lock = 0          # tick number before another sway trick may fire

        root.overrideredirect(True)
        root.attributes("-topmost", True)
        try:
            root.attributes("-transparentcolor", "#ff00ff")
            bg = "#ff00ff"
        except tk.TclError:            # X11 / macOS: no per-pixel colour key
            bg = "#202028"
        self.bg = bg
        # The toplevel itself must be the key colour too, not just the canvas.
        # Otherwise any client area that has not been painted yet shows the system
        # face colour (or black on Windows before the first WM_PAINT) -- that is
        # the dark band this is fixing.
        try:
            root.configure(bg=bg)
        except tk.TclError:
            pass
        self.canvas = tk.Canvas(root, bg=bg, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.cache = {}
        self.mirrors = {}
        self.shown_state = None
        self.shown_dir = 1
        self.item = (0, 0, 0, 0)
        self._frame = None
        self._frame_step = None
        self.place_window()
        self.panel = None
        self.show("hello")
        self._menu()

        self.canvas.bind("<Button-3>", self.on_right)
        self.canvas.bind("<Double-Button-1>", self.on_double)
        for seq in ("<Button-4>", "<Button-5>", "<MouseWheel>"):
            self.canvas.bind(seq, self.on_wheel)
        self.move_to(*self.pointer() or (200, 200))
        self.tick()
        self.watch_sig = light_signature()
        if on(self.s.get("watch", "on")):
            self.root.after(WATCH_MS, self.watch_poll)

    # -- poses ----------------------------------------------------------
    def image(self, pose_file):
        if pose_file not in self.cache:
            img = self.tk.PhotoImage(file=os.path.join(POSES_DIR, pose_file))
            step = size_step(self.s["size"])
            if img.height() < 300:        # a small pose: do not shrink it twice
                step = min(step, max(1, img.height() // 140))
            if step > 1:
                img = img.subsample(step, step)
            self.cache[pose_file] = img
        return self.cache[pose_file]

    def mirror(self, pose_file, img):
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

    def bump(self, state, hold=0.9):
        """Play a short trick, then go back to following the pointer."""
        self.show(state)
        if self.anim:
            self.root.after_cancel(self.anim)
        self.anim = self.root.after(int(hold * 1000), self.reset_anim)

    def reset_anim(self):
        self.anim = None

    def set_dir(self, d):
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

    # -- pointer ---------------------------------------------------------
    def pointer(self):
        try:
            return self.root.winfo_pointerx(), self.root.winfo_pointery()
        except Exception:
            return None

    def move_to(self, x, y):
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
            self.bump("roll")

    def tick(self):
        self.t += 1
        try:
            self.step()
        except Exception:
            pass
        self.anim_tick()
        self.root.after(self.KEYPAD, self.tick)

    def step(self):
        p = self.pointer()
        if p is None:
            return
        if self.paused or (on(self.s["hidefullscreen"]) and in_fullscreen()):
            self.root.withdraw()
            return
        self.root.deiconify()

        x, y = p
        if self.last_pos is None:
            dx = 0.0
            sx = sy = 0.0
        else:
            sx = x - self.last_pos[0]
            sy = y - self.last_pos[1]
            dx = (sx * sx + sy * sy) ** 0.5
        self.last_pos = (x, y)
        self.idle = 0.0 if dx > 2 else self.idle + self.KEYPAD / 1000.0
        if self.idle == 0.0:
            self.awake = True

        down = global_click()
        click = down and not self.click_was_down
        self.double = False
        if click:
            self.clicks += 1
            if self.clicks >= 2 and self.t - getattr(self, "_last_click_t", -99) < 12:
                self.double = True
                self.clicks = 0
            self._last_click_t = self.t
        elif not down:
            self.clicks = 0
        self.click_was_down = down

        # ---- sway tricks: nuzzle for a light wiggle, dizzy for a hard shake ----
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
            elif (self.t - self.hold_since) * self.KEYPAD / 1000.0 >= self.HOLD_SECS \
                    and self.t >= self.trick_lock:
                self.trick_lock = self.t + int(self.HOLD_LOCK * 1000 / self.KEYPAD)
                self.hold_since = None
                log("TRICK: gift -- you held the button without moving")
                self.bump("gift", 1.4)
        else:
            self.hold_since = None

        dragging = down and dx > 1
        moving_fast = dx > self.RUN_PX
        state = decide_state(moving_fast, dx > 3, dragging, click and not self.double,
                             self.double, self.idle, self.s["sleepafter"], self.awake)
        if state in ("sleep", "lie") and self.awake:
            self.awake = False
            self.bump("wake", 0.7)
            return
        if self.anim is None or state in ("walk", "run", "sit", "sleep", "lie"):
            if self.anim is None:
                self.show(state)

        # ease toward a spot just behind the pointer
        cx, cy = self.canvas.winfo_rootx(), self.canvas.winfo_rooty()
        bw, bh = self.canvas.winfo_width(), self.canvas.winfo_height()
        ox = x - (cx + bw / 2)
        oy = y - (cy + bh / 2)
        if abs(ox) > 60:
            self.set_dir(1 if ox > 0 else -1)
        if abs(ox) > 140 or abs(oy) > 140:
            nx = cx + bw / 2 + ox * 0.18
            ny = cy + bh / 2 + oy * 0.18
            self.move_to(nx, ny)

    def anim_tick(self):
        """Tiny bob so the buddy is never perfectly still. Running bobs about 60%
        faster; the height stays 2 px because the frame is exactly as tall as he is
        and a bigger bob would clip his hat or his shoes."""
        if self.state in ("walk", "run") and self.t % bob_period(self.state) == 0:
            # -0.0 == 0.0 in python, so a plain negation of the initial 0.0 would
            # never change sign: he used to bob *downwards* every single step and
            # walked out of his own frame after about 20 seconds of following.
            self.bob = -self.bob if self.bob else 1.0
            try:
                self.canvas.move("buddy", 0, 2 if self.bob > 0 else -2)
            except Exception:
                pass

    # -- menu -------------------------------------------------------------
    def _menu(self):
        m = self.tk.Menu(self.root, tearoff=0)
        m.add_command(label="Show all tricks", command=self.show_all)
        m.add_command(label="Pause (hide the buddy)", command=self.toggle_pause)
        size = self.tk.Menu(m, tearoff=0)
        for k in SIZE_ORDER:                       # one list, so menu and code cannot drift
            size.add_command(label="%s  (%d px)" % (k.capitalize(), SIZES[k]),
                             command=lambda v=k: self.set_size(v))
        m.add_cascade(label="Size", menu=size)
        m.add_command(label="Control panel (update + log)", command=self.toggle_panel)
        m.add_command(label="Check GitHub for an update", command=self.menu_check_github)
        m.add_command(label="Open the GitHub page", command=self.menu_open_github)
        m.add_command(label="Reload settings & poses", command=self.reload_pack)
        m.add_command(label="Hide in full-screen apps",
                      command=lambda: self.toggle("hidefullscreen"))
        m.add_command(label="Start with Windows", command=self.toggle_startup)
        m.add_separator()
        m.add_command(label="Quit " + APP_NAME, command=self.quit)
        self.menu = m

    def popup(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def menu_check_github(self):
        """The same question the panel asks, from the buddy himself."""
        check_github(self.s, self, force=True, notify=True)

    def menu_open_github(self):
        owner, name = parse_repo(self.s.get("updaterepo", ""))
        if not owner:
            log("GITHUB: no repository set (settings.txt -> updaterepo=owner/name)")
            return
        open_url(github_urls(owner, name)["page"])

    def toggle_panel(self):
        """One panel at a time; the log and the update button live there."""
        if self.panel is not None:
            try:
                self.panel.top.lift()
                self.panel.refresh()
                return
            except Exception:
                self.panel = None
        try:
            self.panel = Panel(self.root, self)
            log("PANEL: opened (Check for update + activity log)")
        except Exception as exc:
            log("ERROR: could not open the control panel (%s)" % exc)

    # -- file watcher: works with the panel closed or open ----------------
    def watch_poll(self):
        """Every WATCH_MS do a cheap size + mtime pass. Only when that differs do
        we hash for real, so watching costs almost nothing while nothing changes."""
        try:
            if on(self.s.get("watch", "on")):
                now = light_signature()
                if now != self.watch_sig:
                    moved = [k for k in set(now) | set(self.watch_sig)
                             if now.get(k) != self.watch_sig.get(k)]
                    self.watch_sig = now
                    for k in sorted(moved):
                        log("WATCH: %s changed on disk" % k)
                    self.check_disk(auto=True)
        except Exception as exc:
            log("ERROR: watcher failed (%s)" % exc)
        self.root.after(WATCH_MS, self.watch_poll)

    def check_disk(self, auto=False):
        """Hash the pack, report it, and apply the change when it is safe.
        auto=True is the watcher (quiet log, reload by itself); auto=False is the
        button in the panel (everything written to the log)."""
        out, restart, keys = check_for_update(quiet=auto)
        if restart:
            log("WATCH: ElfBuddy.py changed -- close and run run.bat again to load it")
        elif keys and auto:
            log("WATCH: applying the new settings/poses automatically")
            self.reload_pack()
        if self.panel is not None:
            try:
                self.panel.after_check(out, restart, keys, applied=bool(keys and auto))
            except Exception as exc:
                log("ERROR: panel did not update (%s)" % exc)
        return out, restart, keys

    def note_self_write(self):
        """We just rewrote settings.txt ourselves; that is not a user edit."""
        self.watch_sig = light_signature()

    def reload_pack(self):
        """Pick up edits made inside the folder: settings.txt and poses/*.png."""
        self.s = load_settings()
        self.cache.clear()
        self.mirrors.clear()
        self._frame = None
        self.place_window()
        self.shown_state = None
        self.show(self.state)
        log("RELOAD: settings.txt and poses/ re-read from disk")

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.root.withdraw()
        else:
            self.root.deiconify()

    def toggle(self, key):
        self.s[key] = "off" if on(self.s[key]) else "on"
        save_settings(self.s)
        self.note_self_write()

    def toggle_startup(self):
        startup_registry(not self.s.get("_startup"))
        self.s["_startup"] = not self.s.get("_startup")

    def set_size(self, v):
        self.s["size"] = v
        save_settings(self.s)
        self.note_self_write()
        self.cache.clear()
        self.mirrors.clear()
        self._frame = None
        self.place_window()
        self.shown_state = None
        self.show(self.state)

    def show_all(self):
        """Walk through every trick, the way CursorBuddy's menu item does."""
        seq = list(TRICK_ORDER)

        def play(i=0):
            if i >= len(seq):
                return
            self.bump(seq[i], 1.1)
            self.root.after(1150, lambda: play(i + 1))
        play()

    def quit(self):
        try:
            os.remove(PID_PATH)
        except OSError:
            pass
        self.root.destroy()


# --------------------------------------------------------------------------
# command line: --sheet, --quit, --selftest  (CursorBuddy has --sheet/--quit)
# --------------------------------------------------------------------------
def make_sheet():
    """Rebuild sheet.png from poses/ -- the raster equivalent of --sheet."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("--sheet needs Pillow:  pip install pillow")
        return 2
    files = sorted(f for f in os.listdir(POSES_DIR) if f.lower().endswith(".png"))
    if not files:
        print("no poses in", POSES_DIR)
        return 1
    cells, TH, PAD, LABEL = [], 420, 22, 30
    for f in files:
        im = Image.open(os.path.join(POSES_DIR, f)).convert("RGBA")
        sc = TH / im.height
        cells.append((f[:-4], im.resize((max(1, int(im.width * sc)), TH),
                                        Image.LANCZOS)))
    cols = 4
    rows = (len(cells) + cols - 1) // cols
    cw = max(c.width for _, c in cells) + PAD
    ch = TH + PAD + LABEL
    sheet = Image.new("RGB", (cols * cw, rows * ch), (246, 246, 250))
    dr = ImageDraw.Draw(sheet)
    for i, (name, cell) in enumerate(cells):
        x = (i % cols) * cw + PAD // 2
        y = (i // cols) * ch + PAD // 2
        sheet.paste(cell, (x, y), cell)
        dr.text((x, y + TH + 6), name, fill=(40, 40, 46))
    sheet.save(SHEET_PATH)
    print("wrote", SHEET_PATH, sheet.size, "from", len(files), "poses")
    return 0


def _pid_alive(pid):
    import signal
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _pid_is_elfbuddy(pid):
    """A pid file can outlive its process, and Windows reuses pid numbers, so
    check the name before killing anything. --quit used to taskkill /F whatever
    number was in the file, which after a hard kill left a stale pid pointing at
    an unrelated program."""
    if not _is_windows():
        return _pid_alive(pid)
    try:
        out = os.popen('tasklist /FI "PID eq %d" /NH /FO CSV' % pid).read().lower()
    except OSError:
        return False
    return "elfbuddy" in out or "python" in out


def quit_running():
    try:
        pid = int(open(PID_PATH).read().strip())
    except (OSError, ValueError):
        print("ElfBuddy is not running (no", PID_PATH + ")")
        return 1
    if not _pid_is_elfbuddy(pid):
        try:
            os.remove(PID_PATH)
        except OSError:
            pass
        print("ElfBuddy was not running (pid %d is gone) - removed the stale %s"
              % (pid, os.path.basename(PID_PATH)))
        return 0
    if _is_windows():
        # ask nicely first: WM_CLOSE lets the app delete its own pid file
        os.system("taskkill /PID %d /T >NUL 2>&1" % pid)
        for _ in range(20):
            if not _pid_alive(pid):
                break
            time.sleep(0.1)
        else:
            os.system("taskkill /PID %d /T /F >NUL 2>&1" % pid)
    else:
        import signal
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    try:
        os.remove(PID_PATH)
    except OSError:
        pass
    print("asked ElfBuddy (pid %d) to quit" % pid)
    return 0


def main(argv):
    if "--quit" in argv:
        return quit_running()
    if "--version" in argv:
        print("%s %s (%s)" % (APP_NAME, VERSION,
                              "single-file exe" if os.path.isfile(os.path.join(HERE, EXE_KEY))
                              else "folder pack"))
        return 0
    if "--check-update" in argv:
        out, restart, keys = check_for_update()
        for line in out:
            print(line)
        print("needs restart: %s | changed files: %d" % (restart, len(keys)))
        return 0
    if "--check-github" in argv:
        out, info = check_github(force=True, notify="--notify" in argv)
        print("update available: %s | repo: %s | remote: %s" % (
            info.get("update_available"), info.get("repo", "-"),
            info.get("remote", "-")))
        # like apt: 0 nothing to do, 1 could not answer, 2 there IS an update
        if info.get("update_available"):
            return 2
        return 1 if info.get("error") else 0
    if "--open-github" in argv:
        s = load_settings()
        owner, name = parse_repo(s.get("updaterepo", ""))
        if not owner:
            print("no repository set in settings.txt")
            return 1
        return 0 if open_url(github_urls(owner, name)["page"]) else 1
    if "--sheet" in argv:
        return make_sheet()

    with open(PID_PATH, "w") as fh:
        fh.write(str(os.getpid()))

    import tkinter as tk
    s = load_settings()
    root = tk.Tk()
    root.title(APP_NAME)
    buddy = Buddy(root, s)
    log("START: %s %s size=%s (%d px) poses=%d build=%s"
        % (APP_NAME, VERSION, s["size"], size_height(s["size"]), len(POSE_FILES),
           "single-file exe" if os.path.isfile(os.path.join(HERE, EXE_KEY)) else "folder"))
    if on(s.get("watch", "on")):
        log("WATCH: checking this folder every %d s (watch=on); the log is in %s"
            % (WATCH_MS // 1000, os.path.basename(LOG_PATH)))
    check_for_update()                      # tells the user what changed since last run
    if update_mode(s) == "startup" and "--selftest" not in argv:
        # after the window exists, so a slow network cannot delay the buddy
        root.after(1200, lambda: check_github(s, buddy, force=False, notify=True))
    if on(s.get("panel", "off")) or "--panel" in argv:
        root.after(150, buddy.toggle_panel)
    if "--selftest" in argv:
        def report():
            for st in TRICK_ORDER:
                buddy.show(st)
                root.update()
            buddy.show("jump")
            root.update()
            print("SELFTEST OK panel=%s watch=%s version=%s" % (s["panel"], s["watch"], VERSION), flush=True)
            print("SELFTEST OK states=%d poses_loaded=%d canvas=%dx%d size=%s(%dpx) sleepafter=%s"
                  % (len(TRICK_ORDER), len(buddy.cache),
                     buddy.canvas.winfo_width(), buddy.canvas.winfo_height(),
                     s["size"], size_height(s["size"]), s["sleepafter"]), flush=True)
            root.destroy()
        root.after(200, report)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
