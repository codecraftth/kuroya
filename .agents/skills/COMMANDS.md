# COMMANDS — kuroya (ไฟล์คำสั่งเดียว ครบทุกอย่าง)

## ติดตั้ง + พร้อมใช้ (คำสั่งเดียวจบ)
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/demo.sh
```

## ตั้งงาน + ทำงานกับโค้ด (ชุดเดียว)
```bash
bash .agents/skills/kuroya/go.sh "งาน: <ระบุงาน>"
```

## ตรวจก่อนส่งงาน (ชุดเดียว)
```bash
python3 .agents/skills/kuroya/code.py check && python3 .agents/skills/kuroya/code.py review && git diff > /tmp/change.patch
```

## ใช้กับโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills && cp -r .agents/skills/kuroya /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/kuroya/demo.sh
```

## ทุกคำสั่ง (ตารางเดียว)
| ทำอะไร | คำสั่ง |
|---|---|
| ติดตั้ง/ตรวจ/ทดสอบ/สร้าง TASK | `bash .agents/skills/kuroya/demo.sh` |
| ตรวจอย่างเดียว | `bash .agents/skills/kuroya/install.sh` |
| วางงาน → "พร้อมทำงาน" | `bash .agents/skills/kuroya/go.sh "งาน: ..."` · `--brief` · `--json` |
| ทำทุกขั้นเอง (scan+แผน) | `python3 .agents/skills/kuroya/code.py auto` |
| ดูสภาพโปรเจกต์ | `python3 .agents/skills/kuroya/code.py scan` |
| วางแผน (+หาไฟล์ที่เกี่ยว) | `python3 .agents/skills/kuroya/code.py plan` |
| รัน lint/test | `python3 .agents/skills/kuroya/code.py check` |
| ตรวจ syntax เท่านั้น | `python3 .agents/skills/kuroya/code.py check --syntax-only` |
| ตรวจ diff ก่อนส่ง | `python3 .agents/skills/kuroya/code.py review` |
| ความจำ | `python3 .agents/skills/kuroya/memory.py brief\|learn\|recall\|forget\|stats` |
| ส่งงานกลับ | `git diff > /tmp/change.patch` (ห้าม push) |

> ฉบับเต็มของสกิล: `.agents/skills/kuroya/RUNBOOK.md`
