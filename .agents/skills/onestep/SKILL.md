---
name: onestep
description: >
  สกิลทำงานเองจนจบ (autopilot) — รับงานจากข้อความบรรทัดเดียว แล้ววางแผนเอง,
  ลงมือแก้, ตรวจ lint/test, ตรวจ diff และส่งกลับเป็น patch พร้อมรายงาน
  ใช้ได้กับทุกโปรเจกต์ (ไม่ผูกกับเว็บหรือ repo ใด) ต้องการแค่ bash + python3
---

# SKILL: onestep — รับงานครั้งเดียว ทำจนจบ

## 0. เริ่ม (คำสั่งเดียว)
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

## 3. คำสั่งทั้งหมด
| ทำอะไร | คำสั่ง |
|---|---|
| รับงาน + วางแผน | `bash .agents/skills/onestep/onestep.sh "งาน: ..."` |
| วางแผนใหม่ | `python3 .agents/skills/onestep/onestep.py plan` |
| ตรวจ lint/test | `onestep.py check` (`--only test`, `--dry-run`, `--syntax-only`) |
| ตรวจ diff | `onestep.py review` (`--only src/` จำกัดขอบเขต) |
| ปิดงาน | `onestep.py done` |
| สถานะสั้น | `onestep.py brief` (`--json`) |
| ความจำ | `onestep.py remember "..." --tag gotcha` · `recall <คำ>` |

ข้อมูลของสกิลอยู่ใน `.onestep/` ของโปรเจกต์ที่ใช้ (ไม่ปนข้ามโปรเจกต์)

## 4. ย้ายไปโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills && cp -r .agents/skills/onestep /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/onestep/onestep.sh "งาน: ..."
```
