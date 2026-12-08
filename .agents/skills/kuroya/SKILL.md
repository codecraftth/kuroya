---
name: kuroya
description: >
  จัดการ workspace ของ repo kuroya ระดับทั่วไป — อ่านบริบท repo เร็ว ๆ,
  ทำงานกับไฟล์ข้อความ/สคริปต์/เอกสาร, ตรวจความพร้อมก่อนส่งงาน,
  เก็บสิ่งที่เรียนรู้ลงความจำของ agent และสร้าง patch ส่งกลับ
  ไม่ผูกกับเว็บหรือเทคโนโลยีใดเทคโนโลยีหนึ่ง — ใช้ได้กับทุกโฟลเดอร์ใน repo
---

# SKILL: kuroya (workspace skill)

สกิลนี้คือ "วิธีทำงานกับ repo นี้" แบบกลาง ๆ ไม่ใช่คู่มือของเว็บหรือแอปใดแอปหนึ่ง
ใช้เมื่อต้อง: สำรวจ repo, แก้ไฟล์ข้อความ/สคริปต์, เพิ่มเอกสาร, ตรวจความพร้อม,
หรือเตรียม patch ส่งกลับ

## 0. เริ่มงาน (3 คำสั่ง)

```bash
python3 scripts/agent_memory.py brief      # บริบท + ความจำ + สถานะ repo
git status --short && git log --oneline -5 # สถานะงานล่าสุด
git ls-files | head -50                    # ดูว่ามีอะไรใน repo
```

## 1. กติกากลาง (ใช้กับทุกส่วนของ repo)

1. **อ่านก่อนแก้** — เปิดไฟล์จริงดูบริบท อย่าเดาโครงสร้าง
2. **แก้ให้น้อยที่สุด** — เปลี่ยนเฉพาะที่จำเป็น ไม่จัดรูปแบบทั้งไฟล์
3. **อย่าลบไฟล์ที่ไม่ได้สั่ง** และอย่าย้ายไฟล์ (path อาจถูกอ้างที่อื่น)
4. **ทดสอบสิ่งที่แก้** ก่อนบอกว่าเสร็จ (รันสคริปต์/เปิดไฟล์/ตรวจผลลัพธ์)
5. **ห้าม push** — ส่งงานกลับเป็น patch
6. **บันทึกการเรียนรู้** ลง `.agents/memory/` เพื่อให้ session ถัดไปไม่ต้องเริ่มใหม่

## 2. งานที่ทำได้ทันที (ไม่ต้องรู้โครงสร้างเว็บ)

| งาน | วิธี |
|---|---|
| ดูภาพรวม repo | `git ls-files | sed 's|/.*||' | sort | uniq -c | sort -rn` |
| หาไฟล์ที่เกี่ยว | `grep -rli "<คำค้น>" --exclude-dir=.git .` |
| อ่านเอกสารเดิม | `AGENTS.md`, `.agents/memory/MEMORY.md`, `README.md` |
| เพิ่ม/แก้เอกสาร | แก้ `.md` แล้วตรวจลิงก์/คำสั่งที่อ้างถึง |
| แก้สคริปต์ | แก้ใน `scripts/` แล้วรัน `python3 -m py_compile` + รันจริง 1 ครั้ง |
| เพิ่มสกิลใหม่ | `python3 scripts/new_skill.py <slug> --title "..." --paths "..." --pack` |
| ตรวจสถานะ | `python3 scripts/agent_memory.py verify` |

## 3. วงจรทำงาน (ทำทุกครั้ง)

```
brief → เลือกงาน → อ่านไฟล์จริง → แก้ให้น้อยที่สุด → ทดสอบ
      → learn (ถ้าเจอสิ่งใหม่) → git diff > /tmp/kuroya-change.patch → รายงาน
```

ตรวจก่อนส่งงาน:

```bash
python3 -m py_compile scripts/*.py        # ถ้าแก้ python
bash -n .agents/skills/kuroya/*.sh        # ถ้าแก้ shell
git diff --stat                           # ต้องเห็นเฉพาะไฟล์ที่ตั้งใจ
python3 scripts/agent_memory.py verify    # ถ้ามีสคริปต์ตรวจของ repo
```

## 4. ส่งงานกลับ

```bash
git status --short
git diff > /tmp/kuroya-change.patch
wc -l /tmp/kuroya-change.patch
```

รายงาน 4 บรรทัด: แก้อะไร/ไฟล์ไหน · ทดสอบอะไรผ่าน · patch อยู่ที่ไหน · อะไรยังไม่ได้ทำ

## 5. ความจำของ agent

```bash
python3 scripts/agent_memory.py brief
python3 scripts/agent_memory.py learn "..." --tag gotcha|convention|command|todo
python3 scripts/agent_memory.py recall <คำค้น>
```

## 6. นิยามงานเสร็จ

- [ ] อ่านบริบทจริงก่อนแก้ (ไม่เดา)
- [ ] เปลี่ยนน้อยที่สุด ไม่แตะไฟล์นอกขอบเขต
- [ ] ทดสอบแล้ว (คำสั่ง/ไฟล์/ผลลัพธ์)
- [ ] `bash .agents/skills/kuroya/install.sh` ผ่าน
- [ ] ส่ง patch + รายงานครบ 4 ข้อ
