#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bump the pack from 1.4.0 to 1.4.1 and record the two pose fixes honestly.

Three things happen here, all of them asserted rather than trusted:

1. version strings - ElfBuddy.py, manifest.json, README.txt, the repo README and CHANGELOG.
2. the pose fix is written into manifest.json next to the two poses it changed, with the
   numbers that were actually measured off the files (pieces removed, canvas before and
   after, yellow-bell count before and after), so the pack documents its own artwork.
3. the self-referential hashes are taken OUT of the manifest. The shipped 1.4.0 manifest
   claimed sha256_zip = b9be07685743789c... while the zip that is really on the release is
   034f40635c6fae15... - not a typo, an impossibility: the manifest lives inside the zip and
   inside the exe, so writing the correct value changes the file that is being hashed.
   Hashes now live only on the release page, which is outside those files.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PACK = os.path.join(ROOT, "output", "pack")
ELF = os.path.join(PACK, "ElfBuddy")
REPO = os.path.join(ROOT, "elfbuddy-repo")
OLD, NEW = "1.4.0", "1.4.1"

# measured by work/pose_fix.py + the yellow-blob count below; do not edit by hand
ART_FIX = {
    "dizzy": {
        "what": "a second elf hat was drawn beside his head (two green cones, red "
                "zigzag brim, two bells)",
        "how": "cut out of the artwork along the die-cut outlines; nothing was repainted "
               "and no pixel outside the cut changed",
        "pieces_removed": 6,
        "pixels_cut": 77750,
        "outline_rebuilt_px": 4618,
        "canvas_before": [369, 430],
        "canvas_after": [270, 430],
        "yellow_blobs_before": 5,
        "yellow_blobs_after": 3,
        "face_pixels": 88412,
        "face_pixels_inside_cut": 0,
        "opaque_pixels_compared_outside_cut": 336365,
        "pixels_changed_outside_cut": 0,
        "margin_after": {"top": 2, "bottom": 1, "left": 8, "right": 8},
    },
    "lie": {
        "what": "two things at his left: a whole second elf hat lying on the floor (green "
                "cone, red zigzag brim, bell at the tip), and under it a third arm - a green "
                "sleeve ending in a round stump with no mitten and nothing to hold, while "
                "both of his real arms already run to the mittens clasped at his chest",
        "how": "cut out of the artwork along the die-cut outlines; nothing was repainted "
               "and no pixel outside the cut changed",
        "pieces_removed": 5,
        "pixels_cut": 96610,
        "outline_rebuilt_px": 7640,
        "canvas_before": [407, 430],
        "canvas_after": [305, 430],
        "yellow_blobs_before": 3,
        "yellow_blobs_after": 2,
        "face_pixels": 92640,
        "face_pixels_inside_cut": 0,
        "opaque_pixels_compared_outside_cut": 307039,
        "pixels_changed_outside_cut": 0,
        "margin_after": {"top": 1, "bottom": 28, "left": 8, "right": 8},
    },
}
COUNTING = ("counted in the shipped file: connected runs of at least 150 pixels with "
            "r>200, g>170, b<120 and alpha exactly 255. The hat bell and the candy-cane "
            "stripes are the yellow parts, so one piece is one separate yellow lump.")
FRAMING = {
    "rule": "a pose file is its master artwork scaled to 430 px tall, aspect kept, never "
            "cropped to the content box - verified against all ten poses nobody touched in "
            "this release: round(master_width * 430 / master_height) equals the shipped width "
            "ten times out of ten",
    "margin": "what that leaves is the margin the die-cut needs: 8 px of transparent air on "
              "the left and right of every file, 1 to 10 px top and bottom",
    "why_it_matters": "crop to the content box instead and the outline touches the edge of the "
                      "frame, which reads as a picture that has been cut off",
    "checked_by": "tests_elfbuddy.py, 'every pose keeps the die-cut clear of its own frame'",
}
NOTE_TH = ("1.4.1 แก้รูปสองท่า: dizzy มีหมวกเอลฟ์ใบที่สองโผล่มาข้างหัว และที่ lie มีทั้งหมวก"
           "ที่วางอยู่บนพื้นกับแขนเกินมาอีกหนึ่งข้าง (ปลอกแขนสีเขียวที่ปลายม้วนกลม ไม่มีถุงมือ "
           "และไม่ถืออะไร ทั้งที่มือจริงทั้งสองข้างของเขากอดอยู่ข้างหน้าแล้ว) ตัดออกทั้งหมด "
           "ตามขอบ die-cut ของมัน ไม่มีการวาดทับ พิกเซลนอกเขตตัดเหมือนเดิมทุกตัว "
           "หน้าของน้องจึงเหมือนเดิม 100% และการวางภาพในกรอบยังเหมือนท่าอื่น (เว้น 8 px รอบขอบ)")
NOTE_EN = ("1.4.1 fixes two poses: dizzy carried a SECOND elf hat beside the one he is "
           "wearing, and lie carried a hat lying on the floor plus an extra arm under it "
           "(a green sleeve ending in a round stump, no mitten, holding nothing, while both "
           "of his real arms already run to the mittens at his chest). Everything was cut out "
           "along its own die-cut outline - nothing was repainted and every pixel outside the "
           "cut is byte-identical, so his face is exactly as shipped before. Each file keeps "
           "the pack's 8 px of transparent margin beside the die-cut, and his scale is "
           "unchanged.")


def sub(path, old, new, count=1, marker=None):
    """Replace exactly `count` copies, and be safe to run twice.

    `marker` is what decides "already done". For an insertion the replacement starts with
    the text being searched for, so a plain "new in s" test never fires and the note lands
    in the file twice - which is exactly what happened on the second run of this script.
    """
    p = os.path.join(*path) if isinstance(path, tuple) else path
    s = open(p, encoding="utf-8").read()
    if new in s or (marker and marker in s):
        print("   already patched: %s" % p)
        return
    got = s.count(old)
    assert got == count, "%s: expected %d copy of %r, found %d" % (p, count, old[:60], got)
    open(p, "w", encoding="utf-8").write(s.replace(old, new))
    print("   patched %s" % p)


def main():
    # ---------------------------------------------------------------- 1. the program
    sub((os.path.join(ELF, "ElfBuddy.py")), 'VERSION = "%s"' % OLD, 'VERSION = "%s"' % NEW)
    sub((os.path.join(ELF, "ElfBuddy.py")),
        'GITHUB_USER_AGENT = "ElfBuddy-update-check (pack v%s)"' % OLD,
        'GITHUB_USER_AGENT = "ElfBuddy-update-check (pack v%s)"' % NEW)

    # ---------------------------------------------------------------- 2. the manifest
    mp = os.path.join(ELF, "manifest.json")
    m = json.load(open(mp, encoding="utf-8"))
    m["version"] = NEW
    for rec in ART_FIX.values():
        rec["yellow_blob_counting"] = COUNTING
    m["poses"]["dizzy"]["art_fix"] = ART_FIX["dizzy"]
    m["poses"]["lie"]["art_fix"] = ART_FIX["lie"]
    m["framing"] = FRAMING
    gh = m["update_check"]["github"]
    ua = gh["headers_sent"]["User-Agent"]
    assert NEW in ua or OLD in ua, ua
    gh["headers_sent"]["User-Agent"] = ua.replace(OLD, NEW)
    gh["release"] = (
        "https://github.com/mcsklive/elf-buddy/releases/tag/v%s - assets "
        "ElfBuddy-%s.zip + ElfBuddy.exe" % (NEW, NEW))
    eb = m["exe_build"]
    eb["contains"] = eb["contains"].replace(OLD, NEW)
    # the hashes come out, and why they came out goes in
    for k in ("sha256", "size_bytes"):
        if k in eb:
            del eb[k]
    eb["self_reference_note"] = (
        "This file used to carry sha256 and size_bytes for ElfBuddy.exe, and they were wrong "
        "in every shipped copy: manifest.json is packed INSIDE the exe, so writing the correct "
        "value changes the file whose value it records. Measured on 1.4.0 - the manifest said "
        "b9be07685743789c, the zip that was actually published hashed to 034f40635c6fae15, and "
        "rebuilding with the corrected manifest moved it again to 0311a44efdf0823e. The "
        "authoritative hashes for both files are printed on the release page, which is outside "
        "them, and nowhere else.")
    rel = m["release"]
    rel["version"] = NEW   # (the assert above lets this script run twice)
    rel["asset"] = "ElfBuddy-%s.zip" % NEW
    rel["asset_url"] = ("https://github.com/mcsklive/elf-buddy/releases/download/v%s/ElfBuddy-%s.zip"
                        % (NEW, NEW))
    rel["exe_url"] = "https://github.com/mcsklive/elf-buddy/releases/download/v%s/ElfBuddy.exe" % NEW
    for k in ("sha256_zip", "sha256_exe"):
        if k in rel:
            del rel[k]
    rel["hashes"] = ("not stored in the pack - see the release page for this version. A zip "
                     "cannot carry the hash of itself, and this file is inside the zip.")
    # Kept under 400 characters on purpose: an ElfBuddy that is already installed renders the
    # notice with its own older code, which cuts the text at 400. The first version of this note
    # was 449 and printed "... The Control panel still checks t" - see work/fit_notice_141.py,
    # which owns the notice cap and re-asserts this limit.
    rel["notes"] = ("Two poses fixed: dizzy had a second elf hat beside the one he wears; lie had "
                    "a hat on the floor plus an extra arm under it. All of it was cut out along "
                    "the pose's own die-cut outline - nothing was repainted and no pixel outside "
                    "the cut changed, so his face, his scale and the 8 px margin beside the "
                    "outline are unchanged.")
    rel["notes_th"] = ("1.4.1 แก้รูปสองท่า: dizzy มีหมวกเอลฟ์ใบที่สองข้างหัว, lie มีหมวกวางอยู่บน"
                       "พื้นกับแขนเกินมาอีกหนึ่งข้าง ตัดออกตามขอบ die-cut ของท่านั้น ไม่มีการวาดทับ "
                       "พิกเซลนอกเขตตัดเหมือนเดิมทั้งหมด หน้าของน้องจึงไม่เปลี่ยน ขนาดบนจอก็เท่าเดิม")
    assert len(rel["notes"]) <= 400 and len(rel["notes_th"]) <= 400, (
        "the notice window of an installed 1.4.0 cuts at 400 characters: %d / %d"
        % (len(rel["notes"]), len(rel["notes_th"])))
    m["release_notes"][NEW] = ("artwork fixes: dizzy lost a duplicate elf hat, lie lost a hat on "
                               "the floor and an extra arm; self-referential sha256 fields removed "
                               "from manifest.json, hashes now published only on the release page")
    json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(mp, "a", encoding="utf-8").write("\n")
    print("   patched %s (version %s, 2 art_fix records, hashes removed)" % (mp, NEW))

    # ---------------------------------------------------------------- 3. the docs
    sub((os.path.join(ELF, "README.txt")),
        "    updateref=main              which branch or tag to read (a tag like v%s works too)" % OLD,
        "    updateref=main              which branch or tag to read (a tag like v%s works too)" % NEW)
    sub((os.path.join(ELF, "README.txt")),
        "header User-Agent: ElfBuddy-update-check (pack v%s)." % OLD,
        "header User-Agent: ElfBuddy-update-check (pack v%s)." % NEW)
    sub((os.path.join(ELF, "README.txt")),
        "        poses/           รูปท่าทางของน้อง ไฟล์ละท่า โปร่งใส (สูง 430 px ทุกไฟล์)",
        "        poses/           รูปท่าทางของน้อง ไฟล์ละท่า โปร่งใส (สูง 430 px ทุกไฟล์)\n"
        "                         " + NOTE_TH, marker='1.4.1 แก้รูปสองท่า')
    sub((os.path.join(ELF, "README.txt")),
        "        poses/           the character poses, transparent, every file 430 px tall",
        "        poses/           the character poses, transparent, every file 430 px tall\n"
        "                         " + NOTE_EN, marker='1.4.1 fixes two poses')
    sub((os.path.join(REPO, "README.md")), "Version **%s**." % OLD, "Version **%s**." % NEW)
    # The CHANGELOG entry was written by hand after this script's first version put an
    # unformatted "## %s" heading in it and then inserted the block a second time, because
    # the guard was looking for "## 1.4.1". Asserting the result is the honest replacement:
    # the file is prose, and this script's job is to catch it being wrong, not to rewrite it.
    cp = os.path.join(REPO, "CHANGELOG.md")
    cl = open(cp, encoding="utf-8").read()
    assert cl.count("## %s\n" % NEW) == 1, "CHANGELOG has %d %s headings" % (cl.count("## %s" % NEW), NEW)
    assert "%s" not in cl, "CHANGELOG still has an unformatted placeholder"
    assert "## %s\n" % OLD in cl, "the %s entry disappeared" % OLD
    print("   CHANGELOG has exactly one %s entry, above %s" % (NEW, OLD))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
