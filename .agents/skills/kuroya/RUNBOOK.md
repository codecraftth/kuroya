# RUNBOOK — kuroya (ทุกคำสั่งอยู่ในไฟล์เดียว) ใช้ได้ทุกโปรเจกต์

> คัดลอกโฟลเดอร์ `.agents/skills/kuroya/` ไปที่ root ของโปรเจกต์ใดก็ได้
> ต้องมีแค่ `bash` + `python3` (git ไม่บังคับ)

## 0) ติดตั้ง + พร้อมใช้ (คำสั่งเดียว)
```bash
bash .agents/skills/kuroya/demo.sh
```
ตรวจเครื่องมือ → ทดสอบความจำ → ทดสอบ code.py → สร้าง `.agent/TASK.md`
`--json` = ผลลัพธ์เครื่องอ่าน · `--keep` = เก็บไฟล์ทดสอบไว้

## 1) วางงาน → ได้คำตอบ "พร้อมทำงาน" ทันที (ไม่ถามกลับ)
```bash
bash .agents/skills/kuroya/go.sh "งาน: <ระบุงาน>"
```
- ป้อนงานได้ 3 ทาง: ต่อท้ายคำสั่ง · `echo "งาน..." | bash .agents/skills/kuroya/go.sh` · วางใน `.agent/TASK.md`
- ไม่ใส่อะไรเลย = สำรวจโปรเจกต์แล้วลงมือส่วนที่ชัดเจนที่สุดให้เอง
- ตัวเลือก: `--brief` (บรรทัดเดียวสำหรับวางในแชท) · `--json`
- สร้างให้ครบ: `.agent/TASK.md` + `.agent/PLAN.md` (ไฟล์ที่เกี่ยว + ขั้นตอน + คำสั่งตรวจ)

## 2) ทำงานกับโค้ด (scan → plan → edit → check → review)
```bash
python3 .agents/skills/kuroya/code.py auto            # ทำทุกขั้นเอง: scan + งาน + ไฟล์ + แผน
python3 .agents/skills/kuroya/code.py scan
python3 .agents/skills/kuroya/code.py plan
python3 .agents/skills/kuroya/code.py check
python3 .agents/skills/kuroya/code.py review
```
- `scan` = ภาษาอะไร + มี lint/test อะไรให้รัน
- `plan` = หาไฟล์ที่เกี่ยว + 6 ขั้นตอน → `.agent/PLAN.md` (ไม่ใส่ข้อความ = อ่านงานจาก `.agent/TASK.md`)
- `check` = รัน lint/test/typecheck (ไม่มีก็ตรวจ syntax ไฟล์ py/sh/js/json ให้) · `--only test` · `--dry-run` · `--syntax-only` (ตรวจ syntax เท่านั้น ไม่พึ่งเครื่องมือของเครื่อง) · `--paths a.py b.js`
- ถ้า pytest คืน exit 5/4/3 (ไม่มีเทสต์/ใช้ผิดวิธี) หรือเครื่องมือยังไม่ติดตั้ง → `check` ขึ้น `⚠️` ไม่นับว่าล้ม
- `review` = เตือน `console.log/debugger/print/pdb`, ไฟล์นอกขอบเขต (`--only src/`), ไฟล์เปลี่ยน >400 บรรทัด, TODO ใหม่

## 3) ความจำของ agent
```bash
python3 .agents/skills/kuroya/memory.py brief
python3 .agents/skills/kuroya/memory.py learn "ข้อความ" --tag gotcha --key <คำค้น>
python3 .agents/skills/kuroya/memory.py recall <คำค้น>
python3 .agents/skills/kuroya/memory.py forget <id>
python3 .agents/skills/kuroya/memory.py stats
```
tag: `fact` `convention` `gotcha` `decision` `command` `todo` — เก็บที่ `.agent/`

## 4) ส่งงานกลับ (ห้าม push)
```bash
git diff > /tmp/change.patch
```

## 5) ติดตั้งในโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills && cp -r .agents/skills/kuroya /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/kuroya/demo.sh
```

## ไฟล์ที่สร้างระหว่างใช้
`.agent/TASK.md` · `.agent/PLAN.md` · `.agent/memory.json` · `.agent/MEMORY.md` · `.agent/journal.md`
