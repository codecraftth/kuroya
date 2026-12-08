---
name: kuroya
description: >
  สกิลพกพาสำหรับทำงานกับโปรเจกต์ใดก็ได้ (ไม่ผูกกับเว็บหรือ repo นี้) —
  ช่วยเขียนโค้ดอย่างเป็นระบบ (scan → plan → edit → check → review),
  สำรวจโปรเจกต์, จำบริบทข้าม session ด้วย memory.py, ตั้งงานให้ agent ด้วย go.sh
  และส่งงานกลับเป็น patch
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

## 2. เขียนโค้ด (scan → plan → edit → check → review)

```bash
python3 .agents/skills/kuroya/code.py auto              # ทำทุกขั้นเอง: สภาพ + งาน + ไฟล์ที่เกี่ยว + แผน
python3 .agents/skills/kuroya/code.py scan              # โปรเจกต์นี้ใช้ภาษาอะไร มี lint/test อะไร
python3 .agents/skills/kuroya/code.py plan "งานที่ต้องทำ"  # หาไฟล์ที่เกี่ยว + ขั้นตอน → .agent/PLAN.md
# ...แก้โค้ด (อ่านไฟล์จริงก่อน, เปลี่ยนให้น้อยที่สุด) ...
python3 .agents/skills/kuroya/code.py check             # รัน lint/test/typecheck (หรือตรวจ syntax ให้)
python3 .agents/skills/kuroya/code.py review            # ตรวจ diff: ไฟล์หลุดขอบเขต / console.log / print / TODO
```

- `check` เลือกคำสั่งเองจาก `package.json` · `Makefile` · `pyproject.toml` · `go.mod` · `Cargo.toml`
  ถ้าโปรเจกต์ไม่มีเลย จะตรวจ syntax ของไฟล์ที่แก้ (`py_compile` / `bash -n` / `node --check` / `json.tool`)
- `check` มี `--syntax-only` (ตรวจ syntax เท่านั้น) และ `--paths <ไฟล์...>` — ผลแน่นอนไม่ขึ้นกับเครื่องมือในเครื่อง
- pytest exit 5 (ไม่มีเทสต์) / 4 / 3 ไม่นับว่าล้ม — ขึ้น `⚠️` แล้วผ่าน
- `review --only src/` = เตือนถ้าไปแก้ไฟล์นอกขอบเขต · `--warn` = เตือนแต่ไม่ทำให้ exit ไม่เป็น 0
- ทุกคำสั่งมี `--json` ให้ต่อ pipeline ได้

## 3. ความจำของ agent (เก็บที่ `.agent/`)

```bash
python3 .agents/skills/kuroya/memory.py learn "ข้อความ" --tag gotcha --key <คำค้น>
python3 .agents/skills/kuroya/memory.py recall <คำค้น>
python3 .agents/skills/kuroya/memory.py forget <id>
python3 .agents/skills/kuroya/memory.py stats
```

- tag: `fact` · `convention` · `gotcha` · `decision` · `command` · `todo`
- เก็บใน `.agent/memory.json` (แหล่งจริง) + `.agent/MEMORY.md` (อ่านง่าย) + `.agent/journal.md`
- ทำงานได้โดยไม่ต้องมี git และไม่ต้องมีสคริปต์อื่น

## 4. ตั้งงานให้ agent

```bash
bash .agents/skills/kuroya/go.sh "งาน: <ระบุงาน>"
echo "งาน..." | bash .agents/skills/kuroya/go.sh        # ทาง stdin
bash .agents/skills/kuroya/go.sh --brief "งาน: ..."      # ตอบบรรทัดเดียว
```
ตอบกลับ `✅ พร้อมทำงาน` พร้อมชื่อไฟล์ที่เกี่ยว — **ไม่ถามกลับ** และไม่ต้องสั่งซ้ำ
สร้าง `.agent/TASK.md` + `.agent/PLAN.md` แล้วลงมือได้เลย

## 5. กติกากลาง (ใช้กับทุกโปรเจกต์)

1. **อ่านก่อนแก้** — เปิดไฟล์จริงดูบริบท อย่าเดา
2. **เปลี่ยนให้น้อยที่สุด** — ไม่จัดรูปแบบทั้งไฟล์ ไม่แตะไฟล์นอกขอบเขต
3. **อย่าลบ/ย้ายไฟล์ที่ไม่ได้สั่ง**
4. **ทดสอบสิ่งที่แก้** ก่อนบอกว่าเสร็จ
5. **ห้าม push** — ส่งกลับเป็น patch
6. **บันทึกการเรียนรู้** ลง `.agent/` เพื่อ session ถัดไป

## 6. งานทั่วไปที่ทำได้ทันที

| งาน | วิธี |
|---|---|
| ดูภาพรวมโปรเจกต์ | `git ls-files \| sed 's\|/.*\|\|' \| sort \| uniq -c \| sort -rn` (หรือ `find . -maxdepth 2`) |
| หาไฟล์ | `grep -rli "<คำ>" --exclude-dir=.git .` |
| แก้เอกสาร | แก้ `.md` แล้วตรวจคำสั่ง/ลิงก์ที่อ้างถึง |
| แก้สคริปต์ | `code.py check` (ตรวจ syntax/lint ให้) + รันจริง 1 ครั้ง |
| ก่อนส่งงาน | `code.py review` ต้องไม่ขึ้น ⚠️ |
| ก่อนส่งงาน | `git diff --stat` ต้องเห็นเฉพาะไฟล์ที่ตั้งใจ |

## 7. ส่งงานกลับ

```bash
git diff > /tmp/change.patch
```
รายงาน 4 บรรทัด: แก้อะไร/ไฟล์ไหน · ทดสอบอะไรผ่าน · patch อยู่ที่ไหน · อะไรยังไม่ได้ทำ

## 8. ย้ายไปโปรเจกต์อื่น

```bash
cp -r .agents/skills/kuroya /path/to/other-project/.agents/skills/
cd /path/to/other-project && bash .agents/skills/kuroya/demo.sh
```
สกิลจะเริ่มจำบริบทของโปรเจกต์นั้นใหม่ (ไฟล์ `.agent/` ใหม่) โดยไม่ปนกับโปรเจกต์เดิม
