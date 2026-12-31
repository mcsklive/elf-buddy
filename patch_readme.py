#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Document the control panel / update log in README.txt (Thai + English).
Anchored so it fails loudly if the text moved."""
import io

P = "ElfBuddy/README.txt"
s = io.open(P, encoding="utf-8").read()
done = []


def sub(old, new, tag):
    global s
    if old not in s:
        raise SystemExit("MISSING ANCHOR: " + tag)
    if s.count(old) != 1:
        raise SystemExit("AMBIGUOUS ANCHOR: " + tag)
    s = s.replace(old, new, 1)
    done.append(tag)


# ---------------------------------------------------------------- Thai keys
sub("""    turned=on           พิงไปทางเมาส์ตอนนั่งพัก
หมายเหตุ:""",
    """    turned=on           พิงไปทางเมาส์ตอนนั่งพัก
    panel=off           เปิดโปรแกรมแล้วให้หน้าต่าง Control panel โผล่มาเลย (on/off)
    watch=on            ตอนรันอยู่ ให้เฝ้าไฟล์ในโฟลเดอร์นี้แล้วรีบโหลดใหม่ (on/off)
    logfile=on          เขียนบันทึกลงไฟล์ elfbuddy.log ด้วย (on/off)
หมายเหตุ:""", "thai-new-keys")

# Thai settings header: restart is no longer always needed
sub("ค่าที่ตั้งไว้ (แก้ใน settings.txt แล้วปิด-เปิดใหม่)",
    "ค่าที่ตั้งไว้ (แก้ใน settings.txt แล้วกด Check for update ในหน้าต่าง Control panel\n"
    "                 ถ้าปิดโปรแกรมอยู่ ก็เปิดใหม่ธรรมดา)", "thai-settings-header")

# ------------------------------------------------------------ Thai section
sub("""คลิกขวาที่น้อง = เมนู (Show all tricks, Pause, Size, Start with Windows, Quit)""",
    """คลิกขวาที่น้อง = เมนู (Control panel, Reload settings & poses, Show all tricks,
Pause, Size, Start with Windows, Quit)

หน้าต่าง Control panel = ปุ่ม Check for update + บันทึก (log)
ปุ่มนี้ไม่ได้โหลดอะไรจากอินเทอร์เน็ต มันดูว่า "ไฟล์ในโฟลเดอร์นี้เปลี่ยนไปจาก
รอบล่าสุดที่ตรวจไว้หรือเปล่า" เพราะโปรแกรมไม่ต่อเน็ตเลย จึงไม่มีเซิร์ฟเวอร์
ให้อัปเดตเอง ถ้าได้ไฟล์ใหม่มาจากเพื่อน ให้ทับไฟล์เก่าในโฟลเดอร์นี้แล้วกดปุ่มนี้

    Check for update / ตรวจอัปเดต   คำนวณ SHA256 ของทุกไฟล์ (ElfBuddy.py, settings.txt,
                                    manifest.json, run.bat, README.txt, poses/*.png,
                                    animations/*.gif) แล้วเทียบกับค่าที่จำไว้รอบก่อน
                                    -> พิมพ์รายการที่ เพิ่ม / หาย / แก้ไข ลงใน log
                                    -> ถ้า settings.txt หรือ poses/ เปลี่ยน โปรแกรม
                                       โหลดค่าใหม่ให้ทันที ไม่ต้องปิด-เปิด (แต่ถ้า
                                       แก้โค้ด ElfBuddy.py เอง ต้องปิดแล้วเปิดใหม่
                                       เพราะโค้ดที่รันอยู่คือโค้ดเก่า)
    Apply / ใช้ค่าใหม่              บังคับอ่าน settings.txt + poses/ อีกรอบ
    Log folder                      เปิดโฟลเดอร์ที่เก็บ elfbuddy.log
    Clear                           ล้าง log ที่แสดงในหน้าต่าง (ไฟล์เดิมไม่ถูกลบ)
    Quit ElfBuddy                   ปิดโปรแกรม

ระหว่างรันอยู่ (watch=on) ทุก ๆ 3 วินาทีโปรแกรมจะเช็กขนาด + เวลาแก้ไฟล์
แบบถูก ๆ ถ้ามีอะไรขยับจึงค่อยคำนวณ SHA256 เทจริง แล้วโหลดค่าใหม่เอง
บันทึกที่ได้:
    elfbuddy.log          บรรทัดมีเวลาขึ้นต้น เช่น
                          2026-12-31 13:11:28  WATCH: settings.txt changed on disk
                          ไฟล์นี้จะถูกตัดให้เหลือ 120 KB ล่าสุดอัตโนมัติ
    elfbuddy_state.json   ค่าที่ใช้เทียบรอบต่อไป (SHA256 ของทุกไฟล์ + เวลา)
                          ลบทิ้งได้ = เริ่มนับฐานใหม่
ตรวจจาก command line ก็ได้:  py ElfBuddy.py --check-update
วางรูปใหม่ใน poses/ ได้เลย โปรแกรมจะเห็นและเขียน log บอกว่า "ยังไม่ได้ผูกกับ
ท่าไหน" -- ถ้าอยากให้เล่นท่าจริงต้องเพิ่มชื่อลงในตาราง Pose files ด้านล่าง
(หรือส่งไฟล์มาให้เราเพิ่มให้) แล้วกด Reload settings & poses
ไฟล์สองไฟล์นี้ (elfbuddy.log, elfbuddy_state.json) เกิดขึ้นตอนใช้งาน ไม่ต้อง
เอาไปแจกต่อ ถ้าแตก zip ใหม่แล้วมันไม่มีก็ปกติ""", "thai-panel-section")

# ------------------------------------------------------------------ English
sub("""Settings (edit settings.txt, then restart)""",
    """Settings (edit settings.txt, then press Check for update in the Control panel
           if the program is running; otherwise just start it again)""",
    "en-settings-header")

sub("""    turned=on           lean toward the pointer while resting""",
    """    turned=on           lean toward the pointer when idle
    panel=off           show the Control panel window as soon as the program starts
    watch=on            while running, notice edits in this folder and reload them
    logfile=on          also write the activity log to elfbuddy.log""", "en-new-keys")

sub("""Right-click him for the menu (Show all tricks, Pause, Size, Start with Windows, Quit).""",
    """Right-click the elf for the menu (Control panel, Reload settings & poses,
Show all tricks, Pause, Size, Start with Windows, Quit)

The Control panel: Check for update + a log you can read
This button does not download anything. It answers one question: "has a file in
this folder changed since the last check?" The program has no network code, so
there is no server to update from - you copy new files over the old ones, then
press the button.

    Check for update     compares a SHA256 of ElfBuddy.py, settings.txt, manifest.json,
                         run.bat, README.txt, poses/*.png and animations/*.gif with the
                         baseline saved in elfbuddy_state.json, then writes
                         "added / removed / modified" lines into the log and reloads
                         settings.txt and poses/ straight away (no restart). If
                         ElfBuddy.py itself changed you still have to close and run
                         run.bat again, because the old code is what is running.
    Apply                re-read settings.txt and poses/ now.
    Log folder           open the folder holding elfbuddy.log.
    Clear                empty the log view (the file keeps its history).
    Quit ElfBuddy        close the program.

While running, every 3 seconds (watch=on) it does a cheap size + mtime pass and
only hashes for real when something moved, then applies the new settings and
poses by itself. The files it writes:
    elfbuddy.log         timestamped lines, trimmed to the newest 120 KB
    elfbuddy_state.json  the baseline it compares against - delete it to start fresh
Command line too:        py ElfBuddy.py --check-update
Drop a new image into poses/ and the log will say it is "not wired to any state
yet"; to actually use it, add the name to POSE_FILES in ElfBuddy.py (or send it
to us) and choose Reload settings & poses.
Neither file belongs in a zip you hand to someone else - a fresh copy has none.""",
    "en-panel-section")

io.open(P, "w", encoding="utf-8").write(s)
print("patched:", ", ".join(done))
