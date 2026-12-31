# Changelog

## 1.4.1
- **dizzy** carried a SECOND elf hat beside the one he is wearing: an extra green cone with a

- The update notice could cut its own sentence. `ElfBuddy 1.4.0` shows the first
  400 characters of `release.notes` in the window and the first 300 in the log, and
  the 1.4.1 notes were 449 long, so the window ended at "The Control panel still
  checks t". Both now share one named `NOTICE_CHARS = 900`, and the notes were
  rewritten to 321 characters - short enough that an ElfBuddy that is *already
  installed*, with the old 400 limit, prints them whole, because the notice is
  rendered by the copy you have, not by the copy you would download.
  red zigzag brim and its own bells, hanging out to the left of his head.
- **lie** carried two leftovers: a whole hat lying on the floor at his left, and under it a
  third arm - a green sleeve ending in a round stump, no mitten, holding nothing, while both of
  his real arms already run to the mittens clasped at his chest. While the hat was drawn over
  it, that arm read as the hat's shadow, so the first pass at this fix missed it.
- **The fix is a cut, not a repaint.** `pose_fix.py` (the tool, now in this repository) refuses
  to write a file unless: no colour piece that was not picked is touched, 0 px of the face
  region falls inside the cut (88,412 px on dizzy, 92,640 px on lie), and every opaque pixel
  outside the cut is byte-identical to the shipped artwork (336,365 px and 307,039 px checked,
  0 changed). His face is the face that shipped before, pixel for pixel.
- **Framing follows the pack rule, and the rule is now written down.** A pose file is its master
  scaled to 430 px tall - never cropped to the content box - which is what leaves the die-cut
  8 px of transparent margin on each side. That was verified against all ten poses nobody
  touched: `round(master_w * 430 / master_h)` equals the shipped width ten times out of ten.
  The canvases still shrink horizontally, because the stray objects were the widest thing in
  the frame: dizzy 369x430 -> **270x430**, lie 407x430 -> **305x430**. The scale is untouched,
  so he is drawn exactly as big as before.
- `manifest.json` no longer carries `sha256` / `size_bytes` for the files that contain it. The
  1.4.0 pack shipped a manifest claiming `sha256_zip` b9be07685743789c while the published zip
  hashed to 034f40635c6fae15: a file inside an archive cannot record that archive's hash and
  stay correct. Hashes for the zip and the exe are printed only on the release page.
- Each fixed pose carries an `art_fix` record in `manifest.json`, and `tests_elfbuddy.py`
  (+44 checks, 442 in all) re-measures the PNGs against those records - canvas size, height,
  yellow-blob count, largest lump - plus the 8 px margin rule for all twelve poses. Feeding the
  old 1.4.0 artwork to the same checks makes them fire.
- `pose_fix.py` and `apply_pose_fix.py` were run twice more from unrelated working directories:
  both cut files and all three shipped outputs came out byte-identical each time.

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
