# วิเคราะห์โครงสร้าง CursorBuddy.zip → แพ็กท่าทางน้องเอลฟ์

แหล่งอ้างอิง: Google Drive › โฟลเดอร์ **New cursor** › `CursorBuddy.zip`
(file id `1on3jf8gAzmxlC7hiB3dtsxcL2RbeYXn3`, 200,602 bytes, แก้ไขล่าสุด 2026-12-30T18:48Z)

---

## 1. โครงสร้างใน zip

| ลำดับ | path ใน zip | ขนาดจริง | after deflate | หมายเหตุ |
|---|---|---|---|---|
| 1 | `CursorBuddy\CursorBuddy.exe` | 561,152 B | 197,137 B | PE32+ .NET, x86-64 |
| 2 | `CursorBuddy\README.txt` | 9,114 B | 3,193 B | ไทยบน / ENGLISH ล่าง |

- มี **โฟลเดอร์ชั้นเดียวชื่อเดียวกับแอป** เป็น container เดียวใน zip — ไม่มี entry ประเภท directory เลย (2 entries เป็นไฟล์ทั้งคู่)
- ใช้ **backslash `\` เป็นตัวคั่น path** (`unzip` เตือน: *appears to use backslashes as path separators*) → บน macOS/Linux บางตัวแตกไฟล์ออกมาเป็นชื่อ `CursorBuddy\CursorBuddy.exe` กองเป็นไฟล์เดียว
- deflate level ธรรมดา, ไม่มี checksum/ใบเซ็น, วันเวลาใน zip = 2026-12-27 (เวลาสร้าง .exe)

**สิ่งที่เราเอาแบบ:** 1โฟลเดอร์ = 1ชื่อแอป, คู่มือ README.txt อยู่ข้างๆ ตัวรัน, ไม่มีโฟลเดอร์ย่อยซับซ้อน
**สิ่งที่เราไม่ทำตาม:** ใช้ slash `/` มาตรฐาน และแยกโฟลเดอร์ `poses/` เพราะงานนี้เป็น raster จึงต้องมี asset ข้างนอก .exe

## 2. ภายใน .exe (อ่าน metadata/strings อย่างเดียว ไม่ได้รัน)

```
PE32+ executable for MS Windows (GUI), x86-64 Mono/.Net assembly
version 2.0.0.0 · Comments: "Desktop pet that follows the mouse. Free, fan-made." · @benzl_ee
```

| สิ่งที่เจอ | หลักฐานในไฟล์ | ผลต่อแพ็กของเรา |
|---|---|---|
| ตัวละคร **38 ตัว** | ชื่อ 38 ตัว (BABII, DOMIIA, JUMMO, KHUNNOO, NOOONG, KING MAN, TING TING, MR. SATURNWORLD, SMYLE, NEONA, SMYLE-NEONA, YUZU MUMU, MUVMUV, AVOCEAN, LUNAR, LUME, VIMMY, WESLEY, REXXA, RENJIN, SAMRUAY, POLCASAN, PONPON, PERMPOON, PAODY, NILKNHAKE, CERI, JAIDEE, MOMO, JEWEL, FLAREY, GUINZLY, LYKYOU, ANY, TOMAFOX, METAA + Cat Black + Cat Orange) ตรงกับที่ README บอก “38 แบบ” | ตัวละคร = data record เล็ก ๆ ที่เพิ่มได้ |
| ตัวละคร **ไม่ได้เป็นรูป** | ไม่มีตัวถอดรหัสภาพเลย (`FromFile`, `BitmapImage`, `BitmapDecoder`, `PngBitmapDecoder` = ไม่พบ) มีแต่ตัว**สร้าง**ภาพ `RenderTargetBitmap`, `PngBitmapEncoder`, `SavePng`, `WritePixels` | **เอา PNG ของเรายัดเข้า CursorBuddy ตรง ๆ ไม่ได้** |
| วาดด้วยเวกเตอร์ + สีสำเร็จรูป | ค่าสี hex **374 ค่า (ไม่ซ้ำกันเลย)** และ method `Build`/`BuildBody`/`BuildGeometry`/`BuildWhite`/`Palette`/`Colour`/`Colours` | โครง “ตัวละคร” = ชื่อ + ประโยคเฉพาะ + ชุดสี + geometry |
| มีโหมด dump ภาพ | `--sheet`, method `Sheet`/`Strip`, `SavePng` | เราทำ `--sheet` نسخه raster คืนมา |
| สั่งปิดจาก CLI ได้ | `--quit` (+ named event `Local\CatCursorQuit`) | เราทำ `--quit` ผ่าน pidfile |
| ค่าที่ตั้งเก็บเป็น key=value | literal `settings.txt`, `colour=`, `size=`, `sound=`, `sleepafter=`, `hidefullscreen=`, `rotate=`, `turned=`, `cast=`, `everyminutes=`, `everyhours=`, `logon=`, `yarnpointer=` | เราคงชื่อ key เดิมทุกตัวที่ใช้ได้ |
| อ่านเมาส์ระดับระบบ | `GetAsyncKeyState`, `GetCursorPos`, `GetCursorInfo`, `SetSystemCursor`, `LoadCursor`, `CreateIconIndirect` | เราใช้ `GetAsyncKeyState` + `winfo_pointerxy` แบบเดียวกัน |
| ซ่อนตอนเต็มจอ | `SHQueryUserNotificationState` (shell32) | ใช้ call เดียวกันบน Windows |
|เสียงสังเคราะห์ ไม่มีไฟล์เสียง | literal `RIFFWAVEfmt data`, `Synth`, `Tunes`, `Chime`, `Howls`, `Meows` | แพ็กนี้ยังไม่มีเสียง → `sound=off` |
| ทริกเกอร์ที่แอปตอบ | literal `left click`, `right click`, `middle click`, `double click`, `shake gently`, `shake hard`, `drag yarn`, `run, turning`, `walk`, `wake up`, `loading` | ใช้ชุดคำเดียวกันเป็นชื่อ state |

> ข้อสรุปสำคัญ: CursorBuddy **ไม่รองรับการเพิ่มตัวละครด้วยไฟล์รูป** เพราะไม่มีการโหลดรูปใด ๆ ในโค้ด ทางออกจึงเป็น “ทำแพ็กแยกที่ mimics โครง + คำศัพท์ + วิธีตั้งค่าของเขา” ไม่ใช่การยัดไฟล์เข้า zip ของเขา

## 3. แพ็กที่เราสร้างจากโครงสร้างนั้น

```
ElfBuddy.zip  18 entries, 3.8 MB            (โฟลเดอร์ชั้นเดียว + คู่มือ เหมือนต้นแบบ)
└── ElfBuddy/
    ├── run.bat           ดับเบิลคลิก = ตัวรัน (แทน CursorBuddy.exe)
    ├── ElfBuddy.py       โปรแกรม (stdlib + Tk 8.6 อย่างเดียว)
    ├── settings.txt      colour/size/sound/sleepafter/hidefullscreen/rotate/turned
    ├── poses/            12 ไฟล์ PNG โปร่งใส สูง 430 px ทุกไฟล์ (13 state)
    ├── sheet.png         ตารางท่าทาง = --sheet ของต้นแบบ
    └── manifest.json     ตารางเทียบ state → ไฟล์ → ภาพต้นทาง → สถานะ
```

### ตารางแปลท่า (CursorBuddy state → รูปที่เราเพิ่งทำ) — ครบทุก state แล้ว

| state | ทริกเกอร์ (เหมือนต้นแบบ) | ไฟล์ในแพ็ก | ภาพต้นทาง | สถานะ |
|---|---|---|---|---|
| `hello` | เปิดโปรแกรม / ร้องทัก | `hello.png` | pose_01_wave | ✅ ทักทาย |
| `walk` | เลื่อนเมาส์ | `walk.png` | pose_06_point | ✅ เดินชี้นำ |
| `run` | เลื่อนเร็ว >26px/tick | `walk.png` | pose_06_point | ✅ ใช้รูปเดินร่วมกัน + โยกเร็วขึ้น (ต้นแบบก็ใช้โครงเดิม) |
| `push` | กดค้างแล้วลาก | `push.png` | pose_12_push | ✅ เอียงตัวดันสองมือ ขาหลังถีบ |
| `cheer` | คลิกซ้าย/ขวา/กลาง | `cheer.png` | pose_04_thumbsup | ✅ ชูโป้ง |
| `jump` | ดับเบิลคลิก / คลิกรัว | `jump.png` | pose_03_jump | ✅ กระโดดดีใจ |
| `roll` | หมุนล้อเมาส์ | `roll.png` | pose_07_roll | ✅ ม้วนหัวทิ่ม (สร้างเพิ่มรอบนี้) |
| `nuzzle` | ส่ายเมาส์เบาๆ ใกล้น้อง | `nuzzle.png` | pose_08_nuzzle | ✅ เขย่งเอียงแก้มถู (สร้างเพิ่มรอบนี้) |
| `dizzy` | เขย่าเมาส์แรง | `dizzy.png` | pose_09_dizzy | ✅ หมวกย้อย ดาวหมุนรอบหัว (สร้างเพิ่มรอบนี้) |
| `sit` | ปล่อยไว้ ⅓ ของ sleepafter | `sip.png` | pose_05_sit_cocoa | ✅ นั่งจิบโกโก้ |
| `lie` | ปล่อยไว้นานขึ้น | `lie.png` | pose_10_lie | ✅ นอนลง (สร้างเพิ่มรอบนี้) |
| `sleep` | ปล่อยเลย sleepafter | `sleep.png` | pose_11_sleep | ✅ ขดตัวหลับ มี Zzz (สร้างเพิ่มรอบนี้) |
| `gift` | โบนัส Show all tricks | `gift.png` | pose_02_gift | ✅ ท่าเกินมาจากต้นแบบ |

**13 state = 12 ไฟล์** (มีแค่ `run` ที่ใช้รูปเดียวกับ `walk` ตามเจตนา) · `FALLBACK` เหลือแถวเดียวคือ `wake → hello`
เทสต์บังคับไว้ด้วย: ถ้าไฟล์ไหนหาย หรือ state ไหนตกไปใช้รูปอื่นโดยไม่ได้ตั้งใจ → ตกทันที

## 4. ผลการตรวจงาน (รันจริงบน sandbox นี้)

| # | การตรวจ | คำสั่ง | ผลที่ได้ |
|---|---|---|---|
| 1 | compiles | `python3 -m py_compile ElfBuddy.py` | OK |
| 2 | ชุดตรวจ logic | `python3 output/pack/tests_elfbuddy.py` | **ALL CHECKS PASSED — 106 checks** (settings round-trip + clamp ค่าไม่ดี, state ทั้ง 13 ต้องชี้ไปไฟล์ที่มีจริง + ไม่มี state ไหนยืมรูปอื่น (ยกเว้น run), manifest ตรงกับโค้ดทุกตัว, state machine 10 เคส, ขนาด 3 ระดับ = 3/2/1 step, ความสูง PNG ทุกไฟล์ ≥ 430, ไฟล์ในแพ็กครบ 12 ช่อง + 6 ช่องหลัก) |
| 3 | รัน GUI จริง (headless display) | `xvfb-run -a python3 ElfBuddy.py --selftest` | `SELFTEST OK states=13 poses_loaded=12 canvas=173x215 size=medium sleepafter=90` |
| 4 | รันจริง + จับภาพหน้าจอ | xvfb + ImageMagick `import` | เจอน้องถูกวาดบนจอจริง 150×210 px ที่ (428,267), 12,482 px ไม่ใช่พิกเซลดำ = Tk โหลด PNG โปร่งใสมันวาดได้จริง |
| 5 | ปิดด้วย CLI | `python3 ElfBuddy.py --quit` | pid ตรงกับ `elfbuddy.pid` → `asked ElfBuddy (pid 3085) to quit` แล้ว process หายไปจริง |
| 6 | สร้างตารางท่าใหม่ | `python3 ElfBuddy.py --sheet` | `wrote sheet.png (1868, 1416) from 12 poses` |
| 7 | Pack + zip test | `python3 output/pack/build_pack.py` | 27 entries, 4.5 MB, `testzip()` ผ่าน, ทุก path ใช้ `/`, เนื้อหาใน zip ตรงกับโฟลเดอร์แบบ byte-for-byte (เทียบ sha256 ทุกไฟล์) |
| 8 | แตก zip ใหม่แล้วรันซ้ํา | unzip → `tests_elfbuddy.py` | **ALL CHECKS PASSED** (ยืนยันว่าสิ่งที่แพ็กไปใช้ได้จริง ไม่ได้ตรวจเฉพาะต้นทาง) |

ระหว่างทางเจอของจริงจากเทสต์ ไม่ใช่จากสายตา:
- `create_image(..., stipple=...)` → Tk ไม่รับ option นี้ (`TclError: unknown option "-stipple"`) ตอนนั้นแก้ด้วย rectangle ทับ แต่พอได้ท่าหลับจริง (`sleep.png`) ก็**ตัดโค้ด veil ทิ้ง** ไปแล้ว — ตอนนี้ท่าหลับเป็นรูปจริง ไม่ใช่รูปนั่งจาง ๆ
-การจัดเฟรมของโมเดลภาพต้องคุม 2 ทาง: `pose_12_push` รอบแรกถูกครอปติดขอบล่าง (margin เหลือ 2 px), รอบสองเล็กริบ (เนื้อ 25K px เอามาขยายแล้วแตก) → รอบสามสเปก “70% ของความสูงภาพ + เว้นขอบ 8% ทุกด้าน” ถึงผ่าน
- `pose_08_nuzzle` รอบแรกหน้าผอมกว่าต้นแบบ → สร้างใหม่โดยล็อกคำอธิบายโครงหน้า (แก้มกลม ขากรรไกรกว้าง) ถึงตรงตัว
- ตรวจเศษ magenta ด้วยตัวเลขแล้ว: **edge-spill = 0 ทุก 12 ไฟล์** (ค่า purple ที่เจอ 883 px ใน `pose_11_sleep` คือตัว Zzz สีม่วงที่เป็นงานจริง ไม่ใช่เศษพื้นหลัง)

**ยังไม่ครอบคลุม:** การรันบน Windows ตัวจริง (`-transparentcolor`, `GetAsyncKeyState`, คีย์ Registry `...\CurrentVersion\Run`, `SHQueryUserNotificationState`) — ทดสอบบน Linux/Xvfb ไม่ได้ โค้ดส่วนนี้ guard ด้วย `os.name == "nt"` + `try/except` ไว้แล้ว ถ้า call ไหนเรียกไม่ได้โปรแกรมจะไม่ล่ม แค่สูญเสียความสามารถข้อนั้น

## 5. ของที่เพิ่มทีหลัง (GIF + รูปเมาส์) และผลตรวจจริง

### คลิป GIF → `ElfBuddy/animations/`

สร้างจากไฟล์ท่าทางที่ shipped อยู่แล้ว **ไม่มีการวาดน้องใหม่**

| ไฟล์ | เฟรม | ขนาด | จังหวะ | วนครบ | วัสดุที่ใช้ |
|---|---|---|---|---|---|
| `ElfBuddy_walk.gif` | 20 | 300×250 | 90 ms ทุกเฟรม | 1.80 s | `walk.png` (9 ก้าวขวา → กลับด้าน → 9 ก้าวซ้าย mirror) + bob 0/−7/−4, tilt ±2.5°, squash 1.03/1.0/0.97 |
| `ElfBuddy_jump.gif` | 21 | 240×330 | per-frame (120/70/60/110/270…) | 1.92 s | `cheer.png` (ย่อ/ลุก) + `jump.png` (ลอย) dy −26 → −98 → ลงพื้น squash |

ตรวจแล้ว: `transparency` index 241/246, พิกเซลมุม alpha = 0, เนื้อน้อง 14,296–15,391 px/เฟรม, **ไม่มีเฟรมเปล่า**, loop = 0 (วนไม่จบ)

สิ่งที่ GIF สอน (Pillow):
- **GIF ไม่มี alpha** — เซฟ RGBA ตรงๆ ได้เฟรมทึบหมดหรือว่างหมด ต้องแบนลงพื้น magenta → `convert("P")` → ตั้ง `img.info["transparency"] = index ของ magenta` และ `disposal=2` ไม่งั้นหางเลอะ
- `g.info["disposal"]` อ่านกลับเป็น `None` แม้จะเขียนไป — ต้องดูพิกเซลรายเฟรม อย่าดู info
- Pillow รวมเฟรมที่ซ้ำกันติดกันให้เอง (เขียน 22 คีย์ อ่านกลับ 21 เฟรม + duration 270 ms) — ภาพยังตรงจังหวะ ไม่ต้องใส่การเคลื่อนไหวปลอมเพื่อกลบ

### รูปเมาส์ → `ElfBuddy/pointers/`

CursorBuddy ตั้ง pointer ด้วย `SetSystemCursor` (ทับในหน่วยความจำ ไม่แตะระบบ) แต่แพ็กนี้แจกเป็น **ไฟล์** ให้ผู้ใช้เลือกเอง เพราะตั้งเองได้และถอนได้

| ไฟล์ | ช่องใน Windows | งาน | ผลตรวจ |
|---|---|---|---|
| `arrow.cur` | Normal Select | ลูกศรเขียว คอปกซิกแซกแดง กระดิ่งทองที่หาง | 32×32, 32 bpp, hotspot (4,2) = ปลายลูกศร, 4,290 B |
| `arrow.ani` | Normal Select | แบบเดิม แต่กระดิ่งแกว่ง ±2.4 px | 8 เฟรม, rate 8/60 s (7.5 fps), 34,452 B |
| `hand.cur` | Hand / handpick | ถุงมือเอลฟ์ขาว ขอบแดง-แดงเข้ม cuff เขียว-ทอง + กระดิ่ง | 32×32, hotspot (15,4) = ปลายนิ้ว |
| `wait.ani` | Busy / AppStart | วงแหวนจุด 12 ดวง (แดง/เขียว/ทอง) หมุนรอบกระดิ่งกลาง | 8 เฟรม, rate 7/60 s (8.6 fps) |
| `install_pointers.bat`<br>`restore_pointers.bat` | | ติดตั้ง/ถอน | เขียน-ลบแค่ `HKCU\Control Panel\Cursors` ไม่มี `HKLM` |

ตรวจระดับไบต์ (อ่านไฟล์ที่เขียนออกมา parse กลับ): ICONDIR type=2, DIB = `BITMAPINFOHEADER(40, w, h*2, 1, 32)` + BGRA ล่างขึ้นบน + AND mask 1 bpp เรียงแถว 32 บิต, ขนาด chunk ตรงเป๊ะ, RIFF walk สิ้นสุดที่ปลายไฟล์พอดี (`i == len(b)`)

ข้อผิดพลาดที่เจอเพราะ parse กลับ ไม่ใช่ดูด้วยตา:
- `anih` ต้องประกาศ `cbSizeOf = 36` → ต้องแพ็ก **9 DWORD** ให้ chunk ยาว 36 จริง ตอนแรกแพ็ก 32 แต่ประกาศ 36 ทำให้ chunk ถัดไปเลื่อนทั้งแถว → `struct.error: unpack requires a buffer of 32 bytes`
- RIFF chunk ต้องข้ามแบบพาดจำนวนคู่ (`size + size % 2`) ไม่งั้น blob แรกกลับมาว่าง
- stroke outline ทีละชิ้นตอน 32 px ปูดเป็นดวงดำ ต้องเปลี่ยนเป็น **mask ∪ dilation** (วาด silhouette ดำ-ขาว แล้วหาขอบจาก dilation − mask)
- spinner แบบ “กระดิ่ง 3 ใบโคจร” ที่ 32 px อ่านไม่ออก (มองเป็นโมเลกุล) → เปลี่ยนเป็นวงแหวนจุดหมุน ซึ่งเป็นรูปทรงที่คนรู้ว่าเป็น loading อยู่แล้ว
- วาดที่ 32 px ตรงๆ แหว่ง ต้องวาด 4× แล้ว `Image.BOX` ลง

## 6. อยากต่อให้เหมือนต้นแบบ 100%

1. ~~เติมท่าที่ขาด~~ **เสร็จแล้ว** — `roll` `nuzzle` `dizzy` `lie` พร้อม `sleep` กับ `push` ตัวจริง รวม 12 ไฟล์ / 13 state
2. ~~ท่าหลับจริง~~ **เสร็จแล้ว** — นั่ง (`sip`) → นอน (`lie`) → ขดหลับ (`sleep`) ตาม 3 ขั้นของต้นแบบ
3. ถ้าอยากให้ใช้กับ **CursorBuddy ตัวจริง** ต้องให้เจ้าของเขาเพิ่มตัวโหลดรูป (เช่น `poses/<colour>/*.png` + `PngBitmapDecoder`) เพราะโค้ดตอนนี้ไม่มีการโหลดรูปเลย
4. ทำ **pointer รูปน้อง** (`.cur`/`.ani`) ตามแบบ `SetSystemCursor` + `CreateIconIndirect` ที่เขาใช้
5. ถ้าอยากให้ zip เล็กแบบต้นแบบ (ต้นแบบ 200 KB ทั้ง exe) ต้องลดความสูง PNG จาก 430 → ~300 px หรือใช้เวกเตอร์แทน raster

## 7. บั๊กที่ผู้ใช้เจอบน Windows: ขอบสีชมพูรอบตัวน้อง

ผู้ใช้ส่งรูปมาให้ดู — น้องมีขอบ magenta หยาบๆ ล้อมทั้งตัว ทั้งที่ไฟล์ PNG ในแพ็ก**ไม่มี
สี magenta เหลืออยู่เลย** (วัดแล้ว `poses/sip.png` = 0 px, master ทั้ง 12 = 0 px)
แปลว่าที่ผมเคยเขียนไว้ว่า "edge-spill = 0 ทุกไฟล์" เป็น**การวัดที่ผิดคำถาม** — ผมวัดเฉพาะ
พิกเซลที่*เนื้อสี*เป็น magenta แต่ไม่ได้วัดพิกเซลที่ *alpha เป็นครึ่งหนึ่งครึ่งสอง*

กลไกจริง (复查โค้ดบรรทัด 255-262 ของ ElfBuddy.py):
    root.attributes("-transparentcolor", "#ff00ff")   # canvas bg = #ff00ff เช่นกัน
colour key ของ Windows จับคู่**สีตรงเป๊ะเท่านั้น** ไม่มี alpha กลางๆ พิกเซลขอบที่
alpha = 60% จึงถูก Tk ผสมกับพื้น magenta ก่อน → ได้สีชมพูละแมะซึ่ง *ไม่เท่า* #ff00ff
→ ไม่ถูก key → ค้างเป็นขอบรอบตัว

| วัดบน `poses/sip.png` (318×430) | ก่อนแก้ | หลังแก้ |
|---|---|---|
| พิกเซล alpha เป็นครึ่ง (1..254) | 4,891 | **0** |
| พิกเซลที่โผล่บนจอเป็น magenta | 3,593 | **0** |
| ทั้ง 12 ท่านับรวม | 47,774 | 349 (คือตัว Zzz สีม่วงซึ่งเป็นงานจริง) |
| พิกเซลที่**เป๊ะ** #ff00ff (จะเป็นรูทะลุ) | 287 | **0** |

แก้ด้วย `output/pack/harden_alpha.py`: threshold alpha ที่ 128 → binary, `binary_closing`
อุด notch 1 px, กรอง blob < 40 px ทิ้ง, เติม RGB ใต้พิกเซลโปร่งใสเป็นขาว (กัน resample
ดำติดขอบ) และ**เลื่อนพิกเซลที่เป๊ะ #ff00ff ออกมาเป็น (250,12,248)** — ตาไม่เห็นแต่
ไม่โดน key
- **อย่าใส่ `binary_opening`**: มันจะกัดปลายหมวก จุกรองเท้า ตัว Zzz หาย
- `PhotoImage.subsample()` ของ Tk เลือกพิกเซลแบบ nearest (ไม่ใช่ averaging) → alpha
  binary แล้วเล็กเท่าไรก็ยังไม่เกิด partial edge
- สร้างของที่ต้องตาม: `sheet.png` (1868×1416), GIF ทั้ง 2 ไฟล์, zip (27 entries, 4.4 MB)
- เทสต์กันของพังกลับ: +38 checks เป็น **146** — ทุกไฟล์ต้อง partial-alpha = 0,
  exact-key = 0, และ halo ที่เหลือ ≤ 0.4% ของพิกเซลที่มองเห็น
- ข้อจำกัดที่ต้องบอกผู้ใช้: ผมจำลองการวาดของ Tk บน Linux (blend ลง #ff00ff แล้วตัดสีเป๊ะ
  ทิ้ง) ซึ่งตรงกลไกที่โค้ดใช้จริง แต่**ไม่ได้รันบน Windows**

## 8. แถบดำด้านขวากระพริบ (บั๊กที่ 2 ที่ผู้ใช้เจอบน Windows)

ผู้ใช้ส่งรูปมาอีก — คราวนี้ไม่ใช่ขอบชมพู แต่เป็น **แถบดำด้านขวาของหน้าต่าง** ที่วาบ
ตอนน้องเดิน/เปลี่ยนท่า (ในรูป: น้องท่ายาว 146 px แต่หน้าต่างกว้าง 228 px ต่างกัน 82 px
และเป็นสีดำทึบ)

**ต้นเหตุ (วัดจากโค้ดเก่าได้)** `show()` เรียก
    self.canvas.configure(width=w, height=h); self.root.geometry("%dx%d" % (w, h))
ทุกครั้งที่เปลี่ยนท่า และ 12 ท่ากว้างไม่เท่ากัน (279-456 px)

| รันบน Xvfb ไล่ครบ 13 ท่า | โค้ดเก่า | โค้ดใหม่ |
|---|---|---|
| ครั้งที่เที่ยว `root.geometry()` เปลี่ยนขนาด | **11** | **0** |
| ขนาดหน้าต่างที่เห็นระหว่างทาง | 137,140,146,147,153,159,173,180,185,204,228 | 228 คงที่ |

หน้าต่าง `overrideredirect(True)` + `-transparentcolor` ตอน resize Windows ทาพื้นที่ที่
เปิดออกไม่ทัน 1 เฟรม พิกเซลที่ยังไม่ทาสีจึงไม่ใช่สี key → ไม่โปร่งใส → เห็นเป็นแถบดำ
และโค้ดเก่า `pack()` เฉยๆ ไม่ตั้งสีพื้น toplevel ด้วย

**สิ่งที่แก้ (`ElfBuddy.py`)**
1. `png_dims()` อ่าน IHDR → `frame()` = ท่าที่กว้างที่สุด (sleep 456×430) / step ตั้ง
   `place_window()` ครั้งเดียวใน constructor (และตอนผู้ใช้เปลี่ยน Size เอง)
2. `show()` เลิกแตะ geometry → เรียก `draw()` วางรูปในกรอบคงที่ กลางแนวนอน เท้าติดขอบล่าง
3. `canvas.pack(fill="both", expand=True)` + `root.configure(bg=bg)`
4. ของแถมที่เจอ: `apply_flip()` เรียก `canvas.scale("buddy", 0, 0, w, 0, -1, 1)` ซึ่งผิด
   จำนวน argument (`TclError: wrong # args`) และ Tk ไม่ mirror image item อยู่แล้ว
   = `rotate=on` **ไม่เคยทำงานจริง** (โดน try/except กลืน) → เปลี่ยนไป flip ตัว
   PhotoImage ด้วย `photo copy -from` ทีละคอลัมน์ + cache (228 คอลัมน์ 0.063 s,
   456 คอลัมน์ 0.461 s) และเรียกเฉพาะทิศที่เปลี่ยน (`set_dir`)
   5. `hit()` ให้คลิก/ล้อเมาส์ทำงานเฉพาะบนbbox ของน้อง เพราะกรอบกว้างกว่ารูป
6. `--quit`: เดิม `taskkill /T /F` หักเดียว → `elfbuddy.pid` ค้าง ครั้งต่อไปอาจ kill
   PID ที่กลายเป็นโปรแกรมอื่น → เช็ค `tasklist`, ส่ง WM_CLOSE ก่อน, รอ 2 s ค่อยบังคับ,
   ลบ pid เสมอ (ทดสอบ: pid ปลอม 999999 → "was not running", ลบไฟล์, exit 0)

**ผลตรวจ:** `tests_elfbuddy.py` **173 checks ALL PASSED** (+14 ข้อกันพังกลับ: show() ห้ามมี
`geometry("%dx%d"`, place_window เรียกจาก constructor, pack fill, root.configure,
ไม่มี canvas.scale, set_dir เดียว, hit() มีจริง, png_dims, กรอบ medium=228/small=152)
และ `live_probe.py` (รันจริง 21 s, xdotool ขยับเมาส์+คลิก+ล้อ): ขนาดหน้าต่างคงที่ 1 ค่า,
พิกเซลที่ยังไม่ได้ทาสีรอบนอก = 0, `--quit` ลบ pid ไฟล์หมด

**ยังไม่ได้พิสูจน์บน Windows จริง** — ผมพิสูจน์ว่า *กลไก* ที่ทำให้แถบดำหายไป (ไม่ resize
อีกเลย)ด้วยการวัดจาก Tk จริงบน Xvfb ไม่ใช่การเดา แต่หน้าจอ Windows จริงยังต้องผู้ใช้ยืนยัน

## 9. ปุ่ม "Check for update" + log ที่ผู้ใช้เห็นได้ (ของเพิ่มรุ่น 1.1.0)

**คำขอ:** ในแอปต้องมีปุ่มเช็กอัปเดตที่ *รู้สึกว่า* noticing การแก้/เพิ่มไฟล์ของตัวแอปเอง
และมี log ให้อ่าน

**ข้อจำกัดที่ต้องพูดตรง ๆ:** ElfBuddy.py ไม่มีโค้ดเน็ตเลย (grep: ไม่มี socket / urllib /
http.client / requests / ftplib / smtplib) และเราไม่มีเซิร์ฟเวอร์แจกไฟล์ → ปุ่มนี้จึง
**ดาวน์โหลดไม่ได้** ความหมายที่ทำจริงคือ *"ไฟล์ในโฟลเดอร์นี้เปลี่ยนจากฐานที่จำไว้รอบก่อนหรือยัง"*
ผู้ใช้ได้ไฟล์ใหม่มาจากไหนก็ copy ทับในโฟลเดอร์ แล้วกดปุ่ม

**กลไก**
| ส่วน | ทำอะไร |
|---|---|
| `pack_files(base)` | เดินโฟลเดอร์เอา ElfBuddy.py, settings.txt, manifest.json, run.bat, README.txt, `poses/*.png`, `animations/*.gif` (แยก **ไม่รวม** elfbuddy.log / elfbuddy_state.json / elfbuddy.pid / __pycache__ / pointers เพราะจะ loop หรือไม่ใช่ข้อมูลแอป) |
| `light_signature()` | เช็กถูก: `(size, mtime)` ต่อไฟล์ ใช้ทุก 3 วินาที |
| `fingerprint()` | sha256 + ขนาด ต่อไฟล์ เรียกเฉพาะเมื่อ signature ขยับ |
| `elfbuddy_state.json` | ฐาน (`version`, `baseline`, `last_check`) — ลบเพื่อเริ่มใหม่ |
| `elfbuddy.log` | บรรทัดมีเวลา, ตัดเหลือ 120 KB ล่าสุด, ปิดได้ด้วย `logfile=off` |
| `check_for_update(base=HERE, quiet=)` | เทฐาน → report + `needs_restart` + key ที่เปลี่ยน และ **บันทึกฐานใหม่เสมอ** (quiet ปิดแค่ log) |
| `Buddy.watch_poll` | โพลทุก `WATCH_MS=3000` บน root รัน **แม้ปิดหน้าต่าง panel อยู่** |
| `Buddy.check_disk(auto=)` | ถ้า `ElfBuddy.py` เปลี่ยน → ห้าม auto-apply (โค้ดที่รันคือโค้ดเก่า) บอกให้ restart; ไม่งั้น `reload_pack()` |
| `Buddy.note_self_write()` | หลัง `save_settings()` จากเมนู อัปเดต signature เพื่อไม่ให้ log เด้ง "ผู้ใช้แก้ไฟล์" ทั้งที่โปรแกรมเขียนเอง |
| `Panel` (Toplevel 700x470) | ปุ่ม Check for update / Apply / Log folder / Clear / Quit + สถานะ + บรรทัด `last check … | 20 files watched | log: elfbuddy.log` + Text ที่ scroll ได้ |
| เข้าถึง | เมนูคลิกขวา "Control panel (update + log)", `--panel`, หรือ `panel=on` ใน settings; CLI `--check-update` |

**สิ่งที่วัดจริงบน Xvfb (zip สุดท้าย 4,573,135 B)**
- startup: `START → WATCH: checking this folder every 3 s → UPDATE CHECK: First run: recorded a baseline of 19 files → hashed in 3 ms`
- วาง `poses/surprise.png` + แก้ `size=medium→xsmall` ตอนรันอยู่ (ปิด panel ด้วย) → log ภายใน ≤3 s: `WATCH: … changed on disk` ×2, `WATCH: applying … automatically`, `RELOAD: …` และฐานโตเป็น 20 ไฟล์
- กดปุ่มใน panel → `PANEL: Check for update pressed` + `Up to date - 19 files match the baseline (last check …)`
- แก้ไฟล์ให้ **ความยาวเท่าเดิม** (medium→xsmall) → report เขียนตรง ๆ ว่า `modified settings.txt (same size, contents differ)` (ไม่อ้างว่า "811 -> 811 bytes")
- สกรีนช็อตอ่านกลับจริง: ปุ่ม 5 ปุ่มไม่ถูกตัด (เคยตัดที่ 560 และ 660 px → กว้าง 700 px), สถานะสีเขียว `1 file(s) changed - applied automatically`
- ของเดิมไม่พัง: `live_probe.py` ยังเห็นขนาดหน้าต่าง **1 ค่า {(228, 215)}** และกรอบ 12 ช็อตมี ขวา/ล่างดำ 0 ช็อต; `--selftest` = `SELFTEST OK … canvas=228x215`
- `tests_elfbuddy.py` = **222 checks ALL PASSED** (+49 จาก 173) รวมถึงกัน panel ที่สร้างตอน apply patch, รายงาน first-run แบบ phantom, และ assert ว่าโค้ดยังไม่มีเน็ต

**ยังพิสูจน์ไม่ได้ใน sandbox:** พฤติกรรม Windows จริง (`os.startfile` เปิด Explorer, `-transparentcolor`
กับหน้าต่าง Toplevel ของ panel, SmartScreen) — ต้องผู้ใช้กดจริงบนเครื่อง

## 10. รวมเป็นไฟล์ .exe เดียว (รุ่น 1.2.0)

**คำขอ:** รวมข้อมูลไฟล์เป็นโปรแกรมแบบ exe (แบบ CursorBuddy.exe)

**ปัญหาทางเทคนิค:** PyInstaller/Nuitka **cross-build ไม่ได้** — ต้องรันบน Windows จริง
sandbox นี้เป็น Linux ไม่มี wine (`apt` ไม่มี package wine64/mingw) → จะ build .exe จากที่นี่
ได้ด้วยวิธีเดียวคือ **อย่าใช้ Python bundle** แต่ใช้ launcher ที่ cross-compile ได้
ซึ่งเครื่องนี้มี **Go 1.24.4** และ Go ข้ามไป `GOOS=windows GOARCH=amd64` ได้เลย

**สิ่งที่ทำ = single-file self-extracting launcher**
- ดาวน์โหลด CPython for Windows แบบ **python-build-standalone** (`cpython-3.12.16+20261215-x86_64-pc-windows-msvc_install_only.tar.gz`, 47.6 MB) — มี `_tkinter.pyd`, `tcl86t.dll`, `tk86t.dll`, `Lib/tkinter`, `tcl/tk8.6` ครบ (ตัว embeddable ของ python.org **ไม่มี Tk** จึงใช้ไม่ได้)
- เล็มเหลือ **40 MB**: ตัด `include/ libs/ *.pdb Lib/test Lib/idlelib Lib/turtledemo Lib/ensurepip Lib/lib2to3 site-packages/pip tcl/tix8.4.3 tcl/nmake *.lib` และ extension ที่ไม่ใช้ (`sqlite3`, `_ssl/libssl`, `_msi`, `_wmi`, `*_test*`) — **เก็บ Tk ไว้ครบ**
- `launcher.go` (~250 บรรทัด) ฝัง payload เป็น `//go:embed payload.tar.gz` แล้ว:
  1. เลือก home = โฟลเดอร์ของ exe (ทดสอบ write ได้) ไม่งั้น fallback `%LOCALAPPDATA%\ElfBuddy` + เขียน log บอก
  2. แตก payload ครั้งแรก/เมื่อ bundle version เปลี่ยน — `runtime/**` = ของเรา (ทับได้), ไฟล์แอป = ของผู้ใช้ (**สร้างเมื่อไม่มีเท่านั้น ไม่ทับ**)
  3. set `TCL_LIBRARY` / `TK_LIBRARY` / `PATH` (tree ที่ถูกย้ายต้องบอกทาง Tcl/Tk)
  4. เลือก `pythonw.exe` (ไม่มี console) เป็นดีฟอลต์, `python.exe` เมื่อ args เป็นกลุ่มข้อความ (`--check-update --selftest --version --sheet --quit --help`)
  5. จับ stdout/stderr ของ child → ถ้า program ตายแบบไม่มี terminal ให้เขียนลง `elfbuddy.log` เป็น `RUNTIME: …` (ไม่หายเงียบ)
  6. ถ้าเตรียมไฟล์ไม่ทัน → MessageBoxW ผ่าน `syscall.NewLazyDLL("user32.dll")` (ไม่ต้องใช้ cgo)
- ฝั่งแอปเพิ่ม: `EXE_KEY="ElfBuddy.exe"` ถูกนับใน `pack_files()` → **วาง exe ใหม่ทับแล้วปุ่ม Check for update เห็น** และ `needs_restart=True` (โค้ดที่รันคือ build เก่า) + log บรรทัด "quit the elf and double-click the new ElfBuddy.exe", `--version`, START บอก `build=single-file exe|folder`, `run.bat` เรียก exe ก่อนถ้ามี
- `build_pack.py` เขียนใหม่: รายชื่อไฟล์ใน zip = สแกนจากโฟลเดอร์ (ORDER ก่อน แล้วตามด้วยที่มีจริง) + assert ว่า zip == โฟลเดอร์ + **เทียบ byte ของ ElfBuddy.exe ที่แตกจาก zip** — ตัวนี้จับได้จริงว่า exe หลุดจาก zip ตอนรันครั้งแรก (ตรงกับที่เคยอดีต cursors หาย)

**ผลที่วัดได้**
- `dist/ElfBuddy.exe` = **18,201,088 bytes**, `file` บอก `PE32+ executable for MS Windows 6.01 (GUI), x86-64, 8 sections`, มี stamp `elfbuddy-1.2.0-win64` ในเนื้อ
- payload parity: ไฟล์แอปใน tar = **27 ไฟล์ == 27 ไฟล์ในโฟลเดอร์** (`ElfBuddy.py, settings.txt, manifest.json, README.txt, run.bat, sheet.png, pointers.png, poses/12, animations/2, pointers/6`) และ hash ตรงกัน
- `exe/test_launcher.sh` (build launcher ตัวเดียวกัน + runtime ปลอมบน linux แล้วรัน**ของจริง**) → **LAUNCHER TESTS PASSED** 17 ข้อ: แตกไฟล์แล้ว `SELFTEST OK`, marker `.elfbuddy_bundle`, แก้ settings.txt/วาง pose เองแล้ว**ไม่ถูกทับ**ตอน version bump, `--version` วิ่งผ่าน python.exe, interpreter พัง → ข้อความ reaches `elfbuddy.log` + rc!=0, โฟลเดอร์ read-only → ใช้ LOCALAPPDATA และ**ไม่เขียนอะไรลงในโฟลเดอร์อ่านอย่างเดียว**
- `tests_elfbuddy.py` = **231 checks ALL PASSED** (+ exe watched / replaced → needs restart / `--version` / run.bat prefers exe)
- zip สุดท้าย **28 entries, 21,548,964 bytes**; แยกทดสอบใน /tmp: `--version` → `ElfBuddy 1.2.0 (single-file exe)`, `--selftest` → `SELFTEST OK … version=1.2.0 canvas=228x215`, baseline 20 ไฟล์ (มี exe), `--check-update` หลังทับ exe → `modified ElfBuddy.exe (18201088 -> 18201105 bytes)` + `needs restart: True`, hash 18 MB ใช้ ~22 ms

**ยังพิสูจน์ไม่ได้บน Windows จริง:** ตัว .exe ยังไม่เคยถูก execute บน Windows (cross-compile อย่างเดียว) — ความเสี่ยงคือ runtime ที่เล็มไว้ อาจมีโมดูลที่ Tk ต้องใช้ตอน start ที่ผมตัดทิ้ง, และ SmartScreen กับไฟล์ unsigned → ต้องผู้ใช้ดับเบิลคลิกยืนยัน

## 11. v1.3.0 — ท่าจากเมาส์ต้อง "จริง" (Jiggle) + docs ต้องพูดเท่าที่โค้ดทำ

**จุดเริ่มต้น (คำขอของผู้ใช้):** README สัญญาว่า "ส่ายเมาส์ → nuzzle / เขย่าแรง → dizzy"
แต่ `grep -n "bump(" ElfBuddy.py` พิสูจน์ว่า **nuzzle, dizzy, gift ไม่เคยถูกเรียกจากอะไรเลย**
(มีแค่ cheer/jump/roll/push/wake/hello) → ผิดกฎของแพ็กนี้: ห้ามบอกว่าทำได้ถ้าโค้ดไม่มี
สองทางออก: ลบข้อความทิ้ง หรือทำให้จริง → ทำจริง (ผู้ใช้เลือกทั้งสองข้อ)

**`class Jiggle` (วางก่อน `class Buddy`)** — hysteresis เพื่อไม่ให้เลื่อนเมาส์ทางยาว ๆ แล้วน้องมึน
- ฟิลด์: `leg_px=12.0`, `window=0.9` (วินาที), `wiggle=3`, `shake=5`, `travel=260.0`
- `add(now, dx)` รับ **delta แบบมีเครื่องหมาย** ทุก tick (30 ms): บันทึกทิศ, นับ "กลับทิศ"
  เมื่อ pointer ย้อนจากจุดที่ไกลสุดครบ `leg_px` ขึ้นไป (12 px) → ขาสั้นๆ/สั่นที่ขอบจอไม่นับ
- `classify()`: `n>=5` → 2 (dizzy) | `n>=3 และระยะรวม>=260` → 2 | `n>=3` → 1 (nuzzle) | ไม่งั้น 0
- reversal ค่อย ๆ หมดอายุเมื่อพ้น `window` → เขย่าครั้งเดียวไม่เล่นซ้ำสิบครั้ง (cooldown 1.2/1.6 s ใน `step()`)
- วัดแยกชิ้น: straight sweep ±320 px → `{0}`, ขอบจอ ±3 px → `{0}`, ออก-กลับรอบเดียว → `{0}`,
  เฉพาะแนวตั้ง → `{0}`, ส่ายจริง → `1`, เขย่าจริง → `2`
- **ไม่พึ่งปุ่มเมาส์** → nuzzle/dizzy ใช้ได้ทั้ง Windows/Linux/macOS (ต่างจาก cheer/push/gift ที่ใช้
  `user32.GetAsyncKeyState` = Windows เท่านั้น, `jump` ยังได้เมื่อดับเบิลคลิกที่ตัวน้อง)

**`gift` ของจริง:** `Buddy.HOLD_SECS = 1.2`, `Buddy.HOLD_LOCK = 6.0` → `down and dx <= 2` ต่อเนื่อง
~1.2 s (นับผ่าน `hold_since`) และกันรัว 6 s/ครั้ง
**`run` ให้ต่างจาก `walk` จริง:** `bob_period(state)` → 5 ตอนวิ่ง / 8 ตอนเดิน (รูปเดียวกันแต่โยกถี่ขึ้น)

**บั๊กที่เจอระหว่างตรวจ (ของจริง ไม่ใช่จากโค้ดที่เพิ่งเขียน):** `self.bob = 0.0` แล้ว
`self.bob = -self.bob` — ใน python `-0.0 == 0.0` ค่าจึงไม่สลับเครื่องหมาย น้องเลย **โยกลงทางเดียว
ทุก tick = ไถลออกนอกกรอบ ~50 px ต่อ 200 tick** (กรอบสูง 215 px) → แก้เป็น
`self.bob = -self.bob if self.bob else 1.0` วัด bbox จริง: เก่า drift ต่อเนื่อง, ใหม่
`(44,0,184,215) -> (44,2,184,217)` = สุทธิ +2 px ยังอยู่ในกรอบ

**พิสูจน์ด้วย pointer จริง:** `live_sway_probe.py` ใต้ Xvfb สร้าง `Buddy` จริง + `xdotool mousemove_relative`
**และ pump Tk (`root.update()`) ระหว่างทุกขั้น** — ถ้า `time.sleep` อย่างเดียว Tk ไม่ tick = ได้ 0 trick
(ลองแล้วล้มทั้งสองเคส) ผล: `TRICK: nuzzle`, `TRICK: dizzy`, `TRICK: gift` และ sweep ยาวตรง 320 px
เพิ่มบรรทัด TRICK = 0 → `LIVE SWAY PROBE PASSED`

**docs/manifest ให้ตรงกับตัวเลขในโค้ด** (`patch_triggers_docs.py`)
- README ทั้งสองภาษาเขียนตารางทริกเกอร์ใหม่ citing ค่าที่วัดจริง: >3 px = walk, >26 px/tick
  (~870 px/s) = run, กลับทิศ ≥3 ครั้ง/0.9 s แต่ละขา ≥12 px = nuzzle, ≥5 ครั้ง (หรือ ≥3 ครั้ง
  + ระยะรวม ≥260 px) = dizzy, กดค้างไม่ขยับ ~1.2 s = gift, พร้อมหมายเหตุว่าท่ากดปุ่ม = Windows only
  และ **การเลื่อนเมาส์ทางยาวไม่ทำให้น้องมึน** เพราะต้องมีการกลับทิศจริง
- ระหว่างตรวจเจอบั๊กการจัดหน้าใน README (ของเดิมค้างมาจาก patch รอบก่อน): หัวข้อ
  "เรื่องขอบดำด้านขวา / The black band on the right" ถูกลอยตัว เพราะบล็อก .exe แทรกกลางหัวข้อ
  กับย่อหน้าของตัวเอง → ย้ายบล็อก .exe ขึ้นไปก่อนหัวข้อทั้งสองภาษา (+ แก้คำพิมพ์ผิด
  หน้าจอน้อง → หน้าต่างน้อง) และเพิ่มเทสต์กันการสลับที่นี้
- `manifest.json`: เขียน `poses.*.trigger` ใหม่ทุกท่า (run/nuzzle/dizzy/gift/cheer/push/roll/hello),
  `trigger_vocabulary_source` อ้าง `step()` + `Jiggle.classify()` และเพิ่มบล็อก **`detection`**
  (`poll_ms, walk, run, sit, lie_and_sleep, nuzzle, dizzy, gift, cooldown, tested_by, log_lines`)
  เพื่อให้อ่านเกณฑ์ได้จากไฟล์เดียว
- `VERSION` 1.2.0 → **1.3.0** (เทสต์เทียบด้วย semver regex + cross-check manifest ไม่ hard-code ค่า)

**เพิ่มใน `tests_elfbuddy.py` → 353 checks ALL PASSED**
- บล็อก sway: ไล่ลำดับ pointer ผ่าน `eb.Jiggle` จริง (เคส 0/1/2, window decay, `reset()`,
  ที่ผูกใน `step()`, cooldown, `HOLD_SECS`), ตรวจว่า README/manifest เขียนตัวเลขเดียวกับโค้ด,
  ตรวจว่าทุกท่าที่ README ชื่อมีอยู่ใน `TRICK_ORDER` จริง
- บล็อก bob: เดิน 40 tick = 5 ครั้ง / วิ่ง = 8, นั่ง = 0, ทุกก้าว 2 px, ไม่มีเครื่องหมายเดิมติดกัน,
  สุทธิเป็น 0 ต่อรอบ, และ **กรอบขนาดคงที่ใส่ทุกท่าที่ทุก size preset** (`_w//step <= fw`, `_h//step <= fh`)

**build / verify อีกรอบ**
- `exe/build_exe.sh` → `ElfBuddy.exe` **18,205,184 bytes**; พิสูจน์ว่าโค้ดใหม่ติดไปด้วยจริง:
  `exe/payload/payload.tar.gz` เป็น **byte-exact block ใน .exe ที่ offset 1,960,928** และ
  sha256 ของ `app/ElfBuddy.py` ใน tar **== ไฟล์ต้นทาง** (`79a6c667…`), `app/README.txt` in tar == on disk,
  manifest in tar = 1.3.0
- **แก้ความแกว่งของ `test_launcher.sh`**: ถ้ารันทีหลัง `build_exe.sh` จะเจอ `build/` ที่ค้างอยู่
  → payload ที่ embed เป็น Windows runtime ตัวจริง launcher บน linux exec ไม่ได้ ล้ม 3 ข้อ
  (ครั้งแรก FAIL, อีก 3 รอบ PASS) → `rm -rf build payload` ก่อน build ของเทสต์ ตอนนี้
  **รันแบบนั้นแล้ว LAUNCHER TESTS PASSED**
- zip = **28 entries, 20.6 MB compressed (21,556,060 B)**; แตกใหม่ใน /tmp: `--version` →
  `ElfBuddy 1.3.0 (single-file exe)`, `--selftest` → `SELFTEST OK states=13 canvas=228x215 version=1.3.0`
  (ขนาดหน้าต่างคงที่ยังไม่พัง), `--check-update` → 20 ไฟล์ baseline up to date

**ยังไม่ได้พิสูจน์บน Windows จริง:** nuzzle/dizzy ทำงานจากตำแหน่ง pointer ล้วน ๆ จึงควรมีพฤติกรรม
เหมือนกันทุก OS แต่ **ยังไม่ได้วัดบน Windows** (ที่นั่น `-transparentcolor` ทำงานคนละแบบกับ X11) ส่วน
cheer/push/gift ยังพึ่ง `GetAsyncKeyState` และ .exe ยังไม่เคยดับเบิลคลิกบนเครื่อง Windows จริง

**ค่าที่ ship จริง (รอบสุดท้ายหลังแก้ `detection.nuzzle/dizzy/gift` ใน manifest แล้ว build ใหม่ทั้งก้อน)**
- `ElfBuddy/ElfBuddy.exe` = **18,205,184 B**, sha256 เริ่มด้วย `0c1d0dd9464255eb`
- `ElfBuddy.zip` = **21,556,142 B / 28 entries** — exe ใน zip == exe บนดิสก์ (byte), `ElfBuddy.py` ใน zip == source
- พิสูจน์ว่าโค้ดใหม่ "อยู่ใน exe ที่วางขาย" ไม่ใช่แค่ในโฟลเดอร์: stream gzip ใน .exe ที่ offset **1,960,928**
  decompress ได้ tar ustar 43,448,320 B → `app/ElfBuddy.py` (30 ไฟล์แอป) **sha == ต้นทาง** (`79a6c667…`),
  `app/README.txt` == บนดิสก์, manifest in tar = 1.3.0 + เกณฑ์ nuzzle ใหม่
- Drive (โฟลเดอร์ "New cursor "): `ElfBuddy.zip` id `1m9Vcfs-sorGhM25RV-ioZYDcCAyT-PBb` → **version 23**,
  21,556,142 B, 07:09:03Z · `ElfBuddy.exe` id `1nY8yiLoWwfMes9j6rsWeKN3hE-6aN9b9` → **version 5**,
  18,205,184 B, 07:09:14Z (ขนาดที่ Drive ตอบกลับ == ไฟล์ต้นทางทุก byte)
- อุบัติเหตุ+แก้: เผลอเรียก `upload_file` (สร้างไฟล์ใหม่) แทน `update_file` → ได้ ElfBuddy.zip ซ้ำ id
  `1odSI22lpIbBC_jLHRGBRochYG1kF6M6g` → ย้ายลง **trash** แล้ว (กู้ได้) คง id เดิมไว้ตามที่ผู้ใช้คุ้นเคย
- `test_launcher.sh` ลบ `payload/` ของตัวเองทุกครั้งที่รัน → อย่าใช้ไฟล์นั้นเป็นหลักฐาน parity ให้ parse
  stream ใน .exe ตรง ๆ (zlib 16+MAX_WBITS) เพราะ tar ที่ build ซ้ำมี header timestamp ต่างกัน
