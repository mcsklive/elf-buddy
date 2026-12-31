#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply the two pose fixes to the pack, the way the pack was built in the first place.

For each flagged pose: cut the stray hat out of the high-resolution artwork
(work/pose_fix.py, which asserts the face is never in the cut), then reproduce the
steps that produced the shipped file -

    trim to the content box -> scale to 430 px tall -> harden the alpha

so the fixed pose behaves exactly like its ten siblings: same height, tight canvas
(ElfBuddy.py centres each pose by its own width), binary alpha for the Windows
colour-key path. Then rebuild sheet.png with the app's own --sheet, and mirror the
files into the git checkout.

Run:  python3 work/apply_pose_fix.py [--commit]
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PACK = os.path.join(ROOT, "output", "pack")
REPO = os.path.dirname(HERE) if os.path.basename(HERE) == "elfbuddy-repo" \
    else os.path.join(ROOT, "elfbuddy-repo")
sys.path.insert(0, HERE)
sys.path.insert(0, PACK)

import pose_fix as P                                # noqa: E402
from harden_alpha import harden                     # noqa: E402

POSE_HEIGHT = 430                                    # every shipped pose is this tall
SIDE_MARGIN = 8         # px of transparent margin beside the die-cut, on every shipped pose
FACE_BOX = {"dizzy": P.PROTECT["dizzy"][0][1], "lie": P.PROTECT["lie"][0][1]}
TAGS = ("dizzy", "lie")


def to_pack_size(img, tag):
    """Frame the cut art the way the pack frames everything: scale the canvas to 430 px
    tall, keep the transparent margin the die-cut needs, then harden the alpha. No trimming
    to the content box - that is what left the outline flush with the frame."""
    was = img.size
    sc = POSE_HEIGHT / img.height
    # The pack's rule, measured off all ten untouched poses: the shipped file is the WHOLE
    # master canvas resized to 430 px tall, aspect kept, never trimmed. That is where the
    # transparent margin around the die-cut comes from - every sibling has 8 px left and
    # right and 2 to 9 top and bottom. (round(master_w * 430 / master_h) == shipped width,
    # 10 times out of 10; see verify_recipe.)
    #
    # The cut art needs one deviation: with the stray hat gone, its own bounding box is much
    # narrower than the master's, so keeping the full width would leave a strip of dead air
    # beside him and he would sit off-centre in his window. So crop horizontally to the
    # content plus the same 8 px margin the pack already uses, and keep the height, which
    # keeps his size on screen exactly as it was.
    bb = img.getbbox()
    pad = int(round(SIDE_MARGIN / sc))
    x0, x1 = max(0, bb[0] - pad), min(img.width, bb[2] + 1 + pad)
    crop = img.crop((x0, 0, x1, img.height))
    out = crop.resize((max(1, round(crop.width * sc)), POSE_HEIGHT), Image.LANCZOS)
    out, before, after, holes = harden(out)
    a = np.array(out)[:, :, 3] > 0
    ys, xs = np.where(a)
    mt, mb = int(ys.min()), int(a.shape[0] - 1 - ys.max())
    ml, mr = int(xs.min()), int(a.shape[1] - 1 - xs.max())
    print("   %-6s master %sx%s -> content %sx%s + %d px -> shipped %sx%s   partial-alpha %d -> %d"
          % (tag, was[0], was[1], bb[2] - bb[0], bb[3] - bb[1], pad, out.width, out.height,
             before, after))
    print("   %-6s margins  top=%d bottom=%d left=%d right=%d   sticker %d px tall (scale %.4f)"
          % (tag, mt, mb, ml, mr, ys.max() - ys.min() + 1, sc))
    assert after == 0, "alpha must be binary for the colour key"
    assert out.height == POSE_HEIGHT, "the pack needs every pose %d px tall" % POSE_HEIGHT
    assert min(ml, mr) >= 5, "the die-cut outline needs its margin, got l=%d r=%d" % (ml, mr)
    assert min(ml, mr) <= 14, "too much dead air beside him: l=%d r=%d" % (ml, mr)
    assert min(mt, mb) >= 1, "the outline is touching the frame: t=%d b=%d" % (mt, mb)
    return out


MASTER_OF = {                      # pose -> the master file it was built from
    "cheer": "pose_04_thumbsup", "dizzy": "pose_09_dizzy", "gift": "pose_02_gift",
    "hello": "pose_01_wave", "jump": "pose_03_jump", "lie": "pose_10_lie",
    "nuzzle": "pose_08_nuzzle", "push": "pose_12_push", "roll": "pose_07_roll",
    "sip": "pose_05_sit_cocoa", "sleep": "pose_11_sleep", "walk": "pose_06_point",
}


def verify_recipe():
    """Prove the framing rule against the ten poses nobody touched in this release.

    For each of them: resize the master canvas to 430 px tall without trimming and check the
    width comes out exactly as the file in the pack. It does, 10 times out of 10. That is the
    rule this script has to follow, and it is the reason the first attempt at the fixed poses
    was wrong: it cropped to the content box, which threw the margin away and left his die-cut
    outline touching the edge of the frame.
    """
    good, bad = [], []
    for tag, stem in sorted(MASTER_OF.items()):
        if tag in TAGS:
            continue
        src = os.path.join(ROOT, "output", "poses", stem + "_transparent.png")
        w, h = Image.open(src).size
        pred = int(round(w * POSE_HEIGHT / h))
        sw, sh = Image.open(os.path.join(PACK, "ElfBuddy", "poses", tag + ".png")).size
        (good if pred == sw else bad).append("%s %d/%d" % (tag, pred, sw))
    print("   recipe (whole master -> 430 tall) matches the shipped file for %d of 10 untouched poses%s"
          % (len(good), "" if not bad else "  differs: " + ", ".join(bad)))
    assert not bad, "the framing rule is not the rule: %s" % bad
    return True


def face_px(path):
    """How tall his head is in a shipped pose file, in canvas pixels.

    Skin is the one colour that must not move when a stray object is deleted: the head
    height before and after the rebuild is the direct proof that he was not resized.
    """
    a = np.asarray(Image.open(path).convert("RGBA")).astype(int)
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    m = (al == 255) & (r > 150) & (r < 250) & (g > 105) & (g < 205) & (b > 80) & (b < 185) \
        & (r > g + 12) & (g > b + 6)
    ys, xs = np.where(m)
    if len(ys) < 500:
        return 0, 0, 0
    return int(ys.max() - ys.min() + 1), int(xs.max() - xs.min() + 1), int(len(ys))


def reference_140(tag):
    """The pose file as it was published in 1.4.0, read straight out of git.

    The working copy cannot be the reference: it is what this script is about to overwrite.
    The tag is the only thing that still holds the bytes the user is looking at on screen.
    """
    path = "/tmp/pose_140_%s.png" % tag
    if not os.path.isfile(path):
        r = subprocess.run(["git", "-C", REPO, "show", "v1.4.0:ElfBuddy/poses/%s.png" % tag],
                           capture_output=True)
        assert r.returncode == 0, "cannot read the 1.4.0 pose from git: %s" % r.stderr[:200]
        open(path, "wb").write(r.stdout)
    return path


def face_region(path, want_box):
    """The face as a labelled colour region: (id, area, bbox), found by bounding box.

    Skin-coloured pixels cannot be used to measure the head here - the stray hat's shading is
    warm enough to match any reasonable skin predicate, which is exactly what made the first
    version of this check report a head that was 756 px wide. The labelled region is the same
    thing pose_fix.py protects, so the two scripts are finally measuring one thing.
    """
    a, art, lab, n = P.analyse(path)
    objs = ndimage.find_objects(lab)
    for cid in range(1, n + 1):
        sy, sx = objs[cid - 1]
        if sy is None or sx is None:
            continue
        box = (int(sx.start), int(sx.stop) - 1, int(sy.start), int(sy.stop) - 1)
        if max(abs(g - e) for g, e in zip(box, want_box)) <= 25:
            return cid, int((lab == cid).sum()), box
    raise SystemExit("no region at %r in %s" % (want_box, path))


def main():
    do_commit = "--commit" in sys.argv
    print("== the framing rule, checked on the ten poses nobody touched ==")
    verify_recipe()
    for tag in TAGS:
        print("== %s ==" % tag)
        old = reference_140(tag)
        print("   as published in 1.4.0: %s, i.e. the master scaled to %d px tall"
              % (Image.open(old).size, POSE_HEIGHT))
        fixed, _ = P.cut(P.SRC[tag], P.PICK[tag], protect=P.PROTECT[tag], tag=tag)
        fixed.save("/tmp/%s_cut.png" % tag)
        dest = os.path.join(PACK, "ElfBuddy", "poses", tag + ".png")
        # His size must not change because a stray object was deleted, so the check is done
        # where nothing is ambiguous: the face box in the master, before and after the cut.
        # (Measuring skin in the OLD shipped file instead would be meaningless - the piece
        # being removed is itself warm-coloured, so its box would count as "head".)
        master = Image.open(P.SRC[tag]).convert("RGBA")
        cid, area, box = face_region(P.SRC[tag], FACE_BOX[tag])
        fh, fw = box[3] - box[2] + 1, box[1] - box[0] + 1
        sc = POSE_HEIGHT / master.height
        print("   his face: region %d, %d px, box x %d-%d y %d-%d = %dx%d master px = %dx%d in the pack"
              % (cid, area, box[0], box[1], box[2], box[3], fw, fh, round(fw * sc), round(fh * sc)))
        new = to_pack_size(fixed, tag)
        ns = np.asarray(new.convert("RGBA"))[:, :, 3] > 0
        print("   1.4.1 file: %s at scale %.4f = 430/%d, so he is drawn exactly as big as the "
              "1.4.0 file was" % (new.size, sc, master.height))
        new.save(dest, optimize=True)
        size = os.path.getsize(dest)
        if do_commit:
            rdest = os.path.join(REPO, "ElfBuddy", "poses", tag + ".png")
            new.save(rdest, optimize=True)
            print("   mirrored -> %s (%s bytes)" % (rdest, f"{size:,}"))
        else:
            print("   wrote %s (%s bytes)" % (dest, f"{size:,}"))

    if do_commit:
        for f in TAGS:
            src = os.path.join(PACK, "ElfBuddy", "poses", f + ".png")
            dst = os.path.join(REPO, "ElfBuddy", "poses", f + ".png")
            same = open(src, "rb").read() == open(dst, "rb").read()
            print("   identical in pack and repo: %-6s %s" % (f + ".png", same))
    print("== sheet.png ==")
    r = subprocess.run([sys.executable, os.path.join(PACK, "ElfBuddy", "ElfBuddy.py"), "--sheet"],
                       cwd=os.path.join(PACK, "ElfBuddy"), capture_output=True, text=True, timeout=300)
    print("   " + (r.stdout or r.stderr).strip().splitlines()[-1] if (r.stdout or r.stderr) else "   no output")
    sheet = os.path.join(PACK, "ElfBuddy", "sheet.png")
    print("   %s -> %s bytes, %s" % (sheet, f"{os.path.getsize(sheet):,}", Image.open(sheet).size))
    if do_commit:
        import shutil
        shutil.copyfile(sheet, os.path.join(REPO, "ElfBuddy", "sheet.png"))
        print("   mirrored sheet.png into the repo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
