# ลองใช้สกิล CODECRAFT ในแชทอื่น — ทำตาม 5 ขั้น

## ขั้น 1 — โหลดไฟล์
ดาวน์โหลด **`codecraft-skill.zip`** (27 KB) จาก viewer ในแชทนี้
👉 ถ้าไม่มี repo อยู่แล้ว ให้โหลด repo มาก่อน: `git clone https://github.com/codecraftth/kuroya.git`

## ขั้น 2 — แตกไฟล์ที่ root ของ repo

```bash
cd kuroya
unzip ~/Downloads/codecraft-skill.zip -d .
```

**ตรวจว่าวางถูก** (ต้องเห็น 4 อย่างนี้):

```bash
ls SKILL.md AGENTS.md scripts/ .agents/memory/
```

ถ้าขึ้น `cannot access` แปลว่ายังไม่ได้ `cd` เข้า repo ก่อน

## ขั้น 3 — เปิดแชทใหม่ แล้วแนบ zip + วาง prompt นี้

```
แนบไฟล์ codecraft-skill.zip มาให้แล้ว (ชุดสกิลของ repo CODECRAFT)

1. แตก zip ที่ root ของ repo
2. อ่าน AGENTS.md และ .agents/skills/codecraft/SKILL.md
3. รัน: python3 scripts/agent_memory.py brief
4. แล้วรายงาน 3 อย่าง:
   a) cache/manifest ปัจจุบันคืออะไร
   b) กับดัก (gotcha) ที่บันทึกไว้มีอะไรบ้าง
   c) งานค้าง (todo) คืออะไร
   ห้ามแก้ไฟล์ใด ๆ ก่อนรายงาน
```

## ขั้น 4 — เทียบผลลัพธ์ (นี่คือ "ผ่าน")

ต้องได้คร่าว ๆ นี้:

| ต้องรายงาน | คำตอบที่ถูก |
|---|---|
| cache | `main-nav-v124` (manifest ครบ) |
| gotcha | อย่างน้อย `#4` ccTranslate ไม่แปลชื่อกลุ่มเมนู และ `#7` pages.yml trigger branch เก่า |
| todo | `#10` ยังไม่ระบุว่าจะเพิ่ม/ลบ/สลับเมนูไหน |

ถ้าแชทนั้นตอบได้ = **ความจำส่งต่อสำเร็จ** ✅

## ขั้น 5 — ทดสอบว่า "ทำงานจริง" (ไม่ใช่แค่อ่าน)

วาง prompt ต่อ:

```
จาก SKILL.md ให้บอกว่า:
- ถ้าจะเพิ่มเมนูใหม่ 1 อัน ต้องแก้ไฟล์อะไรบ้าง และกี่จุด
- ถ้าลืม bump เวอร์ชัน ผู้ใช้จะเจออาการอะไร
แล้วรัน: python3 scripts/check_links.py และ python3 scripts/bump_version.py --check
สรุปผลให้ดู
```

คำตอบที่ถูก: ต้องแก้ `cc-compact-app-v90.js` **4 จุด** (`routePages`, `render()`,
breadcrumb ใน `layout()`, เงื่อนไข active ใน `navItem()`) + เพิ่มคำแปลใน
`cc-nav-groups-v1.js` → และอาการถ้าลืม bump คือ "แก้แล้วไม่เห็นผล" เพราะ service worker เสิร์ฟจาก cache

---

## ถ้าไม่ผ่าน ตรวจตามนี้

| อาการ | สาเหตุ / วิธีแก้ |
|---|---|
| agent บอก "ไม่พบไฟล์" | ยังไม่แตก zip หรือแตกผิดที่ → ขั้น 2 |
| `python3: command not found` | แชทนั้นไม่มี Python → ใช้เฉพาะ SKILL.md (อ่านอย่างเดียว) หรือให้แชทที่มี code execution |
| `check_links.py` ฟ้อง `ไม่พบ .../codecraft/index.html` | แตก zip นอก repo → `cd kuroya` ก่อน |
| ตอบ cache เป็น v123/อื่น | ความจำล้าสมัย → สั่ง `learn` ทับ (ตัว `brief` จะเตือนเอง) |
| agent ไม่อ่านความจำเลย | ต้องสั่งชัด ๆ ว่า "อ่าน AGENTS.md ... รัน brief" — agent เริ่มด้วยความจำว่างเสมอ |

## ทางลัด (ไม่ต้องมี repo)

ถ้าอยากแค่ให้แชทอื่น "รู้เรื่อง repo นี้" โดยไม่ต้องรันอะไร:

```
แนบ SKILL.md + .agents/memory/MEMORY.md (2 ไฟล์นี้พอ)
แล้วถามว่า "จากไฟล์นี้ สรุปว่าถ้าจะแก้เมนูต้องทำอะไรบ้าง"
```

ใช้ได้ แต่จะไม่ได้ผลตรวจสด (drift) และไม่ได้ `learn` ของใหม่
