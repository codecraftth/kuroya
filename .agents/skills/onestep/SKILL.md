---
name: onestep
description: >
  สกิลทำงานเองจนจบ (autopilot) — รับงานจากข้อความบรรทัดเดียว แล้ววางแผนเอง,
  ลงมือแก้, ตรวจ lint/test, ตรวจ diff และส่งกลับเป็น patch พร้อมรายงาน
  ใช้ได้กับทุกโปรเจกต์ (ไม่ผูกกับเว็บหรือ repo ใด) ต้องการแค่ bash + python3
---

# SKILL: onestep — รับงานครั้งเดียว ทำจนจบ

> **อยากเข้าใจสกิลละเอียดก่อนใช้ → อ่าน `SPEC.md`** (สถาปัตยกรรม · ทุกคำสั่ง/flag/exit code ·
> วิธีที่ check/review ตรวจจริง · ข้อจำกัด 8 ข้อที่ทดสอบแล้ว · เกณฑ์ยอมรับ)

## 0. ติดตั้งให้เสร็จ (ไม่ถาม ไม่ง้างาน)
```bash
bash .agents/skills/onestep/setup.sh
```

## 1. เริ่ม (คำสั่งเดียว)
```bash
bash .agents/skills/onestep/onestep.sh "งาน: <งานที่ต้องการ>"
```
ตอบกลับ `✅ พร้อมทำงาน — โหมดทำจนจบ` พร้อมรายชื่อไฟล์ที่เกี่ยวและคำสั่งตรวจ
แล้ว **agent ต้องทำต่อจนจบเองโดยไม่ถามกลับ**

## 1. ลำดับการทำงาน (บังคับ)
1. `python3 .agents/skills/onestep/onestep.py plan` — อ่าน `.onestep/PLAN.md` (ไฟล์ที่เกี่ยว + ขั้นตอน)
2. อ่านไฟล์จริง ระบุจุดที่แก้เป็นบรรทัด → ลงมือ **แก้ให้น้อยที่สุด**
3. `onestep.py check` — ต้องผ่าน (ไม่มี lint/test ก็ตรวจ syntax ให้)
4. `onestep.py review` — ต้องไม่มี ⚠️ (console.log/print/TODO/ไฟล์นอกขอบเขต)
5. `onestep.py done` — ได้ `/tmp/onestep.patch` + `.onestep/REPORT.md`
6. ตอบ 4 บรรทัด: แก้อะไร/ไฟล์ไหน · ทดสอบอะไรผ่าน · patch อยู่ไหน · อะไรยังไม่ได้ทำ

## 2. กติกา
- **ห้ามถามกลับ** ถ้าไม่มีงานให้ทำตามที่ชัดเจนที่สุดแล้วรายงานว่าเลือกทำอะไร
- **ห้าม push** — ส่งกลับเป็น patch เสมอ
- เปลี่ยนให้น้อยที่สุด ไม่จัดรูปแบบทั้งไฟล์ ไม่แตะไฟล์นอกขอบเขต
- ถ้าจำเป็นต้องแก้ไฟล์นอกขอบเขต → หยุดแล้วอธิบายเหตุผลในรายงาน (ไม่ต้องรอถาม)
- บันทึกสิ่งที่เรียนรู้: `onestep.py remember "..." --tag gotcha`

## 3. จดจำการทำงานของตัวเอง (อัตโนมัติ)
ทุกคำสั่ง `plan / check / review / done` จะบันทึกเองว่า "ทำอะไร ผลเป็นอย่างไร" ลง
`.onestep/memory.json` + `.onestep/MEMORY.md` (อ่านง่าย) + `.onestep/journal.md` (ประวัติ)
งานที่ตั้งไว้จะถูกเก็บเป็น `todo` และเปลี่ยนเป็น `todo-done` เมื่อ `done`
→ เริ่ม session ใหม่ให้รัน `onestep.py brief` เพื่อรู้ว่างานค้าง/ทำอะไรไปแล้ว

```bash
onestep.py brief                 # ภาพรวม + งานค้าง + ทำล่าสุด 3 อย่าง
onestep.py memory                # สรุปจำนวนตาม tag + ไฟล์ความจำ
onestep.py remember "..." --tag gotcha
onestep.py recall --tag action   # ดูว่าตัวเองทำอะไรไป
onestep.py todos                 # งานค้าง
onestep.py forget <id>
```
tag: `fact` `convention` `gotcha` `decision` `command` `todo` `todo-done` `action`

## 4. โหมดสั้น (สรุปข้อความ)
เพิ่ม `--brief` ให้คำสั่งไหนก็ได้ หรือตั้ง `ONESTEP_BRIEF=1` (ใช้ได้กับ `onestep.sh` ด้วย)

| ปกติ | โหมดสั้น |
|---|---|
| แผนเต็ม | `แผนแล้ว → .onestep/PLAN.md · ไฟล์: src/app.py` |
| check ทุกไฟล์ | `check: ✅ ผ่าน (2 ไฟล์)` |
| review ยาว | `review: ✅ ไม่พบปัญหา` |
| done | `done: ✅ patch=/tmp/onestep.patch` |

## 5. อัปเดตสกิล (แล้วหยุด)
```bash
bash .agents/skills/onestep/sync.sh          # ดึงเวอร์ชันล่าสุดจาก branch แล้วจบ ไม่เริ่มงาน
bash .agents/skills/onestep/sync.sh --check  # เช็กอย่างเดียว
```
สถานะที่คืน: `updated` · `up-to-date` · `update-available` · `offline` · `not-found`

## 6. คำสั่งทั้งหมด
| ทำอะไร | คำสั่ง |
|---|---|
| รับงาน + วางแผน | `bash .agents/skills/onestep/onestep.sh "งาน: ..."` |
| วางแผนใหม่ | `python3 .agents/skills/onestep/onestep.py plan` |
| ตรวจ lint/test | `onestep.py check` (`--only test`, `--dry-run`, `--syntax-only`) |
| ตรวจ diff | `onestep.py review` (`--only src/` จำกัดขอบเขต) |
| ปิดงาน | `onestep.py done` |
| สถานะ | `onestep.py brief` (`--json`) |
| สรุปความจำ | `onestep.py memory` |
| จำ / ค้น / ลบ | `onestep.py remember "..." --tag gotcha` · `recall [--tag action]` · `forget <id>` |
| งานค้าง | `onestep.py todos` |

ข้อมูลของสกิลอยู่ใน `.onestep/` ของโปรเจกต์ที่ใช้ (ไม่ปนข้ามโปรเจกต์)

## 7. ย้ายไปโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills/onestep && cp -r .agents/skills/onestep /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/onestep/onestep.sh "งาน: ..."
```
