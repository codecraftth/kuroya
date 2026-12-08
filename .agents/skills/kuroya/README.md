# kuroya — สกิลพกพา (portable skill)

ใช้ได้กับ **โปรเจกต์ใดก็ได้** ไม่ผูกกับเว็บหรือ repo นี้

## ติดตั้งในโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills
cp -r .agents/skills/kuroya /path/to/project/.agents/skills/
cd /path/to/project && bash .agents/skills/kuroya/demo.sh
```

## คำสั่ง
| ทำอะไร | คำสั่ง |
|---|---|
| ตรวจ + ทดสอบ + สร้าง TASK | `bash .agents/skills/kuroya/demo.sh` |
| ตรวจอย่างเดียว | `bash .agents/skills/kuroya/install.sh` |
| ดูบริบท/ความจำ | `python3 .agents/skills/kuroya/memory.py brief` |
| จำสิ่งใหม่ | `python3 .agents/skills/kuroya/memory.py learn "..." --tag gotcha` |
| ค้นความจำ | `python3 .agents/skills/kuroya/memory.py recall <คำ>` |
| วางงาน → พร้อมทำงาน | `bash .agents/skills/kuroya/go.sh "งาน: ..."` (หรือ `echo "งาน" \| bash …`) |
| ดูสภาพโปรเจกต์ | `python3 .agents/skills/kuroya/code.py scan` |
| ทำทุกขั้นเอง (scan+แผน) | `python3 .agents/skills/kuroya/code.py auto` |
| วางแผนงาน | `python3 .agents/skills/kuroya/code.py plan "งาน..."` |
| ตรวจ lint/test | `python3 .agents/skills/kuroya/code.py check` |
| ตรวจ syntax เท่านั้น | `python3 .agents/skills/kuroya/code.py check --syntax-only` |
| ตรวจ diff ก่อนส่ง | `python3 .agents/skills/kuroya/code.py review` |

## ไฟล์ในชุด
```
SKILL.md   วิธีทำงาน (อ่านก่อน)
README.md  ไฟล์นี้
INSTALL.md วิธีติดตั้ง/ถอน
ONE-LINER.md คำสั่งย่อ
memory.py  ความจำของ agent (ไม่ต้องพึ่งไฟล์อื่น)
code.py    ช่วยเขียนโค้ด: scan/plan/check/review
install.sh ตรวจความพร้อม
go.sh      ตั้งงาน → .agent/TASK.md
demo.sh    ทดสอบ+สาธิต+คืนสภาพ
```

## ข้อมูลที่สร้างตอนใช้
`.agent/memory.json` · `.agent/MEMORY.md` · `.agent/journal.md` · `.agent/TASK.md` · `.agent/PLAN.md`
(จะอยู่ในโปรเจกต์ที่คุณใช้สกิล ไม่ปนข้ามโปรเจกต์)
