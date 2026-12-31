#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Draw elf-themed Windows cursors (.cur / .ani) for the pointer setting.

CursorBuddy bakes its pointer geometry into the exe and installs it with
SetSystemCursor. Same idea here, but as files the user can look at and swap:

    arrow.cur   classic arrow silhouette, elf colours, bell on the tail
    arrow.ani   the same arrow, bell swinging  (the Themed pointer)
    hand.cur    link / hand-select: an elf mitten pointing up and left
    wait.ani    bell-and-baubles spinner for busy / app-starting
    preview.png every cursor at 8x on a checkerboard

Art is drawn at 4x then box-filtered down, because a 32 px arrow drawn
pixel by pixel looks chewed. Every file is written byte by byte in the classic
32 bpp BMP form (BITMAPINFOHEADER with double height, BGRA bottom-up, 1 bpp
AND mask) so Windows accepts it without needing PNG-in-ICO support.

Run:  python3 output/pack/make_pointers.py
"""
import math
import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

PACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ElfBuddy")
POINTERS = os.path.join(PACK, "pointers")
OUT = os.path.dirname(os.path.abspath(__file__))

GREEN = (25, 135, 63)
GREEN_D = (9, 78, 35)
RED = (225, 32, 40)
RED_D = (140, 16, 22)
GOLD = (250, 205, 20)
GOLD_D = (168, 124, 6)
WHITE = (252, 252, 250)
INK = (16, 16, 18)
OL = (78, 12, 24)          # dark candy-cane red used as the cursor outline
SS = 4                    # supersample factor
U = 32 * SS               # working size


def canvas():
    return Image.new("RGBA", (U, U), (0, 0, 0, 0))


def finish(im):
    """White die-cut ring, then down to 32 px with a box filter."""
    a = np.array(im)[:, :, 3] > 10
    ring = ndimage.binary_dilation(a, iterations=2 * SS) & ~a
    out = np.zeros((U, U, 4), np.uint8)
    out[ring] = (255, 255, 255, 255)
    img = Image.fromarray(out, "RGBA")
    img.alpha_composite(im)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    return img.resize((32, 32), Image.BOX)


def shape(mask_fn, fill_col, outline_w=2.4):
    """Draw a silhouette through mask_fn (white on black), then return an RGBA
    layer = fill inside + a uniform dark ring outside it. Drawing outlines by
    stroking each part leaves overlapping dark blobs at 32 px; deriving the
    ring from the union mask does not."""
    m = Image.new("L", (U, U), 0)
    mask_fn(ImageDraw.Draw(m))
    a = np.array(m) > 127
    k = max(1, int(round(outline_w * SS / 2.0)))
    ring = ndimage.binary_dilation(a, iterations=k) & ~a
    arr = np.zeros((U, U, 4), np.uint8)
    arr[a] = tuple(fill_col) + (255,)
    arr[ring] = tuple(OL) + (255,)
    return Image.fromarray(arr, "RGBA"), m


def clipped(layer, mask_img):
    """Keep only the pixels of `layer` that fall inside `mask_img`."""
    a = np.array(layer)
    a[:, :, 3] = np.minimum(a[:, :, 3], np.array(mask_img))
    return Image.fromarray(a, "RGBA")


def bell(d, cx, cy, r, swing=0):
    """Gold jingle bell with a highlight and a clasp line."""
    x = cx + swing
    d.ellipse([x - r, cy - r, x + r, cy + r], fill=GOLD + (255,),
              outline=GOLD_D + (255,), width=max(1, SS))
    d.line([x - r * 0.9, cy + r * 0.15, x + r * 0.9, cy + r * 0.15],
           fill=GOLD_D + (255,), width=SS)
    d.ellipse([x - r * 0.45, cy - r * 0.55, x - r * 0.05, cy - r * 0.15],
              fill=(255, 245, 170, 230))


# --------------------------------------------------------------------- art --
def arrow(bell_swing=0.0):
    im = canvas()
    d = ImageDraw.Draw(im, "RGBA")
    pts = [(4, 2), (4, 24), (9, 19), (12, 28), (15, 27), (12, 18), (19, 18)]
    pts = [(x * SS, y * SS) for x, y in pts]
    d.polygon(pts, fill=GREEN + (255,), outline=GREEN_D + (255,))
    d.line(pts + [pts[0]], fill=GREEN_D + (255,), width=SS)
    # elf collar zig-zag across the arrow head
    zig = [(4, 8), (6.5, 6.2), (9, 8), (11.5, 6.2), (13.5, 8)]
    d.polygon([(4 * SS, 10.5 * SS)] + [(x * SS, y * SS) for x, y in zig],
              fill=RED + (255,))
    d.line([(x * SS, y * SS) for x, y in zig], fill=RED_D + (255,), width=SS)
    # white cuff stripes on the shaft
    for k in (13.5, 16.0):
        d.line([(4 * SS, k * SS), (7.2 * SS, (k - 3.2) * SS)],
               fill=WHITE + (255,), width=SS)
    # bell hung from the tail, kept touching the arrow so it never floats
    bell(d, 18.4 * SS, 27.0 * SS, 3.7 * SS, swing=bell_swing * SS)
    return finish(im)


def mitten():
    """Link/hand-select pointer: an elf snow-glove in the classic pointing pose
    - white glove, red cuff with fur trim, gold bell, fingertip is the hotspot."""
    def glove(d):
        w = int(5.6 * SS)
        d.line([(14.8 * SS, 4.4 * SS), (15.2 * SS, 13.0 * SS)], fill=255, width=w)
        d.ellipse([(14.8 - 2.8) * SS, 3.0 * SS, (14.8 + 2.8) * SS, 8.6 * SS], fill=255)
        d.rounded_rectangle([8 * SS, 12 * SS, 24.5 * SS, 26 * SS], radius=5.5 * SS,
                            fill=255)
        d.rectangle([9 * SS, 18 * SS, 23 * SS, 26 * SS], fill=255)
        for cx, cy, r in ((23.6, 15.2, 2.8), (24.4, 18.6, 2.8), (23.4, 22.0, 2.7)):
            d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
                      fill=255)
        # thumb pushed out past the palm so the silhouette reads as a hand
        d.line([(11.0 * SS, 23.2 * SS), (6.2 * SS, 16.4 * SS)], fill=255,
               width=int(5.4 * SS))
        d.ellipse([(6.2 - 2.7) * SS, 13.7 * SS, (6.2 + 2.7) * SS, 19.1 * SS], fill=255)

    def cuff(d):
        d.rounded_rectangle([6.2 * SS, 23.4 * SS, 25.8 * SS, 31.4 * SS],
                            radius=2.6 * SS, fill=255)

    im = Image.new("RGBA", (U, U), (0, 0, 0, 0))
    g, gmask = shape(glove, WHITE, 2.4)
    im.alpha_composite(g)

    # shading inside the glove so it is not a flat white sheet
    sh = Image.new("RGBA", (U, U), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.pieslice([4 * SS, 8 * SS, 30 * SS, 32 * SS], 20, 150,
                fill=(206, 208, 214, 150))
    ds.pieslice([9 * SS, 13 * SS, 25 * SS, 27 * SS], 200, 340,
                fill=(255, 255, 255, 200))
    ds.line([(12.6 * SS, 13.6 * SS), (17.4 * SS, 13.2 * SS)],
            fill=(170, 172, 180, 230), width=int(1.3 * SS))
    im.alpha_composite(clipped(sh, gmask))

    c, cmask = shape(cuff, RED, 2.4)
    im.alpha_composite(c)
    cd = Image.new("RGBA", (U, U), (0, 0, 0, 0))
    dc = ImageDraw.Draw(cd)
    dc.rectangle([6.2 * SS, 23.6 * SS, 25.8 * SS, 26.4 * SS], fill=(250, 250, 248, 255))
    dc.rectangle([6.2 * SS, 29.6 * SS, 25.8 * SS, 31.4 * SS], fill=(RED_D[0], RED_D[1], RED_D[2], 255))
    dc.rectangle([6.2 * SS, 26.4 * SS, 25.8 * SS, 27.4 * SS], fill=(GREEN[0], GREEN[1], GREEN[2], 255))
    im.alpha_composite(clipped(cd, cmask))

    # little gold bell on the cuff corner
    bd = Image.new("RGBA", (U, U), (0, 0, 0, 0))
    bell(ImageDraw.Draw(bd), 25.2 * SS, 30.4 * SS, 2.5 * SS, 0)
    im.alpha_composite(bd)
    return finish(im)


def spinner(step, frames=8):
    """wait.ani: a ring of red/green/gold dots sweeping round like a loading
    spinner, with an elf bell in the middle that bobs. Busy cursors have to read
    at 32 px, and a ring of dots is the shape everyone already recognises."""
    im = Image.new("RGBA", (U, U), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy, N = 16.0, 16.0, 12
    cols = (RED, GREEN, GOLD)

    for k in range(N):                      # k = N-1 is the leading dot
        t = k / (N - 1.0)
        ang = math.tau * k / N + step * math.tau / frames
        rr = 11.2
        x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        rad = 1.5 + 1.5 * t                # newest dot is biggest and brightest
        alpha = 60 + int(195 * t)
        col = cols[k % 3]
        d.ellipse([(x - rad - 0.55) * SS, (y - rad - 0.55) * SS,
                   (x + rad + 0.55) * SS, (y + rad + 0.55) * SS],
                  fill=tuple(OL) + (alpha,))
        d.ellipse([(x - rad) * SS, (y - rad) * SS, (x + rad) * SS, (y + rad) * SS],
                  fill=tuple(col) + (alpha,))
        if t > 0.55:                       # glint on the leading dots
            g = rad * 0.5
            d.ellipse([(x - g) * SS, (y - rad * 0.9) * SS, (x + g) * SS,
                       (y - rad * 0.9 + g * 1.6) * SS], fill=(255, 255, 250, alpha))

    bell(d, cx * SS, (cy + 0.7 * math.sin(step * math.tau / frames)) * SS,
         4.3 * SS, 0)
    return finish(im)


# --------------------------------------------------------------- .cur writer --
def dib(im):
    w, h = im.size
    px = np.array(im)
    bgra = np.dstack([px[:, :, 2], px[:, :, 1], px[:, :, 0], px[:, :, 3]])[::-1]
    stride = ((w + 31) // 32) * 4
    mask = np.zeros((h, stride), np.uint8)
    solid = px[:, :, 3][::-1] > 127
    for y in range(h):
        for x in range(w):
            if not solid[y, x]:
                mask[y, x // 8] |= 0x80 >> (x % 8)
    hdr = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    return hdr + np.ascontiguousarray(bgra).tobytes() + mask.tobytes()


def cur_bytes(images, hotspots):
    n = len(images)
    dir_ = struct.pack("<HHH", 0, 2, n)          # type 2 = cursor group
    off = 6 + 20 * n
    entries, body = b"", b""
    for im, (hx, hy) in zip(images, hotspots):
        blob = dib(im)
        entries += struct.pack("<BBBBHHIIHH", im.width, im.height, 0, 0, 1, 32,
                               len(blob), off, hx, hy)
        body += blob
        off += len(blob)
    return dir_ + entries + body


def write_cur(path, images, hotspots):
    with open(path, "wb") as fh:
        fh.write(cur_bytes(images, hotspots))


def write_ani(path, curs, rate_ticks):
    # Windows wants cbSizeOf = 36 for the animated-cursor header, so the chunk
    # is 36 bytes: 8 documented DWORDs plus one pad word inside the declared
    # size. Packing only 32 bytes while declaring 36 shifts every later chunk
    # and makes the file unreadable -- caught by parsing the output back.
    anih = struct.pack("<9I", 36, len(curs), len(curs), 32, 32, 0, 0,
                       rate_ticks, 0)
    fram = b""
    for c in curs:
        fram += b"icon" + struct.pack("<I", len(c)) + c + (b"\x00" if len(c) % 2 else b"")
    body = (b"anih" + struct.pack("<I", len(anih)) + anih +
            b"LIST" + struct.pack("<I", len(fram) + 4) + b"fram" + fram)
    with open(path, "wb") as fh:
        fh.write(b"RIFF" + struct.pack("<I", len(body) + 4) + b"ANI " + body)


def build():
    os.makedirs(POINTERS, exist_ok=True)
    write_cur(os.path.join(POINTERS, "arrow.cur"), [arrow()], [(4, 2)])
    write_ani(os.path.join(POINTERS, "arrow.ani"),
              [cur_bytes([arrow(s)], [(4, 2)])
               for s in (0.0, 1.2, 2.4, 1.2, 0.0, -1.2, -2.4, -1.2)],
              rate_ticks=8)
    write_cur(os.path.join(POINTERS, "hand.cur"), [mitten()], [(15, 4)])
    write_ani(os.path.join(POINTERS, "wait.ani"),
              [cur_bytes([spinner(i)], [(16, 16)]) for i in range(8)],
              rate_ticks=7)
    return sorted(f for f in os.listdir(POINTERS) if f.endswith((".cur", ".ani")))


def preview():
    names = ["arrow.cur", "arrow.ani", "hand.cur", "wait.ani"]
    cell = 32 * 8
    W, H = len(names) * (cell + 26) + 26, cell + 74
    yy, xx = np.mgrid[0:H, 0:W]
    bg = np.full((H, W, 3), 248, np.uint8)
    bg[((xx // 16 + yy // 16) % 2) == 1] = (226, 226, 234)
    sheet = Image.fromarray(bg, "RGB")
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        im = first_image(os.path.join(POINTERS, n))
        big = im.resize((cell, cell), Image.NEAREST)
        x = 14 + i * (cell + 26)
        sheet.paste(big.convert("RGB"), (x, 14), big)
        d.rectangle([x - 1, 13, x + cell, 13 + cell], outline=(170, 170, 182))
        d.text((x + 2, cell + 20), n, fill=(28, 28, 34))
        e = cursor_entries(os.path.join(POINTERS, n))[0]
        tag = "hotspot %d,%d" % (e["hx"], e["hy"])
        if n.endswith(".ani"):
            tag = "animated, frame 0   " + tag
        d.text((x + 2, cell + 36), tag, fill=(110, 110, 122))
    sheet.save(os.path.join(OUT, "elf_pointers_preview.png"))
    # a copy travels with the pack so the pointers can be seen without a PC that
    # renders .cur / .ani
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(
        os.path.join(PACK, "pointers.png"))
    return sheet.size


def cursor_entries(path):
    """Read back the ICONDIR entries of a .cur file or of the first frame of an
    .ani file. Used by the preview so it can print the real hotspot instead of
    a guess, and by the test suite to prove the bytes we wrote are readable."""
    with open(path, "rb") as fh:
        b = fh.read()
    if b[:4] == b"RIFF":                       # .ani: dig out the first icon chunk
        i = b.find(b"icon")
        ln = struct.unpack("<I", b[i + 4:i + 8])[0]
        b = b[i + 8:i + 8 + ln]
    n = struct.unpack("<H", b[4:6])[0]
    out = []
    for k in range(n):
        w, h, cc, rs, pl, bs, sz, off = struct.unpack("<BBBBHHII", b[6 + 20 * k:22 + 20 * k])
        hx, hy = struct.unpack("<HH", b[22 + 20 * k:26 + 20 * k])
        out.append(dict(w=w or 256, h=h or 256, planes=pl, bits=bs, size=sz,
                        off=off, hx=hx, hy=hy))
    return out


def first_image(path):
    with open(path, "rb") as fh:
        b = fh.read()
    if b[:4] == b"RIFF":
        i = b.find(b"icon")
        ln = struct.unpack("<I", b[i + 4:i + 8])[0]
        b = b[i + 8:i + 8 + ln]
    w, h = b[6] or 256, b[7] or 256
    size, off = struct.unpack("<II", b[14:22])
    px = np.frombuffer(b[off + 40:off + 40 + w * h * 4], np.uint8).reshape(h, w, 4)[::-1]
    return Image.fromarray(np.dstack([px[:, :, 2], px[:, :, 1], px[:, :, 0],
                                      px[:, :, 3]]), "RGBA")


if __name__ == "__main__":
    made = build()
    size = preview()
    for f in made:
        print("   pointers/%-11s %8s bytes" % (f, f"{os.path.getsize(os.path.join(POINTERS, f)):,}"))
    print("preview -> elf_pointers_preview.png", size)
