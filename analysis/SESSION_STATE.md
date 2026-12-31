# Session state — ElfBuddy 1.3.0 (2026-12-31 ~07:10 UTC)

## Status: the mouse-gesture task is COMPLETE and shipped.

Nothing is broken. `patch_triggers_docs.py` was fixed (missing closing `"""` on the Thai block) and
applied; the exe was rebuilt; the zip rebuilt; both Drive artifacts updated.

## What the code now does (verified, not assumed)
- `class Jiggle` in `ElfBuddy/ElfBuddy.py` (leg_px=12.0, window=0.9s, wiggle=3, shake=5, travel=260px)
  feeds `nuzzle` (1) and `dizzy` (2) from real pointer reversals; cooldown 1.2 / 1.6 s.
- `Buddy.HOLD_SECS=1.2`, `HOLD_LOCK=6.0` → `gift` fires when a button is held without moving.
- `bob_period(state)` → run bobs every 5 ticks, walk every 8 (run now differs from walk).
- Fixed `-0.0 == 0.0` bob bug: he used to drift ~50 px down per 200 ticks; measured now +2 px,
  bbox (44,0,184,215) → (44,2,184,217), still inside the 215 px frame.
- README (both languages) and `manifest.json` now quote only numbers the code uses, plus a
  `detection` block. Also fixed: the .exe section had been wedged between the "black band" heading
  and its own paragraph in both languages — moved back, and a test now guards that ordering.
- VERSION 1.2.0 → **1.3.0**.

## Checks run (all green)
- `python3 -m py_compile ElfBuddy/ElfBuddy.py` → OK
- `python3 tests_elfbuddy.py` → **ALL CHECKS PASSED, 353 ok** (sway unit block, bob block,
  README/manifest vs code numbers, frame fits every pose at every size preset)
- `./exe/test_launcher.sh` → **LAUNCHER TESTS PASSED** (fixed flakiness: it now `rm -rf build payload`
  first, otherwise a leftover `build/` embeds the real Windows runtime and 3 checks fail on Linux)
- `live_sway_probe.py` under Xvfb with a real xdotool pointer → `TRICK: nuzzle`, `TRICK: dizzy`,
  `TRICK: gift`; a straight ±320 px sweep adds 0 trick lines. Needs `root.update()` pumped between
  moves, plain sleep = zero ticks.
- `live_probe.py` → window size stayed `{(228, 215)}` (anti-flicker fix not broken)
- fresh unzip in /tmp/vz → `ElfBuddy 1.3.0 (single-file exe)`, `SELFTEST OK states=13 canvas=228x215`

## Artifacts
- `output/pack/ElfBuddy/ElfBuddy.exe` 18,205,184 B, sha256 `0c1d0dd9464255eb…`
- `output/pack/ElfBuddy.zip` 21,556,142 B, 28 entries; exe-in-zip == exe-on-disk; embedded
  `app/ElfBuddy.py` sha == source (gzip stream inside the exe at offset 1,960,928)
- Drive folder "New cursor " `1HBfzOIQKgjO31Q05fNW2-K2fisEnqDIf`
  - `ElfBuddy.zip` id `1m9Vcfs-sorGhM25RV-ioZYDcCAyT-PBb` → version **23**, 21,556,142 B, 07:09:03Z
  - `ElfBuddy.exe` id `1nY8yiLoWwfMes9j6rsWeKN3hE-6aN9b9` → version **5**, 18,205,184 B, 07:09:14Z
  - accidental duplicate zip `1odSI22lpIbBC_jLHRGBRochYG1kF6M6g` → moved to TRASH (restorable)
- `output/analysis/CursorBuddy_structure.md` section 11 written (design, thresholds, bugs, ship numbers)

## Still unverified (tell the user, do not assert)
- Real Windows double-click of `ElfBuddy.exe` and SmartScreen behaviour.
- nuzzle/dizzy on Windows (pointer-only logic, should be OS-independent, but never measured there).
- cheer/push/gift need `GetAsyncKeyState` → Windows only, as now stated in the README.

## Next possible steps (only if the user asks)
- Windows test results from the user → fix whatever the log reports (`elfbuddy.log`, `TRICK:` lines).
- More gestures (e.g. flick upward, circling the pointer) using the same Jiggle hysteresis.
