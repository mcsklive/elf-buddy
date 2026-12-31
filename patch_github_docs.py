#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Docs + settings + manifest wording for the GitHub update check (1.4.0).

Everything the code now does has to be said here, and everything said here has to
be true of the code -- including the part that used to claim "there is no network
code at all", which stops being true in this release.
"""
import io
import json
import sys

done = []


def sub(path, old, new, tag, count=1):
    s = io.open(path, encoding="utf-8").read()
    if s.count(old) != count:
        sys.exit("anchor for %s matched %d times in %s, expected %d"
                 % (tag, s.count(old), path, count))
    io.open(path, "w", encoding="utf-8").write(s.replace(old, new, 1))
    done.append(tag)


R = "ElfBuddy/README.txt"
SET = "ElfBuddy/settings.txt"
MAN = "ElfBuddy/manifest.json"
LCH = "exe/launcher.go"
TST = "exe/test_launcher.sh"

# ------------------------------------------------------------------ launcher
sub(LCH,
    '\t"--check-update": true,\n',
    '\t"--check-update": true,\n\t"--check-github": true,\n\t"--open-github":  true,\n',
    "launcher-console-args")

# -------------------------------------------------------------------- settings
sub(SET,
    "# also append the log to elfbuddy.log next to the program (on/off)\nlogfile=on\n",
    "# also append the log to elfbuddy.log next to the program (on/off)\nlogfile=on\n"
    "# --- update check against the GitHub repository (the only thing that goes online) ---\n"
    "# updaterepo = owner/name (or paste the whole https://github.com/owner/name link)\n"
    "updaterepo=\n"
    "# updatecheck = startup (ask once when the program opens, at most every 6 h)\n"
    "#             | panel (only when you press the button) | off (never ask, no requests at all)\n"
    "updatecheck=startup\n"
    "# updatetoken = leave empty for a public repo. Only needed for a private one; it is stored\n"
    "#               in this file in plain text, so a private repo is not a good place for a machine\n"
    "#               you share with other people.\n"
    "updatetoken=\n",
    "settings-github-keys")

# ------------------------------------------------------------------ Thai docs
sub(R,
    "ตรวจจาก command line ก็ได้:  py ElfBuddy.py --check-update\n",
    "ตรวจจาก command line ก็ได้:  py ElfBuddy.py --check-update\n"
    "\n"
    "Check GitHub = ถาม repo ว่าเวอร์ชันใหม่กว่าที่เราใช้อยู่หรือยัง (ของใหม่)\n"
    "ไฟล์ทุกอย่างของแพ็กนี้ถูกเก็บไว้บน GitHub เมื่อกดปุ่มนี้ (หรือเมื่อเปิดโปรแกรม ตามค่า\n"
    "updatecheck ใน settings.txt) โปรแกรมจะขอ manifest.json จาก repo แค่ไฟล์เดียว แล้วเทียบกับ\n"
    "เวอร์ชันที่รันอยู่:\n"
    "    เวอร์ชันใน repo ใหม่กว่า -> เด้งหน้าต่างเตือน (Windows ใช้ MessageBox อยู่บนสุด กด Yes\n"
    "                           เพื่อเปิดหน้าดาวน์โหลดของ repo, กด No แล้วใช้เวอร์ชันเดิมต่อได้)\n"
    "                           และเขียนไว้ใน elfbuddy.log ขึ้นต้นด้วย UPDATE AVAILABLE:\n"
    "    เท่ากัน / เก่ากว่า      -> บอกแค่ว่า \"this is the latest version\" ไม่เด้งกวน\n"
    "    เข้าไม่ได้                 -> log บอกว่าอ่านไม่เจอ (HTTP/ timeout) แล้วจบ ไม่ค้าง ไม่เด้ง\n"
    "ค่าที่ปรับได้ (settings.txt):\n"
    "    updaterepo=owner/name     หรือวางลิงก์ https://github.com/... ทั้งเส้นก็ได้\n"
    "    updatecheck=startup       ถามครั้งเดียวตอนเปิดโปรแกรม และห่างกันอย่างน้อย 6 ชั่วโมง\n"
    "    updatecheck=panel         ถามเมื่อกดปุ่มเท่านั้น\n"
    "    updatecheck=off           ไม่ต่อเน็ตเลย (ปลอดภัยสุดสำหรับเครื่องที่มีคนใช้ร่วม)\n"
    "    updatetoken=              เว้นว่างได้ถ้า repo เป็น public\n"
    "สิ่งที่ส่งออกไปข้างนอก: HTTPS GET หา github.com/raw.githubusercontent.com เท่านั้น หัวข้อ\n"
    "User-Agent: ElfBuddy-update-check/1 ไม่ส่งข้อมูลผู้ใช้ เครื่องตั้ง ค่าที่ตั้ง หรือรายชื่อบันทึกใดๆ\n"
    "ออกนอกเครื่อง และ **ไม่ดาวน์โหลดไฟล์มาวาง** ทุกอย่างยังต้อง copy เองเหมือนเดิม\n"
    "ไฟล์ที่ถูกเขียนเพิ่ม: elfbuddy_github.json (ถามล่าสุดเมื่อไหร่ repo ไหน เวอร์ชันอะไร โดนเตือน\n"
    "เวอร์ชันไหนไปแล้ว) ลบทิ้งได้ = ถามใหม่ทันที\n"
    "ตรวจจาก command line:  py ElfBuddy.py --check-github  (+ --notify เพื่อยกหน้าต่างเตือนขึ้นมา,\n"
    "                                             --open-github เพื่อเปิดหน้า repo)\n",
    "thai-github-section")

sub(R,
    "ความเป็นส่วนตัว\n"
    "โปรแกรมดูแค่ตำแหน่งเมาส์ การกดปุ่ม และหน้าจอตลอดเวลาเต็มจอหรือเปล่า\n"
    "ไม่อ่านแป้นพิมพ์ ไม่ต่ออินเทอร์เน็ต ไม่ส่งข้อมูลไปไหน\n"
    "ค่าที่ตั้งไว้เก็บใน settings.txt ข้างตัวโปรแกรมเท่านั้น\n",
    "ความเป็นส่วนตัว\n"
    "โปรแกรมดูแค่ตำแหน่งเมาส์ การกดปุ่ม และหน้าจอตลอดเวลาเต็มจอหรือเปล่า ไม่อ่านแป้นพิมพ์\n"
    "ค่าที่ตั้งไว้เก็บใน settings.txt ข้างตัวโปรแกรมเท่านั้น\n"
    "เรื่องเน็ต: มีอยู่จุดเดียวคือ Check GitHub (หัวข้อข้างบน) ซึ่ง GET หา github.com เพื่อถาม\n"
    "เลขเวอร์ชันเท่านั้น ปิดได้ด้วย updatecheck=off แล้วโปรแกรมจะไม่เปิดการเชื่อมต่ออีกเลย\n"
    "ไม่มีเซิร์ฟเวอร์ของเรา ไม่มีการส่งข้อมูลผู้ใช้ และการอัปเดตยังเป็นการ copy ไฟล์ทับเอง\n",
    "thai-privacy")

# ------------------------------------------------------------------ English docs
sub(R,
    "Neither file belongs in a zip you hand to someone else - a fresh copy has none.\n",
    "Neither file belongs in a zip you hand to someone else - a fresh copy has none.\n"
    "elfbuddy_github.json is the same kind of file: it only says when the GitHub check last\n"
    "ran. Delete it and the next start asks again immediately.\n"
    "\n"
    "Check GitHub: is the repository newer than what I am running?\n"
    "Every file of this pack lives in a GitHub repository, and the Control panel has a second\n"
    "button - \"Check GitHub / ตรวจจาก GitHub\" - plus the same item in the right-click menu.\n"
    "It reads one small file (manifest.json) from the repository and compares its version with\n"
    "the running one:\n"
    "    repository is newer  you are told. On Windows that is a topmost MessageBox: Yes opens\n"
    "                         the release/download page of the repository in your browser, No\n"
    "                         does nothing and this version keeps working. The same text is\n"
    "                         written to the log as \"UPDATE AVAILABLE: ...\", so it is never only\n"
    "                         a popup you can miss.\n"
    "    same or older        the log says \"this is the latest version\" - no popup, no nagging.\n"
    "    unreachable          the log says the address could not be read (HTTP code or timeout)\n"
    "                         and nothing else happens. A dead network cannot freeze the buddy.\n"
    "settings.txt controls it:\n"
    "    updaterepo=owner/name       or paste the whole https://github.com/owner/name link\n"
    "    updatecheck=startup         ask once when the program opens, then at most every 6 h\n"
    "    updatecheck=panel           only when you press the button\n"
    "    updatecheck=off             no request, ever - this switches the one network feature off\n"
    "    updatetoken=                leave empty for a public repository\n"
    "What leaves the machine: one HTTPS GET to github.com / raw.githubusercontent.com with the\n"
    "header User-Agent: ElfBuddy-update-check/1. No user name, no machine name, no settings,\n"
    "no file list, no statistics, and no other address is ever contacted. It never downloads a\n"
    "file: updating is still you copying new files over the old ones and pressing Check for update.\n"
    "The check is remembered in elfbuddy_github.json (when, which repo, which version, and which\n"
    "version you have already been told about, so one release is announced only once).\n"
    "Command line:  py ElfBuddy.py --check-github   (--notify raises the popup too,\n"
    "                  --open-github opens the repository page)\n",
    "english-github-section")

sub(R,
    "Privacy\n"
    "The program only looks at the pointer position, mouse buttons and full-screen state.\n"
    "It does not read the keyboard, does not use the internet, and sends nothing anywhere.\n"
    "Settings live only in settings.txt next to the program.\n",
    "Privacy\n"
    "The program only looks at the pointer position, mouse buttons and full-screen state. It\n"
    "does not read the keyboard, and settings live only in settings.txt next to the program.\n"
    "About the network: there is exactly one feature that uses it - Check GitHub above - and it\n"
    "is a single GET asking for a version number. Set updatecheck=off and the program opens no\n"
    "connection at all. There is no server of ours, nothing is collected, and no update is ever\n"
    "downloaded onto your machine by itself.\n",
    "english-privacy")

# ------------------------------------------------------------------- manifest
m = json.load(io.open(MAN, encoding="utf-8"))
m["version"] = "1.4.0"
uc = m["update_check"]
uc["network"] = ("disk check: none. The separate \"Check GitHub\" button makes ONE HTTPS GET to "
                 "github.com / raw.githubusercontent.com for manifest.json (and, only if that is "
                 "unusable, for the latest release tag). It downloads no file, and "
                 "updatecheck=off disables every request.")
uc["new_settings_keys"] = {"panel": "off", "watch": "on", "logfile": "on",
                           "updaterepo": "", "updatecheck": "startup", "updatetoken": ""}
uc["github"] = {
    "button": "Control panel > Check GitHub / ตรวจจาก GitHub (also right-click menu, also --check-github)",
    "question_it_asks": "what version does the repository's manifest.json declare?",
    "compares": "version_tuple(installed) vs version_tuple(remote), padded so 1.4 == 1.4.0",
    "fallback": "no readable manifest -> GET /releases/latest and use its tag_name",
    "when_newer": "log line \"UPDATE AVAILABLE: ...\" always; on Windows also a topmost "
                  "MessageBoxW (Yes = open the release page in the browser, No = nothing); "
                  "without a window the same text is printed",
    "never": "downloads a file, runs a downloaded file, sends settings/paths/user data, or "
             "contacts any host but api.github.com / raw.githubusercontent.com / github.com",
    "throttle": "6 h between automatic checks (5 min after a failure); the button and --check-github force it",
    "repeated": "one release number is announced once, remembered in elfbuddy_github.json",
    "settings": {"updaterepo": "owner/name or a full repo URL",
                 "updatecheck": "startup | panel | off",
                 "updatetoken": "only for a private repository, stored in plain text"},
    "headers_sent": {"User-Agent": "ElfBuddy-update-check/1", "Accept": "application/vnd.github+json"},
    "tested_by": "github_probe.py (a local HTTP server plays the repository: newer, equal, older, "
                 "not json, missing, tag fallback, throttled, repeated, unreachable, unset) and a "
                 "live call to api.github.com",
}
m["release_notes"] = {
    "1.4.0": "GitHub update check: the app asks the repository whether a newer version exists "
             "and tells the user. Nothing is downloaded; updatecheck=off turns it off.",
    "1.3.0": "mouse sway -> nuzzle, hard shake -> dizzy, hold still -> gift became real triggers; "
             "fixed a bob that walked the buddy out of his own frame; README/manifest rewritten to "
             "match what the code actually does.",
}
io.open(MAN, "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
done.append("manifest-github")

# the exe block of the manifest was built for 1.3.0: mark it stale for the next build
b = json.load(io.open(MAN, encoding="utf-8"))
print("patched:", ", ".join(done))
print("manifest version:", b["version"])
