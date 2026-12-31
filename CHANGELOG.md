# Changelog

## 1.4.0
- **Check GitHub** — a second button in the Control panel (and the right-click menu) asks the
  repository, through one HTTPS GET, whether `manifest.json` there declares a newer version.
  Newer: a notice beside the elf with an **Open the download page** button, plus
  `UPDATE AVAILABLE:` lines in the log. Same/older/unreachable: one log line only. Each release
  number is announced once; automatic checks are at most every 6 h.
- New `settings.txt` keys `updaterepo`, `updatecheck` (`startup | panel | off`), `updatetoken`.
  `updatecheck=off` means the program opens no connection at all.
- No file is ever downloaded or written by the check; its two bookkeeping lines live in
  `elfbuddy_github.json`, which is not shipped in the zip.
- The notice is its own topmost window instead of a modal dialog, because `MessageBoxW` and
  `tkinter.messagebox` block the Tcl mainloop and would freeze the buddy behind his own popup.
- README/manifest rewritten again: the old text said "there is no network code", which stopped
  being true the moment this feature landed.
- `updateref` selects which branch or tag to read; the manifest is looked up at
  `ElfBuddy/manifest.json`, then `manifest.json`, then `app/manifest.json`, so a fork that
  keeps the program at the repository root works unchanged.
- A 403 from api.github.com is reported as GitHub's 60/hour IP quota instead of a bare code.
- Tests: 393 in `tests_elfbuddy.py`, plus `github_probe.py` (52 checks) which stands a local
  HTTP server in for the repository and drives every branch through the real socket stack.

## 1.3.0
- Mouse gestures became real: `nuzzle` on a pointer wiggle (3+ reversals in 0.9 s, each leg
  12 px or more), `dizzy` on a hard shake (5+ reversals, or 3+ with 260 px of travel), `gift`
  on a held button that does not move for 1.2 s. Straight sweeps never trigger them.
- `run` now bobs every 5 ticks while `walk` bobs every 8, so the two states look different.
- Fixed a bob that never alternated sign (`-0.0 == 0.0`): the buddy walked about 50 px out of
  his own 215 px frame in 200 ticks.
- README and `manifest.json` now state the thresholds the code actually uses, and gained a
  `detection` block. `cheer`, `push`, `gift` and the desktop-wide double-click are labelled
  Windows-only (`GetAsyncKeyState`).

## 1.2.0
- Single-file `ElfBuddy.exe`: a Go launcher embedding the program plus a trimmed CPython 3.12
  with Tk. Unpacks beside itself, never overwrites files you edited, and `Check for update`
  counts the exe as code.
- Control panel with Check for update / Apply / Log folder / Clear, `elfbuddy.log`, and a
  watcher that reloads settings and poses while running.

## 1.1.0
- Fixed frame so the black band stopped flashing on every trick change (11 resizes -> 0).
- Size presets, GIF animations (`animations/`), elf mouse cursors (`pointers/`) with
  install/restore scripts, colour-key hardening against the pink halo.

## 1.0.0
- First pack: the elf from the user's own photo as 12 pose PNGs for 13 states, CursorBuddy's
  settings keys and folder layout, Thai + English README.
