# Session state — ElfBuddy 1.4.1 (2026-12-31 ~10:40 UTC)

## Status: artwork fixes for two poses, rebuilt to the pack's own framing rule. Ready to publish.

What the user flagged, in order:

1. `dizzy` and `lie` each showed a **second elf hat** (arrows on the contact sheet).
2. After that was cut: **`lie` had an extra arm** and **`dizzy`'s outline touched the edge of
   the picture** ("รูปบนขอบภาพแหว่ง รูปล่างมีแขนเกินมา").

Both were real. The first pass cut only the hats and cropped the result to the content box,
which threw away the margin every other pose has - that is what looked "cut off at the edge".

## The pose files now

| | 1.4.0 | 1.4.1 | margin t/b/l/r | scale | pieces cut | px cut | outline rebuilt |
|---|---|---|---|---|---|---|---|
| `dizzy.png` | 369x430 | **270x430** | 2/1/8/8 | 430/976 = 0.4406 | 6 | 77,750 (17.8 %) | 4,618 px |
| `lie.png` | 407x430 | **305x430** | 1/28/8/8 | 430/956 = 0.4498 | 5 | 96,610 (22.5 %) | 7,640 px |

In `lie` the five pieces are the cone, the red zigzag brim, the bell, the pale sheen - and the
extra arm (region found by bounding box, not id: re-labelling moves ids). In `dizzy`: two cones,
the brim, a brim spike and two bells.

## The framing rule, finally measured instead of guessed

A shipped pose file is its master canvas **scaled to 430 px tall, aspect kept, never trimmed**.
Evidence: `round(master_w * 430 / master_h)` equals the shipped width for **10 of 10** untouched
poses, and 11 of 12 files carry exactly 8 px of transparent margin left and right (`sleep.png`
10 px). `verify_recipe()` in `apply_pose_fix.py` checks this on every run.

An earlier note in this file claimed "the shipped poses were NOT trim -> scale -> harden" - that
was right about the trim (trimming is wrong) and the reason is now known: no trim at all.

## The cut never touches his face

`pose_fix.py` refuses to write unless: no un-picked colour piece is touched; 0 px of the face
region falls inside the cut (88,412 px dizzy, 92,640 px lie); and every opaque pixel outside the
cut is byte-identical (336,365 px dizzy / 307,039 px lie checked, 0 changed). Both files were
then judged on a red background - the paper colour is white, so white-on-white hides leftovers.

Reproducibility: `apply_pose_fix.py` was run from `/var/tmp` as well as the workspace; the poses
and `sheet.png` came out byte-identical, and the payload inside `ElfBuddy.exe` (gzip at offset
1,960,928) hashes the same as the files on disk.

## manifest.json

- `version` 1.4.1; `art_fix` record for both fixed poses (with `margin_after`, `outline_rebuilt_px`
  and a `yellow_blob_counting` rule so the numbers are reproducible); new top-level `framing` block.
- No `sha256` / `size_bytes` anywhere: a manifest inside a zip cannot record that zip's hash.
  The 1.4.0 manifest promised `b9be07685743789c` for a zip that published as `034f40635c6fae15`.
  Digests are printed only on the release page. A test walks the JSON for 64-char hex strings.

## Checks run (all green, on the files that ship)

- `python3 tests_elfbuddy.py` -> **ALL CHECKS PASSED, 442 ok** (393 in 1.4.0, +49).
  New: the margin rule for all twelve poses, and the two fixed PNGs re-measured against `art_fix`.
  Negative control: fed the 1.4.0 art, both pose checks fire (369 vs 270, 5 yellow vs 3).
- `python3 github_probe.py` -> **GITHUB UPDATE PROBE PASSED, 53 ok**.
- `./exe/test_launcher.sh` -> **LAUNCHER TESTS PASSED, 15 ok**.
- `python3 build_pack.py` -> 28 entries, zip == folder byte for byte.

## Artifacts (1.4.1, not yet published)

- `output/pack/ElfBuddy/ElfBuddy.exe` 18,082,304 B, sha256 `b58bbdd6c84ec32d…`
- `output/pack/ElfBuddy.zip` 21,310,176 B, sha256 `28e4deb95325a58f…`
- `work/release_141_preview.png` 1,280x1,052, 588,301 B - the release asset `pose-fix-before-after.png`
- `work/release_141_body.md` - the release page text, with the two digests above
- commit + tag: local only. Nothing is pushed; the PAT from 1.4.0 was revoked and deleted.
  Publish with `GH_TOKEN=… bash work/publish_141.sh` (checks the page against the files, pushes
  `main` + `v1.4.1`, uploads three assets, publishes, reads it back), then overwrite both Drive
  files: zip `1m9Vcfs-sorGhM25RV-ioZYDcCAyT-PBb`, exe `1nY8yiLoWwfMes9j6rsWeKN3hE-6aN9b9`.

## Still unverified (tell the user, do not assert)

- Real Windows: double-clicking `ElfBuddy.exe`, SmartScreen, the right-drag / double-click tricks.
- The 1.4.1 update notice, which can only be exercised from an installed 1.4.0 once v1.4.1 is on
  the repository.
- Repository description / homepage / topics: PATCH returns 403 (token lacks Administration).
- `.github/workflows/` is gitignored: the token has no Workflows scope, so a workflow push 422s.
  The file is kept outside the repo at `../ci/elf-buddy-ci.yml`.

## Next possible steps (only if the user asks)

- Publish, then run the 1.4.0 -> 1.4.1 notice check end to end.
- Windows log feedback; more gestures on the same Jiggle hysteresis.
