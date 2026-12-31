#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One-off patch: add a control panel with a Check-for-update button, a file
watcher that notices edits to the pack's own data, and a visible log.

Everything is standard library and Tk only, and nothing here opens a network
socket - "update" means "the files that make up this pack changed", which is what
this pack can actually know about.
"""
import io

P = "ElfBuddy.py"
src = io.open(P, encoding="utf-8").read()
done = []


def rep(old, new, tag):
    global src
    if src.count(old) != 1:
        raise SystemExit("ANCHOR (%s) count=%d" % (tag, src.count(old)))
    src = src.replace(old, new, 1)
    done.append(tag)


# ---------------------------------------------------------------- imports
rep("import os\nimport struct\nimport sys\nimport time\n",
    "import hashlib\nimport json\nimport os\nimport struct\nimport sys\nimport time\n"
    "from collections import deque\n",
    "imports")

# ---------------------------------------------------------------- paths
rep('PID_PATH = os.path.join(HERE, "elfbuddy.pid")',
    'PID_PATH = os.path.join(HERE, "elfbuddy.pid")\n'
    'LOG_PATH = os.path.join(HERE, "elfbuddy.log")\n'
    'STATE_PATH = os.path.join(HERE, "elfbuddy_state.json")\n'
    'VERSION = "1.1.0"\n'
    'WATCH_MS = 3000                  # how often the panel re-checks the pack files\n'
    'LOG_MAX_LINES = 400              # in-memory tail shown by the panel\n'
    'LOG_MAX_BYTES = 120000           # elfbuddy.log is trimmed when it passes this\n',
    "paths")

# ---------------------------------------------------------------- new settings keys
rep('    "turned": "on",           # lean toward the pointer when idle\n}',
    '    "turned": "on",           # lean toward the pointer when idle\n'
    '    "panel": "off",           # open the control panel at start\n'
    '    "watch": "on",            # notice edits to the pack files while running\n'
    '    "logfile": "on",           # also write the log to elfbuddy.log\n}',
    "settings keys")

# ---------------------------------------------------------------- the new section
rep("# --------------------------------------------------------------------------\n"
    "# The widget\n"
    "# --------------------------------------------------------------------------",
    '''# --------------------------------------------------------------------------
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
CODE_KEY = "ElfBuddy.py"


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
            fh.write("\\n")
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
                fh.write(line + "\\n")
        except OSError:
            pass
        try:
            if os.path.getsize(LOG_PATH) > LOG_MAX_BYTES:
                keep = list(LOG)[-LOG_MAX_LINES:]
                with open(LOG_PATH, "w", encoding="utf-8") as fh:
                    fh.write("\\n".join(keep) + "\\n")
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


def check_for_update(buddy=None, quiet=False):
    """Hash the pack and report what changed since the last recorded baseline.
    Returns (report_lines, needs_restart, changed_keys)."""
    fp = fingerprint()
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
            out.append("   modified %s (%d -> %d bytes)" % (k, old[k][1], fp[k][1]))
        for k in removed:
            out.append("   removed  %s" % k)
        extra = [k for k in added if k.startswith("poses/") and
                 os.path.basename(k) not in set(POSE_FILES.values())]
        for k in extra:
            out.append("   note: %s is not wired to any state yet (see manifest.json)" % k)
    first = not old
    needs_restart = CODE_KEY in changed
    if first:
        # nothing to report yet: the baseline was only just taken
        changed = added = removed = []
    if not quiet:
        for line in out:
            log(("UPDATE CHECK: " if line is out[0] else "              ") + line)
        if needs_restart:
            log("UPDATE CHECK: ElfBuddy.py itself changed -- close and run run.bat again "
                "to load the new code")
        save_state(fp)
    return out, needs_restart, sorted(set(added) | set(removed) | set(changed))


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
        self.top.geometry("560x420")
        self.top.protocol("WM_DELETE_WINDOW", self.close)

        bar = self.tk.Frame(self.top)
        bar.pack(side="top", fill="x", padx=8, pady=6)
        self.tk.Label(bar, text="%s %s" % (APP_NAME, VERSION),
                      font=("Segoe UI", 10, "bold")).pack(side="left")
        self.status = self.tk.Label(bar, text="", fg="#2c7a39")
        self.status.pack(side="right")

        btns = self.tk.Frame(self.top)
        btns.pack(side="top", fill="x", padx=8)
        self.check_btn = self.tk.Button(btns, text="Check for update  /  ตรวจอัปเดต",
                                        command=self.check)
        self.check_btn.pack(side="left")
        self.apply_btn = self.tk.Button(btns, text="Apply changes  /  ใช้ค่าใหม่",
                                        command=self.apply, state="disabled")
        self.apply_btn.pack(side="left", padx=6)
        self.tk.Button(btns, text="Open log folder", command=self.open_folder).pack(side="left")
        self.tk.Button(btns, text="Clear log", command=self.clear).pack(side="right")

        self.txt = self.tk.Text(self.top, wrap="word", height=18, bg="#fbfbfd",
                                fg="#1c1c22", font=("Consolas", 9), undo=False)
        self.txt.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        sb = self.tk.Scrollbar(self.top, command=self.txt.yview)
        sb.pack(side="left", fill="y", pady=8)
        self.txt.configure(yscrollcommand=sb.set, state="disabled")

        note = self.tk.Label(self.top, justify="left", anchor="w", fg="#5a5a66",
                             text="Nothing here goes online. It compares the files in this "
                                  "folder with the last recorded baseline.")
        note.pack(side="bottom", fill="x", padx=10, pady=(0, 6))

        for line in list(LOG):
            self._append(line)
        self.sig = light_signature()
        self.poll()

    # -- log pane ------------------------------------------------------
    def _append(self, line):
        self.txt.configure(state="normal")
        self.txt.insert("end", line + "\\n")
        self.txt.see("end")
        self.txt.configure(state="disabled")

    def refresh(self):
        have = int(self.txt.index("end-1c").split(".")[0]) - 1
        lines = list(LOG)
        if have != len(lines):
            self.txt.configure(state="normal")
            self.txt.delete("1.0", "end")
            self.txt.insert("end", "\\n".join(lines) + ("\\n" if lines else ""))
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
    def check(self):
        out, restart, keys = check_for_update()
        self.refresh()
        self.needs_restart = restart
        if keys:
            self.status.configure(text="changed: %d file%s" % (len(keys), "" if len(keys) == 1 else "s"),
                                  fg="#a05000")
            self.apply_btn.configure(state="normal" if not restart else "disabled")
        else:
            self.status.configure(text="up to date", fg="#2c7a39")
            self.apply_btn.configure(state="disabled")
        if restart:
            self.status.configure(text="code changed - restart needed", fg="#a01818")
        return out, restart, keys

    def apply(self):
        self.buddy.reload_pack()
        self.sig = light_signature()
        self.apply_btn.configure(state="disabled")
        self.status.configure(text="applied", fg="#2c7a39")

    def poll(self):
        """Watcher: notice a change without the user pressing anything."""
        try:
            if on(self.buddy.s.get("watch", "on")):
                now = light_signature()
                if now != self.sig:
                    added, removed, changed = [], [], []
                    for k in now:
                        if k not in self.sig:
                            added.append(k)
                        elif now[k] != self.sig[k]:
                            changed.append(k)
                    for k in self.sig:
                        if k not in now:
                            removed.append(k)
                    self.sig = now
                    for k in added + changed + removed:
                        log("WATCH: %s changed on disk" % k)
                    out, restart, keys = check_for_update()
                    self.needs_restart = restart
                    self.refresh()
                    if restart:
                        self.status.configure(text="code changed - restart needed",
                                              fg="#a01818")
                        self.apply_btn.configure(state="disabled")
                    else:
                        self.status.configure(text="%d file(s) changed - press Apply"
                                              % len(keys), fg="#a05000")
                        self.apply_btn.configure(state="normal")
                        if on(self.buddy.s.get("watch", "on")) and CODE_KEY not in keys:
                            log("WATCH: applying the new settings/poses automatically")
                            self.buddy.reload_pack()
                            self.apply_btn.configure(state="disabled")
                            self.status.configure(text="applied automatically", fg="#2c7a39")
        finally:
            self.top.after(WATCH_MS, self.poll)

    def close(self):
        log("PANEL: closed")
        self.top.destroy()


''' + "# --------------------------------------------------------------------------\n"
    "# The widget\n"
    "# --------------------------------------------------------------------------",
    "update-check + panel section")

# ---------------------------------------------------------------- settings cache wiring
rep('''    if not valid_size(s["size"]):
        s["size"] = DEFAULTS["size"]''',
    '''    if not valid_size(s["size"]):
        s["size"] = DEFAULTS["size"]
    for k in ("panel", "watch", "logfile"):
        if not on(s[k]) and str(s[k]).strip().lower() not in ("off", "no", "0"):
            s[k] = DEFAULTS[k]
    _SETTINGS_CACHE.clear()
    _SETTINGS_CACHE.update(s)''',
    "settings cache")

# ---------------------------------------------------------------- Buddy integration
rep("        self.place_window()\n        self.show(\"hello\")",
    "        self.place_window()\n"
    "        self.panel = None\n"
    "        self.show(\"hello\")",
    "panel attribute")

rep('''        m.add_command(label="Hide in full-screen apps",''',
    '''        m.add_command(label="Control panel (update + log)", command=self.toggle_panel)
        m.add_command(label="Reload settings & poses", command=self.reload_pack)
        m.add_command(label="Hide in full-screen apps",''',
    "menu items")

rep('''    def toggle_pause(self):''',
    '''    def toggle_panel(self):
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

    def toggle_pause(self):''',
    "toggle_panel + reload_pack")

# ---------------------------------------------------------------- main()
rep('''def main(argv):
    if "--quit" in argv:
        return quit_running()''',
    '''def main(argv):
    if "--quit" in argv:
        return quit_running()
    if "--check-update" in argv:
        out, restart, keys = check_for_update()
        for line in out:
            print(line)
        print("needs restart: %s | changed files: %d" % (restart, len(keys)))
        return 0''',
    "--check-update CLI")

rep('''    buddy = Buddy(root, s)
    if "--selftest" in argv:''',
    '''    buddy = Buddy(root, s)
    log("START: %s %s size=%s (%d px) poses=%d"
        % (APP_NAME, VERSION, s["size"], size_height(s["size"]), len(POSE_FILES)))
    check_for_update()                      # tells the user what changed since last run
    if on(s.get("panel", "off")) or "--panel" in argv:
        root.after(150, buddy.toggle_panel)
    if "--selftest" in argv:''',
    "startup log + panel")

rep('''            print("SELFTEST OK states=%d poses_loaded=%d canvas=%dx%d size=%s(%dpx) sleepafter=%s"''',
    '''            print("SELFTEST OK panel=%s watch=%s version=%s" % (s["panel"], s["watch"], VERSION), flush=True)
            print("SELFTEST OK states=%d poses_loaded=%d canvas=%dx%d size=%s(%dpx) sleepafter=%s"''',
    "selftest line")

io.open(P, "w", encoding="utf-8").write(src)
print("patched:", ", ".join(done))
