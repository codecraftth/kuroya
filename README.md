# CODECRAFT Skill — คู่มือการใช้งาน (สำหรับแชท/agent อื่น)

ชุดนี้ทำให้ agent แชทอื่น "จำ" repo `codecraftth/kuroya` ได้ทันที
โดยไม่ต้องไล่อ่านโค้ด 160 MB เอง

## มีอะไรในกล่อง

```
codecraft-skill/
├── SKILL.md                      ← ตัวสกิล (อ่านก่อนเสมอ)
├── README.md                     ← ไฟล์นี้
├── AGENTS.md                     ← กติกา repo + วงจรความจำ
├── scripts/
│   ├── agent_memory.py           ← ความจำ (brief/learn/recall/forget/verify/stats)
│   ├── check_links.py            ← ตรวจ asset/manifest/service worker
│   ├── bump_version.py           ← ออกเวอร์ชันใหม่ (cache+manifest+index)
│   └── serve_codecraft.py        ← เสิร์ฟดูตัวอย่าง
└── memory/                       ← ความจำที่สกัดไว้แล้ว
    ├── index.json                ← ข้อมูลจริง (ตัวหลัก)
    ├── MEMORY.md                 ← สรุปอ่านง่าย
    └── journal.md                ← ประวัติ
```

## วิธีใช้ในแชทอื่น (3 ขั้น)

**1. วางไฟล์ให้อยู่ที่ root ของ repo**

```bash
unzip codecraft-skill.zip -d /path/to/kuroya   # ทับ/รวมกับของเดิมได้
cd /path/to/kuroya
```

ไฟล์จะไปอยู่ที่ `SKILL.md`, `AGENTS.md`, `scripts/`, `.agents/memory/`

**2. บอก agent ว่า**

> อ่าน `AGENTS.md` และ `.agents/skills/codecraft/SKILL.md` แล้วรัน
> `python3 scripts/agent_memory.py brief` ก่อนเริ่มงาน

**3. ก่อน commit ทุกครั้ง**

```bash
python3 scripts/check_links.py
python3 scripts/bump_version.py --check
```

## ใช้แบบไม่ต้องมี repo (portable)

`agent_memory.py` ตรวจ root ให้เอง:
ถ้าวางไว้ใน `scripts/` → root คือ repo นั้น ถ้าวางเดี่ยว ๆ → root คือโฟลเดอร์ไฟล์
ถ้าไม่มี `codecraft/` จะเข้า "โหมด portable" (ข้ามการตรวจเฉพาะเว็บ แต่ยัง learn/recall ได้)

```bash
mkdir -p myproj/scripts && cp scripts/agent_memory.py myproj/scripts/
mkdir -p myproj/.agents && cp -r memory myproj/.agents/memory
cd myproj && python3 scripts/agent_memory.py brief
```

## คำสั่งที่ใช้บ่อย

| อยากทำ | คำสั่ง |
|---|---|
| เริ่มงาน / ทบทวนความจำ | `python3 scripts/agent_memory.py brief` |
| จำสิ่งใหม่ | `python3 scripts/agent_memory.py learn "..." --tag gotcha --key menu` |
| ค้น | `python3 scripts/agent_memory.py recall menu` |
| ลบ/ปิด todo | `python3 scripts/agent_memory.py forget 10` |
| ตรวจ + บันทึกผล | `python3 scripts/agent_memory.py verify` |
| ดูตัวอย่างเว็บ | `python3 scripts/serve_codecraft.py --port 8000` |

## ข้อจำกัดที่ควรรู้

1. **ความจำ = ไฟล์ใน repo** ไม่ใช่หน่วยความจำของโมเดล — ถ้า agent ไม่อ่าน/ไม่รันคำสั่ง
   ก็ไม่มีผล จึงต้องสั่ง "อ่านความจำก่อน" ทุกครั้ง
2. `brief` จะ**เตือนเมื่อความจำล้าสมัย** เช่น `sw.js` เปลี่ยน cache ไปแล้วแต่ความจำยังเป็น v124
   → ให้ `learn` ทับค่าใหม่ อย่าเชื่อความจำเก่า
3. ถ้า repo ปลายทางมี `scripts/` เป็นของตัวเองอยู่แล้ว ให้ merge ไม่ใช่ทับทั้งโฟลเดอร์
4. ไฟล์เวอร์ชันเก่าใน `codecraft/` **ห้ามลบ** (ดู `AGENTS.md`)
