# Session state — v1.4.1 published

Last written 2026-12-31, after the release went up and was read back from GitHub.

## What is live right now

| | |
|---|---|
| tag / release | `v1.4.1` → commit `HEAD` of `main` (see `git log -1`), release id **505235712**, published, not a draft |
| page | https://github.com/mcsklive/elf-buddy/releases/tag/v1.4.1 |
| assets | `ElfBuddy-1.4.1.zip` 21,310,803 B `8075f3455d71f36954f6cd08aaa1c32c67394c2f2c6178a992eea96c60f1b156` · `ElfBuddy.exe` 18,082,816 B `a378b352db0e555999027fae421f2d8e889fac728e0ba23bf82562d808a1dcf5` · `pose-fix-before-after.png` 588,301 B |
| Drive | same bytes: zip `1m9Vcfs-sorGhM25RV-ioZYDcCAyT-PBb`, exe `1nY8yiLoWwfMes9j6rsWeKN3hE-6aN9b9`, folder `1HBfzOIQKgjO31Q05fNW2-K2fisEnqDIf` |
| previous | `v1.4.0` release 505066330 stays published and untouched |

Both Drive files were overwritten **in place** (same IDs, so every link people already have keeps
working), then downloaded back and hashed: identical to the release-page digests.

## What 1.4.1 is

Two artwork fixes, plus the paperwork that proves them:

- `dizzy` lost a second elf hat beside the one he wears (6 die-cut pieces, 77,750 px).
- `lie` lost a hat lying on the floor **and an extra arm** under it (5 pieces, 96,610 px).
- Cut from the masters with `pose_fix.py` — never painted over. `alpha == 255` minus
  `dilate(removed, 8)` equals the old file's `alpha == 255` minus `dilate(kept, 8)` on all
  **336,365 / 307,039** opaque pixels, so not one pixel outside the cut changed.
- **Framing rule** (this is what the first cut got wrong): a pose file is its master scaled to
  430 px tall with the aspect kept, **never cropped to the content box**; the pack's own die-cut
  margin is 8 px left/right. `width == round(master_w * 430 / master_h)` holds **10 out of 10** on
  the untouched poses, so `dizzy` is 270×430 and `lie` 305×430 — narrower, not smaller.
- `manifest.json` no longer carries hashes of the archives that contain it (impossible, and wrong
  in every shipped copy of 1.4.0). Digests live only on the release page.
- The update notice: `ElfBuddy 1.4.0` renders the note with its own code, which shows `notes[:400]`,
  and the 1.4.1 note was 449 characters — the window stopped mid-word. `NOTICE_CHARS = 900` is now
  one named constant shared by the window and both log lines, and `release.notes` is 321 characters,
  short enough for a build that is already installed. `tests_elfbuddy.py` refuses a longer note.

## Reproducing the files

```bash
cd /home/user
python3 work/apply_pose_fix.py            # masters -> the two fixed poses + sheet.png (asserts)
python3 work/version_bump_141.py          # 1.4.0 -> 1.4.1 text, manifest records, framing block
python3 work/fit_notice_141.py            # NOTICE_CHARS + notes that fit a shipped 1.4.0 window
cd output/pack
bash exe/build_exe.sh && cp exe/dist/ElfBuddy.exe ElfBuddy/ElfBuddy.exe
python3 build_pack.py && python3 tests_elfbuddy.py && python3 github_probe.py
```

`build_exe.sh` needs the pruned Windows runtime at `/tmp/rt/python` (tmpfs, it can disappear). If
it is gone, carve it out of the shipped exe: gzip member at offset **1960928**, `app/` holds the
pack, `runtime/` holds CPython — use `zlib.decompressobj(16+zlib.MAX_WBITS)` on the bytes from that
offset, because the Go binary continues after the member and plain `gzip.decompress` then calls the
stream "not a gzipped file". Do **not** re-download python-build-standalone (403 here).

## Verified on the shipping bytes

`tests_elfbuddy.py` **446 ok** (was 393 in 1.4.0), `github_probe.py` 53 ok, `exe/test_launcher.sh`
15 ok, `build_pack.py` 28 entries, `check_sizes.py` all six presets, and the exe payload read back
out of the binary hashes the same as the files in this repository.

The 1.4.0 → 1.4.1 notice was run for real: a `v1.4.0` checkout in a scratch folder, pointed at this
repository, logged `manifest says 1.4.1, you are running 1.4.0`, wrote `notified: 1.4.1` so it will
not nag twice, exited **2**, and drew the window beside the elf under Xvfb.

## Still not verified

A physical Windows machine: double-clicking `ElfBuddy.exe`, SmartScreen, the right/middle-button
poses (`GetAsyncKeyState`). Also unmeasured and accepted: `lie.png` now has 28 px of empty canvas
below him (the hat and its bells were the lowest thing in the frame), so he sits slightly high —
the user chose to publish as-is.

`work/publish_141.sh` republishes idempotently: it asserts the release page's digests match the
files on disk, moves `main` and the tag only if they differ, replaces an asset only if its size
differs, then downloads everything back and compares. The PAT is read from `GH_TOKEN` (env only)
and passed to git through `work/git_askpass.sh`, never put in a URL or a file.

## Repository About block

Set on 2026-12-31 with `set_repo_meta.py` (repo root). Three things worth remembering:

* a fine-grained PAT whose repo role is admin still needs **Repository permissions →
  Administration: Read and write** to call `PATCH /repos/{owner}/{repo}`; without it the API says
  403 *Resource not accessible by personal access token* while `permissions.admin` reads `true`.
* `topics` is **not** a parameter of `PATCH /repos/{owner}/{repo}` - the call returns 200 and drops
  it silently. Topics have their own endpoint, `PUT /repos/{owner}/{repo}/topics` with
  `{"names": [...]}`, which replaces the whole list.
* a fresh topic list takes a few seconds to show up on an **unauthenticated** GET, so read it back
  twice before concluding the write failed.

Live values, verified anonymously after the delay:

```
description  ElfBuddy — น้องเอลฟ์บนหน้าจอ Windows ... (250 chars, Thai + English)
homepage     https://github.com/mcsklive/elf-buddy/releases/latest
topics       christmas, desktop-companion, desktop-pet, elf, go, python,
             single-file-exe, thai, tkinter, windows, windows-desktop
```

## Tokens

Two PATs were pasted into the chat during this work. The user agreed to **revoke both** when
finished. Nothing here stores a token: `GH_TOKEN` only, and `git_askpass.sh` answers git's prompt
from that variable.

## Deliberate history shape

`main` may sit one or more **docs-only** commits ahead of the `v1.4.1` tag - `analysis/` and the
root-level tools are not part of the shipped pack, and `ElfBuddy/manifest.json` (what
`updatecheck` reads from `updateref=main`) is byte-identical on both, which is proven by running a
1.4.1 install against the live repository and getting *"this is the latest version"* with exit
code 0.
