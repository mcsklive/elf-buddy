#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cut a duplicated elf hat out of a pose without touching his face.

Both poses the user flagged (dizzy, lie) carry a SECOND hat: the generator drew an
extra green cone with red zigzag brim and its own bells, sitting where no hat
belongs. His face must not change by one pixel, so nothing is repainted and
nothing is re-generated - the fix is a cut along the artwork's own outlines.

How the cut works
-----------------
1. `art`   = pixels that are drawn (alpha on) and not the white die-cut ring.
   `colour` = the fills inside art, i.e. excluding the black ink strokes. Every
   drawn piece in this style is separated from its neighbour by an ink stroke, so
   4-connected components of `colour` are individual pieces: one cone, one bell,
   one brim. A seed therefore selects exactly one piece and never leaks.
2. `("reg", id, (x0,x1,y0,y1))` selects component `id` and **refuses to run** if
   its bounding box is not where the note says - so if the artwork or the labelling
   ever changes, this script stops instead of cutting the face off.
3. The union is grown by GROW px to swallow the pieces' own ink strokes, then every
   smaller colour piece whose centroid lands inside that envelope is added too
   (stray spikes and highlights of the same hat).
4. Deleted pixels that lie within RING_R of the surviving art become the new white
   die-cut ring; the rest turns transparent. The ring is only ever repaired inside
   the wound - never widened - so the fixed pose keeps the same border as its
   eleven siblings.

Run:  python3 work/pose_fix.py dizzy [src] [out]     (see SRC / PICK below)

What is and is not published
----------------------------
The high-resolution masters these tools read (`output/poses/pose_*_transparent.png`) are not
published: they were generated from a private photograph, and the pack ships only the finished
430 px poses. Everything else they need is in the repository - `harden_alpha.py`,
`ElfBuddy.py --sheet`, and the asserts below - so run them from the workspace that holds
`output/poses/`; elsewhere they stop with an explanation rather than a traceback.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

# His face must not change - that is a standing rule, so it is asserted, not assumed.
PROTECT = {
    "dizzy": [(7, (331, 673, 203, 612), "his face")],
    "lie": [(7, (273, 618, 203, 612), "his face")],
}

# Absolute, so the tool works whatever directory it is run from: ROOT is the workspace
# that holds output/poses (the unpublished masters) and output/pack (the pack).
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = {
    "dizzy": os.path.join(ROOT, "output", "poses", "pose_09_dizzy_transparent.png"),
    "lie": os.path.join(ROOT, "output", "poses", "pose_10_lie_transparent.png"),
}
RING_R = 17      # die-cut ring width to rebuild, high-res px
GROW = 13        # px a picked colour piece is grown by, to swallow its ink stroke
INK_NEAR = 15     # px from a surviving fill inside which an ink pixel must stay
HALO = 30      # px past the picked pieces' ink that the cut takes with it
KEEP_PX = 2      # px around a surviving colour piece that the cut may never enter
MIN_BLOB = 60    # px; a leftover speck smaller than this is dropped
STRICT = True      # False only for diagnosing where a difference came from
MIN_FILL = 120   # px; a colour region smaller than this is anti-aliasing, not a piece

# Every bbox below was read off the labelled image (see work/pose_regions.txt):
# which piece is which, with its colour, so a reviewer can check the choice.
PICK = {
    "dizzy": [
        (9,  (204, 309, 258, 613), "green cone dropping to his shoulder"),
        (11, (102, 261, 267, 384), "green cone pointing up-left"),
        (12, (264, 337, 280, 485), "red zigzag brim of the stray hat"),
        (8,  (274, 305, 223, 256), "top spike of that brim"),
        (13, (43, 107, 394, 457), "yellow bell on the up-left cone"),
        (18, (197, 261, 620, 690), "yellow bell on the lower cone"),
        # NOT picked, on purpose: 22 + 20 are his red mitten (x261-353, y628-704) and
        # 6 is the star of the dizzy gag (x296-329, y137-169) - the assertions below
        # would stop the run if either id ever came to mean something else.
    ],
    "lie": [
        (13, (43, 280, 536, 870), "green cone lying where his arm should be"),
        (12, (215, 349, 529, 814), "red zigzag brim of that hat"),
        (39, (181, 246, 847, 913), "yellow bell at its tip"),
        (38, (170, 212, 817, 833), "pale sheen low on that cone"),
        # The hat is gone, and with it the reason this next one was missed the first time:
        # while the cone was drawn over it, this read as part of the hat's shadow. It does not.
        # It is a third limb - a green sleeve sweeping down to his left and ending in a round
        # stump with no mitten, no hand and nothing to hold, while both of his real arms
        # (14 up top, and the one on his right) already run to the clasped mittens at his
        # chest. Addressed by bbox, not id: ids move when the artwork is re-labelled.
        (None, (320, 442, 697, 806), "the extra arm lying on the floor at his left"),
        # NOT picked, on purpose: 14 is his real right upper arm (it runs to mitten 19),
        # 28 is the side of his tunic, 19 + 17 + 18 + 20 are the clasped mittens.
    ],
}


def analyse(path):
    a = np.array(Image.open(path).convert("RGBA")).astype(np.int32)
    rgb, al = a[:, :, :3], a[:, :, 3]
    lo, hi = rgb.min(2), rgb.max(2)
    # three kinds of pixel inside the sticker: the white die-cut ring and its
    # grey shadow ("paper"), the black ink strokes, and the colour fills. Only the
    # fills are safe to select - the ink and the paper are what separate one drawn
    # piece from the next. Note the dark-green shadow side of a cone is a FILL
    # (max ~90), so the ink cut-off has to sit below it, or a stub is left behind.
    paper = (lo > 195) & (hi - lo < 24)
    ink = rgb.max(2) < 80
    art = (al > 0) & ~paper
    colour = ndimage.binary_opening((al > 0) & ~paper & ~ink, structure=np.ones((3, 3)))
    lab, n = ndimage.label(colour, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    # Anti-aliasing along every ink stroke leaves hundreds of 9-50 px "colour regions"
    # (grey-green, rgb ~ 125,135,115) that are not pieces of the drawing at all. Left
    # in, they do two kinds of damage: they block the cut (the guard keeps 2 px around
    # every surviving region, so a speck on the far side of a stroke protects the stroke)
    # and they seed the ring rebuild, which is how a white band tracing the deleted hat
    # came to stay behind. Anything under MIN_FILL is treated as ink, not as a piece.
    if n:
        sz = ndimage.sum(colour, lab, range(1, n + 1))
        small = np.zeros(n + 1, bool)
        small[1:] = sz < MIN_FILL
        if small.any():
            lab = np.where(small[lab], 0, lab)
            keep = np.cumsum(np.concatenate(([0], (~small[1:]).astype(int))))
            lab = keep[lab]
            n = int(keep[-1])
    return a, art, lab, n


def pick_mask(tag, lab, n, want):
    """Resolve PICK entries to a boolean mask, verifying every bounding box.

    An entry may give the region id, or None to say "find the region whose bounding box is
    this one". Re-labelling moves the ids around whenever the artwork or this file changes,
    so a piece that has to be picked without an id is safer addressed by where it is.
    """
    base = np.zeros(lab.shape, bool)
    objs = ndimage.find_objects(lab)

    def bbox_of(cid):
        sy, sx = objs[cid - 1]
        return (int(sx.start), int(sx.stop) - 1, int(sy.start), int(sy.stop) - 1)

    def near(got, box, tol=25):
        return max(abs(g - e) for g, e in zip(got, box)) <= tol

    for cid, box, note in want:
        if cid is None:
            hits = [c for c in range(1, n + 1) if objs[c - 1] is not None and near(bbox_of(c), box)]
            if len(hits) != 1:
                raise SystemExit("%s: %r matches %d regions by bbox (%s), expected exactly 1: %s"
                                 % (tag, note, len(hits), box,
                                    ["%d %s" % (c, bbox_of(c)) for c in hits]))
            cid = hits[0]
            print("   located %-52s as region %d by bbox" % (note[:52], cid))
        if cid > n:
            raise SystemExit("region id %d (%s) does not exist: only %d regions" % (cid, note, n))
        ys, xs = np.where(lab == cid)
        got = bbox_of(cid)
        if not near(got, box):
            raise SystemExit("region %d (%s) moved: expected x %d-%d y %d-%d, found x %d-%d y %d-%d"
                             % (cid, note, box[0], box[1], box[2], box[3], got[0], got[1], got[2], got[3]))
        print("   pick %3d  %-6s %6d px  x %4d-%4d y %4d-%4d" % (cid, "ok", len(xs), *got))
        base |= lab == cid
    grown = ndimage.binary_dilation(base, iterations=GROW)
    # any other colour piece that lives inside that envelope is part of the same hat
    for cid in range(1, n + 1):
        ys, xs = np.where(lab == cid)
        if len(xs) < 8 or base[int(ys.mean()), int(xs.mean())]:
            continue
        if grown[int(ys.mean()), int(xs.mean())] and not base[int(ys.mean()), int(xs.mean())]:
            base |= lab == cid
            print("   join %3d  %-6s %6d px  x %4d-%4d y %4d-%4d"
                  % (cid, "inside", len(xs), xs.min(), xs.max(), ys.min(), ys.max()))
    return base


def cut(path, want, ring_r=RING_R, protect=(), tag=""):
    """Return (fixed RGBA, overlay).

    What is deleted is a halo around the picked colour pieces: the pieces, the black
    ink that outlines them, and the white die-cut band that used to set them apart.
    Pixels belonging to a piece that survives (within KEEP_PX of one) are never
    touched - so the face, the real hat, the mittens and the shoes cannot be shaved
    even by a pixel, and that is asserted, twice.

    Two earlier schemes are worth writing down because both looked right and were not:

      * growing each picked fill by a fixed radius and trusting the artwork's own
        outlines: left the hat's black stroke and half its white band behind, a ghost
        of the shape in outline.
      * a Voronoi mid-line between the hat's fills and the surviving fills: a cone's
        pale sheen is light enough that the segmenter files it as "paper" rather than
        as a fill, so the sheen was never picked, stayed joined to the ring, and
        survived as a solid white silhouette of the hat - 660x400 px of it.
    """
    a, art, lab, n = analyse(path)
    sil = a[:, :, 3] > 0
    rgb = a[:, :, :3]
    lo, hi = rgb.min(2), rgb.max(2)
    paper = (lo > 195) & (hi - lo < 24)
    fill = lab > 0
    sel = pick_mask(None, lab, n, want)
    chosen = set(int(i) for i in np.unique(lab[sel]) if i > 0)

    def wound():
        core = ndimage.binary_dilation(sel, iterations=GROW)
        guard = ndimage.binary_dilation(fill & ~sel, iterations=KEEP_PX)
        return (ndimage.binary_dilation(core, iterations=HALO) & sil) & ~guard

    rem = wound()
    # a colour piece that ends up buried in the wound is part of the hat after all
    for _ in range(6):
        cents = ndimage.center_of_mass(np.ones_like(lab), lab, range(1, n + 1))
        extra = [i for i, (cy, cx) in enumerate(cents, start=1)
                 if rem[int(cy), int(cx)] and i not in chosen]
        if not extra:
            break
        for i in extra:
            chosen.add(i)
            sel |= lab == i
        print("   + %d more piece(s) belong to the hat: %s" % (len(extra), extra[:12]))
        rem = wound()
    assert not (fill & ~sel & rem).any(), "the cut reached a colour piece that was not picked"
    # "the face must not change" is a standing rule, so it is a named, checked region
    # and not a hope: the skin piece is located by id AND bounding box, and the run
    # stops if a single one of its pixels falls inside the cut.
    for cid, box, note in protect:
        region = lab == cid
        ys, xs = np.where(region)
        got = (int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max()))
        if max(abs(g - e) for g, e in zip(got, box)) > 25:
            raise SystemExit("PROTECT region %d (%s) is not where it was expected: %s vs %s"
                             % (cid, note, got, box))
        n_in = int((region & rem).sum())
        print("   protect %-10s region %d, %6d px, %d px of it inside the cut"
              % (note, cid, region.sum(), n_in))
        assert n_in == 0, "%s would have been cut" % note

    # Rebuild the die-cut band around the SURVIVING colour pieces only. Measuring it
    # from "art" instead was the bug: the ring has a hair-thin grey shadow line of its
    # own, that line is not white enough to be paper, so it counted as art, survived
    # the cut, and the repair then drew a 17 px white band along it - which is exactly
    # the white ghost of the deleted hat's outline.
    kept = art & ~rem
    band = rem & ndimage.binary_dilation(fill & ~sel, iterations=ring_r)
    new_sil = ndimage.binary_closing((sil & ~rem) | band, structure=np.ones((5, 5)))
    lb, k = ndimage.label(new_sil, structure=np.ones((3, 3)))
    if k > 1:
        sz = ndimage.sum(new_sil, lb, range(1, k + 1))
        keep = np.zeros(k + 1, bool)
        keep[1:] = sz >= MIN_BLOB
        new_sil = keep[lb]

    out = a.copy()
    out[:, :, 3] = np.where(new_sil, 255, 0)
    repaint = band & ~paper                    # keep an original ring shadow where it was
    out[repaint, :3] = (255, 255, 255)
    out[~new_sil, :3] = (255, 255, 255)        # invisible pixels must not leak colour
    print("   %d pieces removed, %d px cut (%.1f%% of the sticker), ring rebuilt %d px"
          % (len(chosen), (sil & ~new_sil).sum(), 100.0 * (sil & ~new_sil).sum() / sil.sum(),
             band.sum()))
    lost = (fill & ~sel) & (out[:, :, 3] == 0)
    assert not lost.any(), "%d px of a surviving colour piece lost its alpha" % lost.sum()
    # the whole point, checked end to end: outside the cut, not one byte moved, so the
    # face, the real hat and every limb are the same pixels the user already approved
    # Compare the *fully opaque* pixels only. The source PNG carries a soft alpha ramp
    # along every edge (harden_alpha() is what makes it binary later in the pipeline),
    # so asking about "alpha > 0" pixels reports ~14k "changes" that are just the ramp
    # being normalised to 255 - measured, then excluded from the claim.
    same = (out == a).all(axis=2)
    wound = ndimage.binary_dilation(rem, iterations=8)   # 8 = the notch closing reach
    outside = (a[:, :, 3] == 255) & ~wound
    moved = int((outside & ~same).sum())
    near = int((~outside & ~same).sum())
    assert not STRICT or moved == 0, "%d px changed outside the cut" % moved
    print("   every pixel outside the cut is identical: %d opaque px checked, %d changed"
          % (int(outside.sum()), moved))
    globals()["LAST_REM"] = rem
    if tag:
        Image.fromarray((rem * 255).astype(np.uint8)).save("/tmp/%s_rem.png" % tag)

    base = Image.new("RGBA", (a.shape[1], a.shape[0]), (238, 238, 242, 255))
    base.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))
    dbg = np.array(base.convert("RGB")).astype(np.int32)
    tint = np.zeros(a.shape[:2], dtype=np.int32)
    tint[band] = 120
    tint[rem & ~band] = 210
    dbg[:, :, 0] = np.clip(dbg[:, :, 0] + tint, 0, 255)
    dbg[:, :, 1:] = np.clip(dbg[:, :, 1:] - tint[..., None] // 3, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA"), Image.fromarray(dbg.astype(np.uint8), "RGB")


def on_bg(img, colour=(238, 238, 242)):
    bg = Image.new("RGBA", img.size, colour + (255,))
    bg.alpha_composite(img.convert("RGBA"))
    return bg.convert("RGB")


def dump(path, lo_x=0, hi_x=10**9, lo_y=0, hi_y=10**9):
    a, art, lab, n = analyse(path)
    rgb = a[:, :, :3]
    print("== %s : %d colour regions, bbox inside x[%d,%d] y[%d,%d] ==" % (path, n, lo_x, hi_x, lo_y, hi_y))
    sizes = ndimage.sum(np.ones_like(lab, dtype=np.int64), lab, range(1, n + 1))
    for i in np.argsort(sizes)[::-1]:
        ys, xs = np.where(lab == i + 1)
        if not (lo_x <= xs.mean() <= hi_x and lo_y <= ys.mean() <= hi_y) or len(xs) < 60:
            continue
        m = rgb[ys, xs].mean(0).astype(int)
        print("   id %3d area %6d  x %4d-%4d  y %4d-%4d  centre (%4d,%4d)  rgb %3d,%3d,%3d"
              % (i + 1, len(xs), xs.min(), xs.max(), ys.min(), ys.max(),
                 int(xs.mean()), int(ys.mean()), m[0], m[1], m[2]))


def main():
    if sys.argv[1] == "regions":
        return dump(sys.argv[2], *[int(v) for v in sys.argv[3:7]])
    tag = sys.argv[1]
    src = sys.argv[2] if len(sys.argv) > 2 else SRC[tag]
    if not os.path.isfile(src):
        raise SystemExit("no master at %s\n"
                         "The high-resolution pose masters are not published (they come from a "
                         "private photo), and this script cuts them, so it only runs in the "
                         "workspace that holds output/poses/. Pass a master path as the second "
                         "argument if it lives somewhere else." % src)
    dst = sys.argv[3] if len(sys.argv) > 3 else "/tmp/%s_cut.png" % tag
    fixed, overlay = cut(src, PICK[tag], protect=PROTECT.get(tag, ()), tag=tag)
    fixed.save(dst)
    s = 0.55
    on_bg(fixed).resize((int(fixed.width * s), int(fixed.height * s)),
                        Image.LANCZOS).save("/tmp/%s_result.png" % tag)
    overlay.resize((int(overlay.width * s), int(overlay.height * s)),
                   Image.LANCZOS).save("/tmp/%s_overlay.png" % tag)
    print("wrote %s %s | /tmp/%s_overlay.png | /tmp/%s_result.png" % (dst, fixed.size, tag, tag))


if __name__ == "__main__":
    main()
