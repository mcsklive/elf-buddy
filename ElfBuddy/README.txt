Elf Buddy
น้องเอลฟ์วิ่งตามเมาส์บนจอ ใช้ท่าทางจากไฟล์รูป ไม่ลากเส้นเอง
A little elf that runs after your mouse, built from pose images instead of drawn shapes

แพ็กนี้จัดโฟลเดอร์ตามแบบของ CursorBuddy (ดู README ของเขาคู่กันไปด้วย)
ภาษาไทยอยู่ด้านบน ส่วนภาษาอังกฤษอยู่ด้านล่าง

==================================================
ภาษาไทย
==================================================

การจัดไฟล์ (เหมือน CursorBuddy ทุกช่อง เว้นช่องที่เป็น .exe)
    ElfBuddy/
        run.bat          ดับเบิลคลิกเพื่อเปิด  (แทน CursorBuddy.exe)
        ElfBuddy.py      ตัวโปรแกรม
        settings.txt     ค่าที่ตั้งไว้ รูปแบบ key=value เหมือนของ CursorBuddy
        poses/           รูปท่าทางของน้อง ไฟล์ละท่า โปร่งใส (สูง 430 px ทุกไฟล์)
                         1.4.1 แก้รูปสองท่า: dizzy มีหมวกเอลฟ์ใบที่สองโผล่มาข้างหัว และที่ lie
                         มีทั้งหมวกที่วางอยู่บนพื้นกับแขนเกินมาอีกหนึ่งข้าง
                         (ปลอกแขนสีเขียวที่ปลายม้วนกลม ไม่มีถุงมือ และไม่ถืออะไร
                         ทั้งที่มือจริงทั้งสองข้างของเขากอดอยู่ข้างหน้าแล้ว) ตัดออกทั้งหมด
                         ตามขอบ die-cut ของมัน ไม่มีการวาดทับ พิกเซลนอกเขตตัดเหมือนเดิมทุกตัว
                         หน้าของน้องจึงเหมือนเดิม 100% และการวางภาพในกรอบยังเหมือนท่าอื่น (เว้น
                         8 px รอบขอบ)
        sheet.png        ตารางท่าทางทั้งหมด 1 แผ่น (เท่ากับ --sheet ของ CursorBuddy)
        pointers.png     ตารางรูปเมาส์ทั้ง 4 แบบ (ดูก่อนตั้งจริง)
        manifest.json    ตารางเทียบว่าท่าไหนผูกกับทริกเกอร์ไหน
        animations/      คลิป GIF เดินวน + กระโดด พื้นหลังโปร่งใส
        pointers/        รูปเมาส์ Windows ของน้อง + ไฟล์ตั้ง/ถอน

วิธีเปิด
1. คลิกขวาที่ไฟล์ zip แล้วเลือก Extract All (แตกไฟล์ก่อน อย่าเปิดจากใน zip)
2. ต้องมี Python 3.8 ขึ้นไป (โหลดฟรีที่ python.org) ตอนติดตั้งติ๊ก "Add python.exe to PATH"
3. มี 2 way เลือกได้
   3.1 ดับเบิลคลิก **ElfBuddy.exe**  -> ไม่ต้องลง Python ไม่ต้องตั้งค่าอะไร
   3.2 ดับเบิลคลิก run.bat (ต้องใช้ Python 3.8 ขึ้นไป)
       หรือเปิดหน้าต่าง command แล้วพิมพ์  py ElfBuddy.py
4. โปรแกรมไม่ต่ออินเทอร์เน็ตเลย (ตรวจแล้ว: ไม่มีโค้ด socket / urllib / http ในไฟล์)
   จึงไม่ควรมีหน้าต่าง Firewall เด้ง ถ้ามีเด้งมาให้กด Cancel ได้ ไม่กระทบการทำงาน
   ถ้า Windows SmartScreen เด้งตอนดับเบิลคลิก run.bat ให้กด More info แล้ว Run

ค่าที่ตั้งไว้ (แก้ใน settings.txt แล้วกด Check for update ในหน้าต่าง Control panel
                 ถ้าปิดโปรแกรมอยู่ ก็เปิดใหม่ธรรมดา)
    colour=elf          ตัวละคร ในแพ็กนี้มีน้องเอลฟ์ตัวเดียว
    size=medium         ขนาดน้อง: tiny / xsmall / small / medium / large
                        (สูง 71 / 107 / 143 / 215 / 430 px) หรือพิมพ์ตัวเลข
                        ขั้นย่อเอง 1-8 เช่น size=5 = 86 px, size=8 = 53 px
                        ปรับจากเมนูคลิกขวา > Size ได้เลย ไม่ต้องปิดโปรแกรม
                        (ใช้ขั้นจำนวนเต็มเพราะ Tk ย่อรูปแบบเลือกพิกเซล ไม่ใช่เฉลี่ย
                        สี ถ้าเฉลี่ย ขอบจะกลับมาเป็นสีชมพูเหมือนที่เคยเจอ)
    sound=off           ยังไม่มีเสียงในแพ็กนี้ เปิดไว้ก็ไม่มีเสียง
    sleepafter=90         ปล่อยไว้กี่วินาทีน้องจะนั่ง แล้วค่อยหลับ (ขั้นต่ำ 10)
    hidefullscreen=on   ซ่อนตอนเกมหรือหนังเต็มจอ (ได้ผลบน Windows เท่านั้น)
    rotate=on           หันหน้าตามทิศที่เมาส์เคลื่อน
    turned=on           พิงไปทางเมาส์ตอนนั่งพัก
    panel=off           เปิดโปรแกรมแล้วให้หน้าต่าง Control panel โผล่มาเลย (on/off)
    watch=on            ตอนรันอยู่ ให้เฝ้าไฟล์ในโฟลเดอร์นี้แล้วรีบโหลดใหม่ (on/off)
    logfile=on          เขียนบันทึกลงไฟล์ elfbuddy.log ด้วย (on/off)
หมายเหตุ: settings.txt ถูกเขียนทับทั้งไฟล์ทุกครั้งที่เปลี่ยนค่าจากเมนู คอมเมนต์
   # ในไฟล์จะหาย แต่ค่ายังอยู่ครบ -- เอกสารตัวเต็มอยู่ในไฟล์นี้
คีย์ของ CursorBuddy ที่ไม่ได้ใส่มา เพราะตัวโปรแกรมไม่มีฟีเจอร์นั้น:
cast=, everyminutes=, everyhours= (เลือกหลายตัวสลับกัน) และ yarnpointer=

ลองเล่น (13 ท่า ต่อทริกเกอร์ครบทุกท่าในโค้ดจริง ตัวเลขเกณฑ์อ่านจาก step() ที่ตรวจทุก 30 ms)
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
    (13 ท่า 12 ไฟล์ รูปเดินใช้ร่วมกันตอนวิ่ง)
คลิกขวาที่น้อง = เมนู (Control panel, Reload settings & poses, Show all tricks,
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
    elfbuddy_github.json  จำว่าถาม GitHub ล่าสุดเมื่อไหร่ repo ไหน เวอร์ชันอะไร
                          ลบทิ้งได้ = ถามใหม่ทันที
ตรวจจาก command line ก็ได้:  py ElfBuddy.py --check-update

Check GitHub = ถาม repo ว่าเวอร์ชันใหม่กว่าที่เราใช้อยู่หรือยัง (ของใหม่)
ไฟล์ทุกอย่างของแพ็กนี้ถูกเก็บไว้บน GitHub เมื่อกดปุ่มนี้ (หรือเมื่อเปิดโปรแกรม ตามค่า
updatecheck ใน settings.txt) โปรแกรมจะขอ manifest.json จาก repo แค่ไฟล์เดียว แล้วเทียบกับ
เวอร์ชันที่รันอยู่:
    เวอร์ชันใน repo ใหม่กว่า -> เด้งหน้าต่างเตือน (Windows ใช้ MessageBox อยู่บนสุด กด Yes
                           เพื่อเปิดหน้าดาวน์โหลดของ repo, กด No แล้วใช้เวอร์ชันเดิมต่อได้)
                           และเขียนไว้ใน elfbuddy.log ขึ้นต้นด้วย UPDATE AVAILABLE:
    เท่ากัน / เก่ากว่า      -> บอกแค่ว่า "this is the latest version" ไม่เด้งกวน
    เข้าไม่ได้                 -> log บอกเหตุผล (HTTP / timeout) แล้วจบ ไม่ค้าง ไม่เด้ง
                                 ถ้าขึ้น "GitHub is rate limiting" = เครือข่ายนั้นถาม api.github.com
                                 เกินโควตาของ IP (60 ครั้ง/ชม.) ไม่ใช่ความผิดของโปรแกรม
                                 รอราวหนึ่งชม.แล้วกดปุ่มใหม่
ค่าที่ปรับได้ (settings.txt):
    updaterepo=mcsklive/elf-buddy  แพ็กนี้ตั้งไว้แล้ว โปรแกรมอ่าน ElfBuddy/manifest.json
                                   ถ้า fork ของคุณวางโปรแกรมไว้ที่รากของ repo มันจะลอง
                                   manifest.json กับ app/manifest.json ให้เอง
                                   (หรือวางลิงก์ https://github.com/... ทั้งเส้นก็ได้)
    updatecheck=startup       ถามครั้งเดียวตอนเปิดโปรแกรม และห่างกันอย่างน้อย 6 ชั่วโมง
    updatecheck=panel         ถามเมื่อกดปุ่มเท่านั้น
    updatecheck=off           ไม่ต่อเน็ตเลย (ปลอดภัยสุดสำหรับเครื่องที่มีคนใช้ร่วม)
    updatetoken=              เว้นว่างได้ถ้า repo เป็น public
    updateref=main                branch หรือ tag ที่โปรแกรมจะเข้าไปอ่าน (ค่าเริ่มต้น main)
สิ่งที่ส่งออกไปข้างนอก: HTTPS GET หา github.com/raw.githubusercontent.com เท่านั้น หัวข้อ
User-Agent: ElfBuddy-update-check/1 ไม่ส่งข้อมูลผู้ใช้ เครื่องตั้ง ค่าที่ตั้ง หรือรายชื่อบันทึกใดๆ
ออกนอกเครื่อง และ **ไม่ดาวน์โหลดไฟล์มาวาง** ทุกอย่างยังต้อง copy เองเหมือนเดิม
ไฟล์ที่ถูกเขียนเพิ่ม: elfbuddy_github.json (ถามล่าสุดเมื่อไหร่ repo ไหน เวอร์ชันอะไร โดนเตือน
เวอร์ชันไหนไปแล้ว) ลบทิ้งได้ = ถามใหม่ทันที
ตรวจจาก command line:  py ElfBuddy.py --check-github  (+ --notify เพื่อยกหน้าต่างเตือนขึ้นมา,
                                             --open-github เพื่อเปิดหน้า repo)
วางรูปใหม่ใน poses/ ได้เลย โปรแกรมจะเห็นและเขียน log บอกว่า "ยังไม่ได้ผูกกับ
ท่าไหน" -- ถ้าอยากให้เขาเล่นท่านั้นจริง ต้องแก้ท่อน POSE_FILES ใน ElfBuddy.py
(ดูหัวข้อ "ถ้าอยากเพิ่มท่า" ด้านล่าง) แล้วปิด-เปิดโปรแกรมใหม่ หรือส่งไฟล์
มาให้เราเพิ่มให้
ไฟล์สองไฟล์นี้ (elfbuddy.log, elfbuddy_state.json) เกิดขึ้นตอนใช้งาน ไม่ต้อง
เอาไปแจกต่อ ถ้าแตก zip ใหม่แล้วมันไม่มีก็ปกติ

เรื่องขอบน้อง (สำคัญถ้าจะเพิ่มท่าเอง)
หน้าต่างที่ใช้ -transparentcolor ของ Windows ทำโปร่งใสได้แบบ "สีตรงเป๊ะเท่านั้น"
พิกเซลขอบที่ alpha เกือบทึบ (เช่น 60%) จะถูก Tk ผสมกับพื้นชมพู #ff00ff แล้วเหลือเป็น
ขอบสีชมพูรอบตัวน้อง ทั้งแพ็กนี้จึงถูก harden แล้ว: alpha มีแค่ 0 กับ 255 และไม่มีพิกเซล
ไหนในเนื้อรูปที่เป็น #ff00ff เป๊ะ (ไม่งั้นจะเป็นรู) รันซ้ำได้ทุกเมื่อด้วย
    python3 output/pack/harden_alpha.py

ถ้าอยากเพิ่มท่า
1. วางไฟล์ PNG โปร่งใสในโฟลเดอร์ poses/ แล้วรัน harden_alpha.py ก่อน
2. แก้ท่อน POSE_FILES ใน ElfBuddy.py ให้ชื่อท่าชี้ไปไฟล์ใหม่
3. ถ้าท่านั้นเคยถูกให้ยืมรูปอื่นอยู่ ให้ลบชื่อออกจากท่อน FALLBACK (ตอนนี้เหลือแค่ wake)
4. รัน  py ElfBuddy.py --sheet  เพื่อสร้าง sheet.png ใหม่
5. อยากให้เล็กลงกว่าเดิม: เพิ่มชื่อใน SIZE_STEPS เช่น  huge:  1 คือเต็มขนาดรูป

คลิป GIF (โฟลเดอร์ animations/)
    ElfBuddy_walk.gif   เดินไปชนขอบแล้วกลับด้าน เดินวนไปได้เรื่อยๆ 20 เฟรม 1.8 วินาที
    ElfBuddy_jump.gif   ย่อตัว กระโดด ลอยตัวลงพื้น แล้วลุกขึ้น 21 เฟรม 1.9 วินาที
    both are built from the same 12 pose files in poses/ (walk.png flipped for the
    return leg, jump.png + cheer.png for the jump) so they match the program exactly
    พื้นหลังโปร่งใส เอามาวางบนเว็บหรือบนเดสก์ท็อปได้
    (ไฟล์ภาพเคลื่อนไหวเหล่านี้ไม่ได้ใช้ในโปรแกรม ใช้ดู/ใช้เองภายนอก)

เมาส์รูปน้อง (โฟลเดอร์ pointers/)
    arrow.cur  ลูกศรเขียว คอปกซิกแซกแดง มีกระดิ่งทองที่หาง (use for "Normal Select")
    arrow.ani  ลูกศรแบบเดิม แต่กระดิ่งแกว่งได้ (animated)
    hand.cur   ถุงมือเอลฟ์สีขาว ขอบแดง เข็มขัดเขียว-ทอง สำหรับจิ้มลิงก์ ("Hand")
    wait.ani   วงแหวนจุดแดง-เขียว-ทองหมุนรอบกระดิ่ง สำหรับตอนรอ ("Busy")
    ตั้งเอง: Settings > Bluetooth & devices > Mouse > Additional mouse settings
             > แท็บ Pointers > เลือกช่องแล้วกด Browse ไปที่ไฟล์ในโฟลเดอร์นี้
             (หรือกด Restore Defaults เพื่อเอาแบบเดิมกลับ)
    ทางลัด: ดับเบิลคลิก install_pointers.bat แล้ว Sign out แล้วกลับเข้ามา
             ไฟล์จะคัดลอกไป %LOCALAPPDATA%\ElfBuddy\pointers และแก้ค่าใน
             HKCU\Control Panel\Cursors ของบัญชีเราเท่านั้น ไม่ต้องใช้สิทธิ์แอดมิน
             อยากคืนของเดิม รัน restore_pointers.bat ในโฟลเดอร์เดียวกัน
    ข้อควรรู้: .ani (ภาพเคลื่อนไหว) Windows ใช้ได้บ้างช่อง ถ้าช่องไหนไม่ยอมใช้
             ให้เลือกไฟล์ .cur แทน และ pointer ไม่เกี่ยวกับตัวโปรแกรม ปิด-เปิด
             โปรแกรมใหม่ก็ไม่มีผลกับรูปเมาส์

ปิดโปรแกรม
คลิกขวาที่น้อง แล้วกด Quit หรือรัน  py ElfBuddy.py --quit
ถ้าเคยเปิด Start with Windows ให้ปิดจากเมนูก่อน

ลบโปรแกรม
ปิด Start with Windows (ถ้าเคยเปิด) กด Quit แล้วลบทั้งโฟลเดอร์

ความเป็นส่วนตัว
โปรแกรมดูแค่ตำแหน่งเมาส์ การกดปุ่ม และหน้าจอตลอดเวลาเต็มจอหรือเปล่า ไม่อ่านแป้นพิมพ์
ค่าที่ตั้งไว้เก็บใน settings.txt ข้างตัวโปรแกรมเท่านั้น
เรื่องเน็ต: มีอยู่จุดเดียวคือ Check GitHub (หัวข้อข้างบน) ซึ่ง GET หา github.com เพื่อถาม
เลขเวอร์ชันเท่านั้น ปิดได้ด้วย updatecheck=off แล้วโปรแกรมจะไม่เปิดการเชื่อมต่ออีกเลย
ไม่มีเซิร์ฟเวอร์ของเรา ไม่มีการส่งข้อมูลผู้ใช้ และการอัปเดตยังเป็นการ copy ไฟล์ทับเอง

แบบไฟล์เดียว .exe (ไม่ต้องลง Python)
ในโฟลเดอร์มี ElfBuddy.exe (~18 MB) อยู่ไฟล์ละตัวเดียวข้างในคือ ตัวโปรแกรม + Python 3.12
+ Tk ที่ย่อเหลือเท่าที่ใช้ ดับเบิลคลิกได้ทันที ไม่ต้องลงอะไรเพิ่ม ไม่ต้องแก้ PATH
    ครั้งแรกที่เปิด มันจะแตกไฟล์ออกมาในโฟลเดอร์เดียวกัน: ElfBuddy.py, poses/,
    animations/, settings.txt, README.txt, manifest.json, runtime/ (Python ที่ฝังมา)
    ถ้าโฟลเดอร์นั้นเขียนไม่ได้ (เช่นวางไว้ใน Program Files) มันจะไปใช้
    %LOCALAPPDATA%\ElfBuddy แทน และเขียนบอกไว้ใน elfbuddy.log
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

เรื่องขอบดำด้านขวา (ที่กระพริบตอนน้องขยับหรือเปลี่ยนท่า)
หน้าต่างน้องเป็น overrideredirect + -transparentcolor ซึ่งเปลี่ยนขนาดแบบไม่มีค่า
ไม่ได้ ของเดิมเปลี่ยนท่าทีนึง (ท่ายืน 279 px ท่าหลับ 456 px) ก็ resize ทีนึง
Windows ทาพื้นที่ที่เปิดออกไม่ทันเฟรมนั้น แถบข้างขวาจึงเป็นสีดำ วาบหายตลอดตอน
สลับท่า แพ็กนี้แก้แล้ว: ตั้งขนาดหน้าต่างครั้งเดียวให้กว้างพอท่าที่กว้างที่สุด (456 px)
แล้ววาดท่าร้องลงไปในกรอบเดิม ไม่ resize อีก (วัดจริง: ครบ 13 ท่า = resize 0 ครั้ง
จากเดิม 11 ครั้ง) ผลที่ตั้งใจไว้: คลิกและล้อเมาส์บริเวณช่องว่างรอบตัวน้องจะไม่มีผล
การเปลี่ยน Size จากเมนูจะ resize หนึ่งครั้ง อาจวาบทีเดียว ถือว่าปกติ

น้องเอลฟ์ตัวนี้สร้างขึ้นจากรูปของผู้ใช้ เพื่อเล่นส่วนตัว ฟรี ไม่เกี่ยวกับการค้า
pack layout made to match CursorBuddy by @benzl_ee


==================================================
ENGLISH
==================================================

Folder layout (same slots as CursorBuddy, minus the .exe)
    ElfBuddy/
        run.bat          double-click this to start  (stands in for CursorBuddy.exe)
        ElfBuddy.py      the program
        settings.txt     settings, same key=value shape as CursorBuddy's
        poses/           the character poses, transparent, every file 430 px tall
                         1.4.1 fixes two poses: dizzy carried a SECOND elf hat beside the one he
                         is wearing, and lie carried a hat lying on the floor plus an extra arm
                         under it (a green sleeve ending in a round stump, no mitten, holding
                         nothing, while both of his real arms already run to the mittens at his
                         chest). Everything was cut out along its own die-cut outline - nothing
                         was repainted and every pixel outside the cut is byte-identical, so his
                         face is exactly as shipped before. Each file keeps the pack's 8 px of
                         transparent margin beside the die-cut, and his scale is unchanged.
        sheet.png        every pose on one sheet (the equivalent of --sheet)
        pointers.png     the four elf mouse pointers, drawn big so you can see them
        manifest.json    which pose is wired to which trigger
        animations/      looping GIFs: walk cycle and jump, transparent
        pointers/        the Windows cursor files plus install / restore scripts

How to open it
1. Right-click the zip file and choose Extract All (extract it first).
2. You need Python 3.8 or newer (free from python.org). Tick "Add python.exe to PATH".
3. Two ways in:
   3.1 Double-click **ElfBuddy.exe** - no Python needed, nothing to set up.
   3.2 Double-click run.bat (needs Python 3.8+), or run  py ElfBuddy.py  in a
       command window.
4. The program never touches the network - there is no socket, urllib or http code in
   ElfBuddy.py - so no Firewall prompt should appear. If SmartScreen blocks run.bat,
   choose More info then Run (or right-click the zip, Properties, Unblock).

Settings (edit settings.txt, then press Check for update in the Control panel
           if the program is running; otherwise just start it again)
    colour=elf          character; this pack ships the elf only
    size=medium         size of the sprite: tiny / xsmall / small / medium / large
                        (71 / 107 / 143 / 215 / 430 px tall), or a bare subsample
                        step 1-8: size=5 -> 86 px, size=8 -> 53 px. Right-click
                        him > Size changes it live, no restart needed. Whole steps
                        only on purpose: Tk subsample() picks every Nth pixel
                        instead of averaging, and averaging would put the pink
                        edge back. Below about 53 px the face stops reading.
    sound=off           no audio in this pack yet
    sleepafter=90       seconds idle before he sits, then dozes off (min 10)
    hidefullscreen=on   stay out of full-screen apps (Windows only)
    rotate=on           face the direction the pointer travels
    turned=on           lean toward the pointer when idle
    panel=off           show the Control panel window as soon as the program starts
    watch=on            while running, notice edits in this folder and reload them
    logfile=on          also write the activity log to elfbuddy.log
Note: settings.txt is rewritten in full whenever you change something from the
menu, so any # comments typed in there are dropped (the values survive) - the
full documentation lives in this file.
CursorBuddy keys left out because this program has no such feature:
cast=, everyminutes=, everyhours= (several characters taking turns), yarnpointer=

Things to try - 13 states, every one of them really triggered. The pointer is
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
    Linux/macOS you still get roll, nuzzle, dizzy and jump (double-click on him).
Right-click the elf for the menu (Control panel, Reload settings & poses,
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
    elfbuddy_github.json when GitHub was last asked, and which version was announced
Command line too:        py ElfBuddy.py --check-update
Drop a new image into poses/ and the log will say it is "not wired to any state
yet"; he only plays it after you add the name to POSE_FILES in ElfBuddy.py
(see "Adding a pose" below), and that step does need a restart - or send us
the file and we will wire it in.
Neither file belongs in a zip you hand to someone else - a fresh copy has none.
elfbuddy_github.json is the same kind of file: it only says when the GitHub check last
ran. Delete it and the next start asks again immediately.

Check GitHub: is the repository newer than what I am running?
Every file of this pack lives in a GitHub repository, and the Control panel has a second
button - "Check GitHub / ตรวจจาก GitHub" - plus the same item in the right-click menu.
It reads one small file (manifest.json) from the repository and compares its version with
the running one:
    repository is newer  you are told. On Windows that is a topmost MessageBox: Yes opens
                         the release/download page of the repository in your browser, No
                         does nothing and this version keeps working. The same text is
                         written to the log as "UPDATE AVAILABLE: ...", so it is never only
                         a popup you can miss.
    same or older        the log says "this is the latest version" - no popup, no nagging.
    unreachable          the log says why (HTTP code or timeout) and nothing else happens. A
                         dead network cannot freeze the buddy. "GitHub is rate limiting" means
                         that network has asked api.github.com more than 60 times an hour - an IP
                         limit, not a fault here: wait an hour and press the button again.
settings.txt controls it:
    updaterepo=mcsklive/elf-buddy   already set in this pack. It reads ElfBuddy/manifest.json;
                                    a fork that keeps the program at the root of the repository
                                    works too, because manifest.json and app/manifest.json are
                                    tried as well. A full https://github.com/owner/name link
                                    is accepted here.
    updatecheck=startup         ask once when the program opens, then at most every 6 h
    updatecheck=panel           only when you press the button
    updatecheck=off             no request, ever - this switches the one network feature off
    updatetoken=                leave empty for a public repository
    updateref=main              which branch or tag to read (a tag like v1.4.1 works too)
What leaves the machine: one HTTPS GET to github.com / raw.githubusercontent.com with the
header User-Agent: ElfBuddy-update-check (pack v1.4.1). No user name, no machine name, no settings,
no file list, no statistics, and no other address is ever contacted. It never downloads a
file: updating is still you copying new files over the old ones and pressing Check for update.
The check is remembered in elfbuddy_github.json (when, which repo, which version, and which
version you have already been told about, so one release is announced only once).
Command line:  py ElfBuddy.py --check-github   (--notify raises the popup too,
                  --open-github opens the repository page)

About the edge of the sprite (matters if you add poses)
Windows -transparentcolor only makes a pixel see-through when its colour matches
exactly. A pixel that is 60% opaque gets blended by Tk against the magenta canvas
and stays on screen as a pink outline. Every pose in this pack is therefore hardened:
alpha is only ever 0 or 255, and no drawn pixel is exactly #ff00ff (that would become
a hole in the art). Re-run it any time with
    python3 output/pack/harden_alpha.py

Adding a pose
1. Drop a transparent PNG into poses/, then run harden_alpha.py
2. Point POSE_FILES in ElfBuddy.py at the new file
3. If that state was borrowing another pose, drop it from FALLBACK (only "wake" does now)
4. Run  py ElfBuddy.py --sheet  to rebuild sheet.png

The GIFs (animations/)
    ElfBuddy_walk.gif   walks to the edge, turns around and walks back, 20 frames, 1.8 s
    ElfBuddy_jump.gif   crouches, launches, hangs, lands, stands up, 21 frames, 1.9 s
    Both are assembled from the very same files in poses/ (walk.png flipped for the
    return leg, jump.png and cheer.png for the jump), so they never drift from the
    program. Transparent background, ready to drop on a page or a desktop.
    They are for looking at and re-using - the program itself does not play them.

The elf mouse pointers (pointers/)
    arrow.cur  green arrow with a red zig-zag collar and a gold bell on the tail
    arrow.ani  the same arrow, bell swinging
    hand.cur   white elf snow-glove with a striped cuff, for links ("Hand" / handpick)
    wait.ani   ring of red, green and gold dots sweeping round a bell, for waiting
    Set them by hand: Settings > Bluetooth & devices > Mouse > Additional mouse
             settings > Pointers tab > pick a slot, Browse to a file in this folder
             (Restore Defaults puts the stock Windows ones back)
    Shortcut: double-click install_pointers.bat, then sign out and back in. It copies
             the cursors to %LOCALAPPDATA%\ElfBuddy\pointers and writes only
             HKCU\Control Panel\Cursors - your own account, no admin rights needed.
             restore_pointers.bat undoes exactly those keys.
    Note: .ani (animated) files are accepted in some slots only - if one refuses,
             pick the .cur instead. The pointers are separate from the program:
             restarting ElfBuddy does not change or need them.

Removing it
Turn off Start with Windows (if you turned it on), choose Quit, delete the folder.

Privacy
The program only looks at the pointer position, mouse buttons and full-screen state. It
does not read the keyboard, and settings live only in settings.txt next to the program.
About the network: there is exactly one feature that uses it - Check GitHub above - and it
is a single GET asking for a version number. Set updatecheck=off and the program opens no
connection at all. There is no server of ours, nothing is collected, and no update is ever
downloaded onto your machine by itself.

The single-file ElfBuddy.exe (no Python install needed)
ElfBuddy.exe (~18 MB) is one file that carries the program, a trimmed CPython 3.12
and Tk inside it. Double-clicking it needs no install and changes nothing in PATH.
    On the first run it unpacks itself beside the exe: ElfBuddy.py, poses/,
    animations/, settings.txt, README.txt, manifest.json and runtime/ (the bundled
    Python). If that folder is read-only (Program Files, a locked share) it uses
    %LOCALAPPDATA%\ElfBuddy instead and says so in elfbuddy.log.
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
    To remove it: Quit the elf and delete the folder (plus %LOCALAPPDATA%\ElfBuddy if
    the log said it was used). If you would rather not use an exe at all, run.bat with
    your own Python still works exactly as before.

The black band on the right (it flashed while he moved or changed pose)
The pet window is overrideredirect with -transparentcolor, and that kind of window
cannot be resized for free. The old build resized it on every trick change (walking
is 279 px wide, sleeping 456 px) and Windows does not paint the newly exposed area
in time, so it showed as a black band blinking on and off. Fixed: the window is
sized once, wide enough for the widest pose (456 px), and every trick is drawn
inside it, so nothing resizes any more. Measured: 13 states -> 0 resizes (was 11).
Intended side effect: clicks and the wheel do nothing in the empty margin beside him.
Changing Size from the menu resizes once and may flash once - that is normal.

The elf was made from the user's own photo, for personal play, not for sale.
pack layout made to match CursorBuddy by @benzl_ee
