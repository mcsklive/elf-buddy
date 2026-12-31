#!/usr/bin/env python3
"""Pack ElfBuddy the way CursorBuddy.zip is packed, then verify it.

Two rules this script exists to enforce, both learned the hard way:
  - every file that sits in ElfBuddy/ must end up in the zip, or the build fails
    (a fixed list once silently dropped the mouse cursors, and later the exe);
  - runtime leftovers (pid, log, fingerprint state) are deleted, never shipped.
"""
import os
import shutil
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "ElfBuddy")
OUT = os.path.join(ROOT, "ElfBuddy.zip")

# the original ships CursorBuddy/CursorBuddy.exe + CursorBuddy/README.txt
# one top level folder, files inside, deflate, sorted by category
ORDER = ["ElfBuddy.exe", "ElfBuddy.py", "run.bat", "README.txt", "settings.txt",
         "manifest.json", "sheet.png", "pointers.png"]

RUNTIME = ("elfbuddy.log", "elfbuddy.pid", "elfbuddy_state.json",
           "elfbuddy_github.json", ".elfbuddy_bundle")   # written while running, never shipped

# loose files first, then the folders, so the zip opens like the original
SUBDIRS = ("poses", "animations", "pointers")


def loose_files():
    """Everything in the pack folder, ORDER first, then anything new that appeared."""
    have = [f for f in sorted(os.listdir(SRC))
            if os.path.isfile(os.path.join(SRC, f)) and f not in RUNTIME
            and not f.endswith(".pyc")]
    return [f for f in ORDER if f in have] + [f for f in have if f not in ORDER]


def sub_files():
    out = []
    for sub in SUBDIRS:
        d = os.path.join(SRC, sub)
        if not os.path.isdir(d):
            continue
        out += [sub + "/" + f for f in sorted(os.listdir(d))
                if os.path.isfile(os.path.join(d, f)) and not f.endswith(".pyc")]
    return out


def main():
    # refuse to ship stray build junk
    for junk in RUNTIME + ("__pycache__",):
        p = os.path.join(SRC, junk)
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)

    if os.path.exists(OUT):
        os.remove(OUT)
    entries = ["ElfBuddy/" + f for f in loose_files()] + \
              ["ElfBuddy/" + f for f in sub_files()]
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for arc in entries:
            z.write(os.path.join(SRC, arc.split("/", 1)[1]), arc)

    with zipfile.ZipFile(OUT) as z:
        bad = z.testzip()
        assert bad is None, "corrupt entry: %s" % bad
        names = [i.filename for i in z.infolist()]
        total = sum(i.file_size for i in z.infolist())
        assert all("/" in n and "\\" not in n for n in names), "separator problem"

    # nothing on disk may be silently left out of the zip
    on_disk = set()
    for base, dirs, files in os.walk(SRC):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in files:
            if f.endswith(".pyc") or f in RUNTIME:
                continue
            rel = os.path.relpath(os.path.join(base, f), SRC).replace(os.sep, "/")
            on_disk.add("ElfBuddy/" + rel)
    assert on_disk == set(names), ("zip does not match the folder",
                                   sorted(on_disk ^ set(names)))
    # and the big one must survive compression unchanged
    exe = os.path.join(SRC, "ElfBuddy.exe")
    if os.path.isfile(exe):
        with zipfile.ZipFile(OUT) as z:
            assert z.read("ElfBuddy/ElfBuddy.exe") == open(exe, "rb").read(), \
                "ElfBuddy.exe came out of the zip different"
            assert z.getinfo("ElfBuddy/ElfBuddy.exe").file_size == os.path.getsize(exe)

    print("packed %s  (%d entries, %.1f MB compressed, %d bytes uncompressed)"
          % (OUT, len(names), os.path.getsize(OUT) / 1048576.0, total))
    for n in names:
        print("   ", n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
