---
name: kuroya
description: >
  สกิลพกพาสำหรับทำงานกับโปรเจกต์ใดก็ได้ (ไม่ผูกกับเว็บหรือ repo นี้) —
  สำรวจโปรเจกต์, ทำงานกับไฟล์/เอกสาร/สคริปต์อย่างปลอดภัย, จำบริบทข้าม session
  ด้วย memory.py, ตั้งงานให้ agent ด้วย go.sh และส่งงานกลับเป็น patch
---

# SKILL: kuroya (portable workspace skill)

**ใช้ได้กับโปรเจกต์ไหนก็ได้** — คัดลอกโฟลเดอร์ `.agents/skills/kuroya/` ไปวางที่ root
ของโปรเจกต์อื่นแล้วใช้ได้ทันที ไม่ต้องมีไฟล์หรือสคริปต์อื่นของ repo นี้

## 0. ติดตั้ง / ตรวจความพร้อม

```bash
bash .agents/skills/kuroya/demo.sh      # ตรวจ + ทดสอบ + สร้าง .agent/TASK.md
# หรือแค่ตรวจ
bash .agents/skills/kuroya/install.sh
```

## 1. เริ่มงานทุกครั้ง

```bash
python3 .agents/skills/kuroya/memory.py brief   # บริบท + ความจำ + งานปัจจุบัน
git status --short 2>/dev/null                  # ถ้าเป็น git repo
```

## 2. ความจำของ agent (เก็บที่ `.agent/`)

```bash
python3 .agents/skills/kuroya/memory.py learn "ข้อความ" --tag gotcha --key <คำค้น>
python3 .agents/skills/kuroya/memory.py recall <คำค้น>
python3 .agents/skills/kuroya/memory.py forget <id>
python3 .agents/skills/kuroya/memory.py stats
```

- tag: `fact` · `convention` · `gotcha` · `decision` · `command` · `todo`
- เก็บใน `.agent/memory.json` (แหล่งจริง) + `.agent/MEMORY.md` (อ่านง่าย) + `.agent/journal.md`
- ทำงานได้โดยไม่ต้องมี git และไม่ต้องมีสคริปต์อื่น

## 3. ตั้งงานให้ agent

```bash
bash .agents/skills/kuroya/go.sh "งาน: <ระบุงาน>"
```
สร้าง `.agent/TASK.md` → บอก agent: *"อ่าน .agent/TASK.md แล้วลงมือ, ทดสอบ, ส่งกลับเป็น git diff (ห้าม push)"*

## 4. กติกากลาง (ใช้กับทุกโปรเจกต์)

1. **อ่านก่อนแก้** — เปิดไฟล์จริงดูบริบท อย่าเดา
2. **เปลี่ยนให้น้อยที่สุด** — ไม่จัดรูปแบบทั้งไฟล์ ไม่แตะไฟล์นอกขอบเขต
3. **อย่าลบ/ย้ายไฟล์ที่ไม่ได้สั่ง**
4. **ทดสอบสิ่งที่แก้** ก่อนบอกว่าเสร็จ
5. **ห้าม push** — ส่งกลับเป็น patch
6. **บันทึกการเรียนรู้** ลง `.agent/` เพื่อ session ถัดไป

## 5. งานทั่วไปที่ทำได้ทันที

| งาน | วิธี |
|---|---|
| ดูภาพรวมโปรเจกต์ | `git ls-files \| sed 's\|/.*\|\|' \| sort \| uniq -c \| sort -rn` (หรือ `find . -maxdepth 2`) |
| หาไฟล์ | `grep -rli "<คำ>" --exclude-dir=.git .` |
| แก้เอกสาร | แก้ `.md` แล้วตรวจคำสั่ง/ลิงก์ที่อ้างถึง |
| แก้สคริปต์ | รัน `python3 -m py_compile <file>` / `bash -n <file>` + รันจริง 1 ครั้ง |
| ก่อนส่งงาน | `git diff --stat` ต้องเห็นเฉพาะไฟล์ที่ตั้งใจ |

## 6. ส่งงานกลับ

```bash
git diff > /tmp/change.patch
```
รายงาน 4 บรรทัด: แก้อะไร/ไฟล์ไหน · ทดสอบอะไรผ่าน · patch อยู่ที่ไหน · อะไรยังไม่ได้ทำ

## 7. ย้ายไปโปรเจกต์อื่น

```bash
cp -r .agents/skills/kuroya /path/to/other-project/.agents/skills/
cd /path/to/other-project && bash .agents/skills/kuroya/demo.sh
```
สกิลจะเริ่มจำบริบทของโปรเจกต์นั้นใหม่ (ไฟล์ `.agent/` ใหม่) โดยไม่ปนกับโปรเจกต์เดิม
