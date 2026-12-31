#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Make README.txt and manifest.json say what the code actually does, now that
nuzzle / dizzy / gift have real triggers and run really does bob faster."""
import io
import json

R = "ElfBuddy/README.txt"
done = []


def sub(path, old, new, tag):
    global done
    s = io.open(path, encoding="utf-8").read()
    if s.count(old) != 1:
        raise SystemExit("ANCHOR PROBLEM (%d matches): %s" % (s.count(old), tag))
    io.open(path, "w", encoding="utf-8").write(s.replace(old, new, 1))
    done.append(tag)


# ------------------------------------------------------------------- Thai
sub(R, """ลองเล่น (ทริกเกอร์ชุดเดียวกับ CursorBuddy)
    เลื่อนเมาส์              เดินตาม
    เลื่อนเร็วๆ              วิ่งตาม
    คลิกซ้าย/ขวา/กลาง        ชูนิ้วโป้งให้
    ดับเบิลคลิก             กระโดดดีใจ
    กดค้างแล้วลาก            น้องเอาสองมือดันไปข้างหน้า ขาหลังถีบ
    หมุนล้อเมาส์             ม้วนตัว หัวทิ่มขึ้นข้างบน
    ส่ายเมาส์เบาๆ            น้องเขย่งเอียงแก้มมาถูเมาส์ (อ้อน)
    เขย่าเมาส์แรงๆ           มึน หัวเอียง หมวกย้อย มีดาวหมุนรอบหัว
    ปล่อยไว้เฉยๆ              นั่งจิบโกโก้ -> นอนลง -> ขดตัวหลับ มี Zzz
    (ครบทุกทริกเกอร์ของ CursorBuddy แล้ว 13 ท่า 12 ไฟล์ รูปเดินใช้ร่วมกันตอนวิ่ง)""",
    """ลองเล่น (13 ท่า ต่อทริกเกอร์ครบทุกท่าในโค้ดจริง ตัวเลขเกณฑ์อ่านจาก step() ที่ตรวจทุก 30 ms)
    เลื่อนเมาส์              เดินตาม  (ระยะต่อครั้ง > 3 px)
    เลื่อนเร็วๆ              วิ่งตาม  (> 26 px ต่อครั้ง ~ 870 px/วินาที)
                           ใช้รูปเดินร่วมกัน แต่โยกตัวถี่ขึ้น (ทุก 5 จังหวะ
                           แทน 8 จังหวะ)
    คลิกซ้าย/ขวา/กลาง        ชูนิ้วโป้งให้ (กดที่ไหนบนจอก็รู้)
    ดับเบิลคลิก             กระโดดดีใจ (คลิกที่ 2 ภายใน ~0.36 วินาที)
    กดค้างแล้วลาก            น้องเอาสองมือดันไปข้างหน้า ขาหลังถีบ
    กดค้างแล้วไม่ขยับ ~1.2 วิ  ยื่นของขวัญให้ (กันกดรัว 6 วินาที/ครั้ง)
    หมุนล้อเมาส์**ที่ตัวน้อง**  ม้วนตัว หัวทิ่มขึ้นข้างบน
    ส่ายเมาส์ไปมา            น้องเขย่งเอียงแก้มมาถูเมาส์ (อ้อน)
                           กลับทิศ >= 3 ครั้งใน 0.9 วินาที แต่ละขาต้อง >= 12 px
    เขย่าเมาส์แรงๆ           มึน หัวเอียง หมวกย้อย มีดาวหมุนรอบหัว
                           กลับทิศ >= 5 ครั้งใน 0.9 วินาที (หรือ >= 3 ครั้ง
                           แต่ระยะรวม >= 260 px)
    ปล่อยไว้เฉยๆ              เมาส์หยุด = นั่งจิบโกโก้ทันที -> ยังนั่งเกิน
                           sleepafter/3 (ค่าเดิม 30 วินาที) -> เกิน sleepafter
                           (90 วินาที) จะโบกมือปลุกตัวเอง 1 ที แล้วนอน -> ขดตัวหลับ
                           มี Zzz
    หมายเหตุ 1: การเลื่อนเมาส์ทางยาวๆ แบบใช้งานปกติ **ไม่ทำให้น้องมึน** เพราะ
    ท่าส่าย/เขย่าต้องมีการกลับทิศจริง (มี cooldown 1.2-1.6 วินาทีต่อครั้ง)
    หมายเหตุ 2: ท่าที่ต้องรู้ว่า "ปุ่มเมาส์กำลังกดอยู่" (cheer, push, gift, jump
    แบบ double ของทั้งหน้าจอ) ใช้ user32 GetAsyncKeyState = **ใช้ได้เฉพาะ Windows**
    บน Linux/macOS จะเห็น roll (ล้อเมาส์) nuzzle dizzy และ jump ตอนดับเบิลคลิก
    ที่ตัวน้องเท่านั้น
    (13 ท่า 12 ไฟล์ รูปเดินใช้ร่วมกันตอนวิ่ง)""", "thai-triggers")

# ---------------------------------------------------------------- English
sub(R, """Things to try (identical trigger list to CursorBuddy)
    move the mouse         he walks after it
    move fast              he runs after it
    click                  thumbs up
    double-click           happy jump
    hold and drag          he shoves forward, back leg braced
    mouse wheel            he rolls over, head tucking under
    gentle wiggle          he tiptoes and rubs his cheek on the pointer
    hard shake             dizzy: head lolling, hat drooping, stars orbiting
    leave it alone         sits with cocoa, lies down, then curls up asleep (Zzz)
    (every CursorBuddy trigger now has its own pose: 13 states, 12 files;
     only "run" shares the walking art and changes the bob rate)""",
    """Things to try - 13 states, every one of them really triggered. The pointer is
polled every 30 ms, and the numbers below are the ones in step().
    move the mouse         he walks after it      (more than 3 px per poll)
    move fast              he runs after it       (more than 26 px per poll, about
                           870 px/s) - same art as walking, but the bob comes every
                           5 ticks instead of every 8, so a run looks like a run
    click                  thumbs up (a press anywhere on the desktop counts)
    double-click           happy jump (second click within about 0.36 s)
    hold and drag          he shoves forward, back leg braced
    hold without moving    he offers the gift, after about 1.2 s, at most once
                           every 6 s
    mouse wheel **on him** he rolls over, head tucking under
    wiggle the pointer     nuzzle: he tiptoes and rubs his cheek on it
                           (3+ direction reversals inside 0.9 s, each leg 12 px or
                           more)
    shake the pointer      dizzy: head lolling, hat drooping, stars orbiting
                           (5+ reversals in 0.9 s, or 3+ with 260 px of travel)
    leave it alone         he sits with cocoa the moment the pointer stops, still
                           sitting past sleepafter/3 (30 s by default), then past
                           sleepafter (90 s) he waves himself awake once, lies down
                           and curls up asleep with Zzz
    Note 1: a long straight sweep - ordinary work - never counts as a shake,
    because a reversal only registers after the pointer actually turns around.
    Each sway trick also has a 1.2-1.6 s cooldown, so one shake is not played ten
    times.
    Note 2: knowing that a button is held down uses user32 GetAsyncKeyState, so
    cheer, push, gift and the desktop-wide double-click are **Windows only**. On
    Linux/macOS you still get roll, nuzzle, dizzy and jump (double-click on him).""",
    "en-triggers")

# ------------------------------------------------------------- manifest.json
p = "ElfBuddy/manifest.json"
d = json.load(io.open(p, encoding="utf-8"))
d["poses"]["run"]["status"] = ("reused: the same walking art; step() only changes "
                               "the bob rate (5 ticks instead of 8)")
d["poses"]["run"]["trigger"] = ("mouse moving faster than 26 px per 30 ms poll "
                                "(about 870 px/s)")
d["poses"]["nuzzle"]["trigger"] = ("pointer reversed direction 3 or more times "
                                   "within 0.9 s, each leg at least 12 px")
d["poses"]["dizzy"]["trigger"] = ("pointer reversed direction 5 or more times "
                                  "within 0.9 s, or 3+ times with 260 px of travel")
d["poses"]["gift"]["trigger"] = ("a mouse button held without moving for about "
                                 "1.2 s (Windows only, max once every 6 s)")
d["poses"]["cheer"]["trigger"] = ("a click anywhere on the desktop (Windows only: "
                                  "GetAsyncKeyState)")
d["poses"]["push"]["trigger"] = ("button held while the pointer moves (Windows only)")
d["poses"]["roll"]["trigger"] = "mouse wheel over the sprite"
d["poses"]["hello"]["trigger"] = "boot, and the wake-up call-out before he lies down"
d["trigger_vocabulary_source"] = ("user32 GetAsyncKeyState polling + full-screen query, "
                                  "as in CursorBuddy; sway tricks come from the pointer "
                                  "position alone and work on any OS")
d["detection"] = {
    "poll_ms": 30,
    "walk": "more than 3 px moved since the last poll",
    "run": "more than 26 px moved since the last poll",
    "sit": "pointer stopped (2 px or less), and it is also the default when idle",
    "lie_and_sleep": "idle past sleepafter; the first time he plays wake (hello) first",
    "nuzzle": "Jiggle: 3 reversals in 0.9 s",
    "dizzy": "Jiggle: 5 reversals in 0.9 s, or 3 with 260 px of travel",
    "gift": "button down, movement 2 px or less, for 1.2 s",
    "cooldown": "sway tricks 1.2-1.6 s, gift once every 6 s",
    "log_lines": 'each firing writes one line, e.g. "TRICK: dizzy -- you shook the pointer hard"',
    "tested_by": "tests_elfbuddy.py (unit) and live_sway_probe.py (real xdotool pointer)"
}
io.open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
done.append("manifest triggers")

print("patched:", ", ".join(done))
