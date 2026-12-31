#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Move the file watcher out of the Panel window and onto the Buddy, so edits in
the folder are noticed even when nobody has the panel open. Anchored patch."""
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


# ---------------------------------------------------------------- start it
sub("""        self.move_to(*self.pointer() or (200, 200))
        self.tick()""",
    """        self.move_to(*self.pointer() or (200, 200))
        self.tick()
        self.watch_sig = light_signature()
        if on(self.s.get("watch", "on")):
            self.root.after(WATCH_MS, self.watch_poll)""", "watch-start")

# ------------------------------------------------------- new buddy methods
sub("""    def reload_pack(self):
        \"\"\"Pick up edits made inside the folder: settings.txt and poses/*.png.\"\"\"""",
    """    # -- file watcher: works with the panel closed or open ----------------
    def watch_poll(self):
        \"\"\"Every WATCH_MS do a cheap size + mtime pass. Only when that differs do
        we hash for real, so watching costs almost nothing while nothing changes.\"\"\"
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
        \"\"\"Hash the pack, report it, and apply the change when it is safe.
        auto=True is the watcher (quiet log, reload by itself); auto=False is the
        button in the panel (everything written to the log).\"\"\"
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
        \"\"\"We just rewrote settings.txt ourselves; that is not a user edit.\"\"\"
        self.watch_sig = light_signature()

    def reload_pack(self):
        \"\"\"Pick up edits made inside the folder: settings.txt and poses/*.png.\"\"\"""",
    "watch-methods")

# --------------------------------------------- settings.txt self-writes
sub("""    def toggle(self, key):
        self.s[key] = \"off\" if on(self.s[key]) else \"on\"
        save_settings(self.s)""",
    """    def toggle(self, key):
        self.s[key] = \"off\" if on(self.s[key]) else \"on\"
        save_settings(self.s)
        self.note_self_write()""", "toggle-writes")

sub("""    def set_size(self, v):
        self.s[\"size\"] = v
        save_settings(self.s)""",
    """    def set_size(self, v):
        self.s[\"size\"] = v
        save_settings(self.s)
        self.note_self_write()""", "size-writes")

# ------------------------------------------------------- panel side, lighter
sub("""    def poll(self):
        \"\"\"Watcher: notice a change without the user pressing anything.\"\"\"
        try:
            if on(self.buddy.s.get(\"watch\", \"on\")):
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
                        log(\"WATCH: %s changed on disk\" % k)
                    out, restart, keys = check_for_update()
                    self.stamp()
                    self.needs_restart = restart
                    self.refresh()
                    if restart:
                        self.status.configure(text=\"code changed - restart needed\",
                                              fg=\"#a01818\")
                        self.apply_btn.configure(state=\"disabled\")
                    else:
                        self.status.configure(text=\"%d file(s) changed - press Apply\"
                                              % len(keys), fg=\"#a05000\")
                        self.apply_btn.configure(state=\"normal\")
                        if on(self.buddy.s.get(\"watch\", \"on\")) and CODE_KEY not in keys:
                            log(\"WATCH: applying the new settings/poses automatically\")
                            self.buddy.reload_pack()
                            self.apply_btn.configure(state=\"disabled\")
                            self.status.configure(text=\"applied automatically\", fg=\"#2c7a39\")
        finally:
            self.top.after(WATCH_MS, self.poll)""",
    """    def poll(self):
        \"\"\"The Buddy does the actual watching; this only keeps the panel honest,
        so it still shows something if watch=off and the log grew elsewhere.\"\"\"
        try:
            self.refresh()
            self.stamp()
        finally:
            self.top.after(WATCH_MS, self.poll)

    def after_check(self, out, restart, keys, applied=False):
        \"\"\"Called by the Buddy after any check, button or watcher.\"\"\"
        self.needs_restart = restart
        self.refresh()
        self.stamp()
        if restart:
            self.status.configure(text=\"code changed - restart needed\", fg=\"#a01818\")
            self.apply_btn.configure(state=\"disabled\")
        elif not keys:
            self.status.configure(text=\"up to date\", fg=\"#2c7a39\")
            self.apply_btn.configure(state=\"disabled\")
        elif applied:
            self.status.configure(text=\"%d file(s) changed - applied automatically\"
                                  % len(keys), fg=\"#2c7a39\")
            self.apply_btn.configure(state=\"disabled\")
        else:
            self.status.configure(text=\"%d file(s) changed - press Apply\"
                                  % len(keys), fg=\"#a05000\")
            self.apply_btn.configure(state=\"normal\")""",
    "panel-poll")

sub("""    def check(self):
        out, restart, keys = check_for_update()
        self.stamp()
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
        return out, restart, keys""",
    """    def check(self):
        \"\"One press of the button: full hash comparison, written to the log.\"\"
        log("PANEL: Check for update pressed")
        return self.buddy.check_disk()""", "panel-check")

io.open(P, "w", encoding="utf-8").write(s)
print("patched:", ", ".join(done))
