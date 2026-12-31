# ElfBuddy

A little elf that lives on your Windows desktop and follows your mouse — built as a
clone of **CursorBuddy** by @benzl_ee (same settings keys, same trick vocabulary, same
folder layout), but drawn from **your own character** instead of vector shapes. CursorBuddy
draws its characters from vector geometry inside the executable, so it has no way to load a
picture of a new one; this pack keeps the packaging and the behaviour and swaps the drawing
code for PNG poses in `ElfBuddy/poses/`.

Version **1.4.0**. Single file `ElfBuddy.exe` (~18 MB) needs no Python install.

| | |
|---|---|
| **Download** | `ElfBuddy.zip` from the latest release, or run `build_pack.py` |
| **Runs on** | Windows 10/11 (the mouse-button tricks are Windows-only — see below), Linux and macOS for everything else |
| **Needs** | nothing (exe), or Python 3.8+ with Tk (folder pack) |
| **Network** | one optional HTTPS GET asking GitHub for a version number. See [Privacy](#privacy) |

## What he does

The pointer is polled every 30 ms; these are the thresholds in `step()` itself, not
approximations.

| you do | measured condition | he does |
|---|---|---|
| move the mouse | more than 3 px per poll | walks after it |
| move fast | more than 26 px per poll (≈870 px/s) | runs — same art, body bob every 5 ticks instead of 8 |
| stop | 2 px or less | sits down with cocoa immediately |
| leave it alone | idle past `sleepafter` | waves himself awake once, lies down, sleeps with Zzz |
| click anywhere on the desktop | `GetAsyncKeyState` rising edge | thumbs up |
| double-click | second click within ~0.36 s | jumps |
| hold and drag | button down and moving | shoves forward, back leg braced |
| hold without moving | button down, ≤2 px, for 1.2 s | offers you a gift (at most one every 6 s) |
| scroll the wheel **on him** | wheel event over the sprite | rolls over, head tucking under |
| **wiggle the pointer** | 3+ direction reversals in 0.9 s, each leg ≥12 px | **nuzzle** — tiptoes and rubs his cheek on it |
| **shake the pointer** | 5+ reversals in 0.9 s, or 3+ with 260 px of travel | **dizzy** — head lolling, hat drooping, stars orbiting |

A long straight sweep — the normal way to cross a wide desktop — never counts as a shake:
a reversal only registers after the pointer really turns around.

## Check for update, two buttons

* **Check for update / ตรวจอัปเดต** — offline. SHA256s every file in the folder against the
  baseline in `elfbuddy_state.json` and logs `added / removed / modified`. It is how you
  notice that files you copied in have arrived. `ElfBuddy.py` or `ElfBuddy.exe` changing
  means a restart is needed, and the log says so.
* **Check GitHub / ตรวจจาก GitHub** — online, one request. Reads `manifest.json` from the
  repository (or the latest release tag if there is no manifest) and compares the version
  with the one running. If the repository is newer you get a notice beside him with an
  **Open the download page** button, plus `UPDATE AVAILABLE:` lines in `elfbuddy.log`. If it
  is the same, older, or unreachable, you get one log line and nothing else. One release is
  announced only once.

`settings.txt` controls it:

```ini
updaterepo=mcsklive/elf-buddy   # already set in this pack; a full link works too
updatecheck=startup             # startup | panel | off
updateref=main                  # the branch or tag it reads (a tag like v1.4.0 works)
updatetoken=                    # only needed for a private repository
```

It reads `ElfBuddy/manifest.json` first, then `manifest.json` and `app/manifest.json` - so a
fork that keeps the program at the root of the repository needs no configuration either.

`updaterepo` ships pointing at this repository, so a fresh copy asks GitHub once at startup
and then at most every 6 hours. Change it to your own fork, or set `updatecheck=off`.

`updatecheck=off` and the program opens no connection at all.

## Install

Double-click `ElfBuddy.exe`, or run `run.bat` with your own Python. Right-click the elf for
the menu (Control panel, Reload settings & poses, Show all tricks, Pause, Size, Start with
Windows, Quit).

The whole pack is portable: quit and delete the folder. `ElfBuddy.exe` unpacks beside itself
on first run and never overwrites files you edited (`settings.txt`, anything you drop in
`poses/`); only its bundled `runtime/` is replaced when you drop a newer exe on top.
It is unsigned, so SmartScreen may show a blue warning the first time — More info, then Run.

## The other things in the zip

```
ElfBuddy/
  ElfBuddy.exe        single file: program + trimmed CPython 3.12 + Tk
  ElfBuddy.py         the program, stdlib only
  run.bat             or use your own Python
  settings.txt        key=value, hot-reloaded while running
  README.txt          full instructions, Thai + English
  manifest.json       version, poses, and a `detection` block with every threshold
  poses/              12 PNGs for 13 states (walk doubles as run)
  animations/         ElfBuddy_walk.gif, ElfBuddy_jump.gif
  pointers/           arrow.cur/ani, hand.cur, wait.ani + install/restore .bat
```

## Privacy

The program reads the pointer position, mouse buttons and whether a full-screen app owns the
desktop. It does not read the keyboard. Settings live only in `settings.txt`.

About the network: there is exactly one feature that uses it — Check GitHub — and it is a
single HTTPS GET asking for a version number, sent to `api.github.com` /
`raw.githubusercontent.com` with `User-Agent: ElfBuddy-update-check/1`. No user name, machine
name, settings, file list or statistics leave the computer, no other address is ever contacted,
and **it never downloads a file onto your machine**. Updating is still you copying new files in.

## Repository layout

```
ElfBuddy/            the pack exactly as the zip contains it
exe/                 the Go launcher that becomes ElfBuddy.exe + build/test scripts
analysis/            how CursorBuddy works, and what this clone does differently
*.py                 one script per feature: build, test, GIFs, cursors, patch history
*.png / *.gif        previews used by the README
```

Rebuild after cloning:

```sh
python3 tests_elfbuddy.py            # 393 checks, no window needed
python3 github_probe.py              # the update check, against a stand-in repository
python3 build_pack.py                # ElfBuddy.zip, and it proves zip == folder
bash exe/test_launcher.sh            # the unpacker, driven for real
python3 ElfBuddy/ElfBuddy.py --selftest     # needs a display
bash exe/build_exe.sh <win-python> ElfBuddy # needs a Windows runtime, see exe/build_exe.sh
```

`tests_elfbuddy.py` is the one that keeps the README honest: it asserts that the numbers
printed in the instructions are the numbers the code uses.

## License

Code: MIT (see `LICENSE`). The artwork is derived from a private photo of the owner's own
character and is provided for personal use — not for resale.
