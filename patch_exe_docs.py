#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Document the single-file build in run.bat and README.txt (Thai + English)."""
import io

done = []


def sub(path, old, new, tag):
    global done
    s = io.open(path, encoding="utf-8").read()
    if s.count(old) != 1:
        raise SystemExit("ANCHOR PROBLEM (%d matches): %s" % (s.count(old), tag))
    io.open(path, "w", encoding="utf-8").write(s.replace(old, new, 1))
    done.append(tag)


R = "ElfBuddy/README.txt"

# run.bat: the exe is the preferred entry point when it is in the folder
sub("ElfBuddy/run.bat",
    '''cd /d "%~dp0"
where py >nul 2>nul''',
    '''cd /d "%~dp0"
if exist ElfBuddy.exe (
    ElfBuddy.exe %*
    exit /b %errorlevel%
)
where py >nul 2>nul''', "run.bat-prefers-exe")

# ------------------------------------------------------------------- Thai
sub(R, """3. ดับเบิลคลิก run.bat
   หรือเปิดหน้าต่าง command แล้วพิมพ์  py ElfBuddy.py""",
    """3. มี 2 way เลือกได้
   3.1 ดับเบิลคลิก **ElfBuddy.exe**  -> ไม่ต้องลง Python ไม่ต้องตั้งค่าอะไร
   3.2 ดับเบิลคลิก run.bat (ต้องใช้ Python 3.8 ขึ้นไป)
       หรือเปิดหน้าต่าง command แล้วพิมพ์  py ElfBuddy.py""", "thai-open-exe")

sub(R, """หน้าต่างน้องเป็น overrideredirect""",
    """แบบไฟล์เดียว .exe (ไม่ต้องลง Python)
ในโฟลเดอร์มี ElfBuddy.exe (~18 MB) อยู่ไฟล์ละตัวเดียวข้างในคือ ตัวโปรแกรม + Python 3.12
+ Tk ที่ย่อเหลือเท่าที่ใช้ ดับเบิลคลิกได้ทันที ไม่ต้องลงอะไรเพิ่ม ไม่ต้องแก้ PATH
    ครั้งแรกที่เปิด มันจะแตกไฟล์ออกมาในโฟลเดอร์เดียวกัน: ElfBuddy.py, poses/,
    animations/, settings.txt, README.txt, manifest.json, runtime/ (Python ที่ฝังมา)
    ถ้าโฟลเดอร์นั้นเขียนไม่ได้ (เช่นวางไว้ใน Program Files) มันจะไปใช้
    %LOCALAPPDATA%\\ElfBuddy แทน และเขียนบอกไว้ใน elfbuddy.log
    ไฟล์ที่ผู้ใช้แก้เอง (settings.txt, โฟลเดอร์ poses/, รูปที่เพิ่มเข้ามา) จะไม่ถูก
    เขียนทับตอนวาง exe ตัวใหม่ทับ มีเฉพาะโฟลเดอร์ runtime/ ที่ถูกแทนที่
    เมื่อมี ElfBuddy.exe อยู่ในโฟลเดอร์ด้วย ปุ่ม Check for update จะนับไฟล์นั้นเป็น
    "โค้ดของโปรแกรม" ด้วย -> วาง exe ใหม่ทับ แล้ว log จะบอกว่าต้อง quit ก่อน
    แล้วค่อยดับเบิลคลิกไฟล์ใหม่
    คำสั่งที่ใช้งานได้:  ElfBuddy.exe (เปิดเฉยๆ), --quit, --check-update, --version,
    --panel, --selftest, --sheet  (อย่างหลังกลุ่มที่เป็นข้อความ ให้รันจากหน้าต่าง
    command เพื่อเห็นคำตอบ เพราะตัว .exe เปิดแบบไม่มีหน้าต่าง console)
    ไฟล์นี้ยังไม่ได้เซ็นลายเซ็นดิจิทัล Windows อาจขึ้น SmartScreen สีน้ำเงินตอนเปิด
    ครั้งแรก -> กด More info แล้ว Run เป็นเรื่องปกติของโปรแกรมที่ build เอง
    อยากเอาออก: กด Quit ที่น้อง แล้วลบทั้งโฟลเดอร์ (ถ้าไปใช้ %LOCALAPPDATA% ด้วย
    ให้ลบโฟลเดอร์ ElfBuddy ในนั้นอีกที่)
    ถ้าไม่ชอบ .exe ก็ใช้ run.bat กับ Python ที่ลงไว้เองได้เหมือนเดิมทุกประการ

หน้าจอน้องเป็น overrideredirect""", "thai-exe-section")

# ---------------------------------------------------------------- English
sub(R, """3. Double-click run.bat, or run  py ElfBuddy.py  from a command window.""",
    """3. Two ways in:
   3.1 Double-click **ElfBuddy.exe** - no Python needed, nothing to set up.
   3.2 Double-click run.bat (needs Python 3.8+), or run  py ElfBuddy.py  in a
       command window.""", "en-open-exe")

sub(R, """The pet window is overrideredirect""",
    """The single-file ElfBuddy.exe (no Python install needed)
ElfBuddy.exe (~18 MB) is one file that carries the program, a trimmed CPython 3.12
and Tk inside it. Double-clicking it needs no install and changes nothing in PATH.
    On the first run it unpacks itself beside the exe: ElfBuddy.py, poses/,
    animations/, settings.txt, README.txt, manifest.json and runtime/ (the bundled
    Python). If that folder is read-only (Program Files, a locked share) it uses
    %LOCALAPPDATA%\\ElfBuddy instead and says so in elfbuddy.log.
    Files you edited yourself - settings.txt, anything in poses/, poses you added -
    are never overwritten when you drop a newer exe on top. Only runtime/ is replaced.
    When ElfBuddy.exe sits next to the program, Check for update counts it as code:
    replace the exe and the log tells you to quit and start the new one.
    Commands: ElfBuddy.exe (just start), --quit, --check-update, --version, --panel,
    --selftest, --sheet. Run the text ones from a command window, because the exe
    starts without a console of its own.
    The exe is unsigned, so SmartScreen will probably show a blue warning the first
    time: choose More info then Run. That is normal for a build made by hand, it is
    not a virus.
    To remove it: Quit the elf and delete the folder (plus %LOCALAPPDATA%\\ElfBuddy if
    the log said it was used). If you would rather not use an exe at all, run.bat with
    your own Python still works exactly as before.

The pet window is overrideredirect""", "en-exe-section")

print("patched:", ", ".join(done))
