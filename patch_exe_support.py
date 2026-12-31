#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Teach ElfBuddy.py about the single-file build: the exe counts as "the program",
so replacing ElfBuddy.exe is reported like changing ElfBuddy.py (needs a restart),
and --version answers. Anchored patch: it fails loudly if the text moved."""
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


sub('VERSION = "1.1.0"', 'VERSION = "1.2.0"', "version")

sub('''LOG = deque(maxlen=LOG_MAX_LINES)
CODE_KEY = "ElfBuddy.py"''',
    '''LOG = deque(maxlen=LOG_MAX_LINES)
CODE_KEY = "ElfBuddy.py"           # the program when it runs from the folder
EXE_KEY = "ElfBuddy.exe"           # the program when it is the single-file build''',
    "exe-key")

# the exe is watched too: a new build dropped next to the poses must be noticed
sub('''    for name in WATCH_FILES:
        p = os.path.join(base, name)
        if os.path.isfile(p):
            out.append(p)''',
    '''    for name in WATCH_FILES:
        p = os.path.join(base, name)
        if os.path.isfile(p):
            out.append(p)
    exe = os.path.join(base, EXE_KEY)      # only exists in the single-file build
    if os.path.isfile(exe):
        out.append(exe)''',
    "watch-exe")

sub('    needs_restart = CODE_KEY in changed',
    '    needs_restart = CODE_KEY in changed or EXE_KEY in changed',
    "restart-on-exe")

sub('''        if needs_restart:
            log("UPDATE CHECK: ElfBuddy.py itself changed -- close and run run.bat again "
                "to load the new code")''',
    '''        if CODE_KEY in changed:
            log("UPDATE CHECK: ElfBuddy.py itself changed -- close and run run.bat again "
                "to load the new code")
        if EXE_KEY in changed:
            log("UPDATE CHECK: ElfBuddy.exe was replaced -- quit the elf and double-click "
                "the new ElfBuddy.exe to load the new build")''',
    "report-exe")

sub('''    log("START: %s %s size=%s (%d px) poses=%d"
        % (APP_NAME, VERSION, s["size"], size_height(s["size"]), len(POSE_FILES)))''',
    '''    log("START: %s %s size=%s (%d px) poses=%d build=%s"
        % (APP_NAME, VERSION, s["size"], size_height(s["size"]), len(POSE_FILES),
           "single-file exe" if os.path.isfile(os.path.join(HERE, EXE_KEY)) else "folder"))''',
    "start-line")

# --version answers, so  ElfBuddy.exe --version  tells you which build you have
sub('''    if "--check-update" in argv:''',
    '''    if "--version" in argv:
        print("%s %s (%s)" % (APP_NAME, VERSION,
                              "single-file exe" if os.path.isfile(os.path.join(HERE, EXE_KEY))
                              else "folder pack"))
        return 0
    if "--check-update" in argv:''',
    "version-flag")

io.open(P, "w", encoding="utf-8").write(s)
print("patched:", ", ".join(done))
