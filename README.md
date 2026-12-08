# onestep — สกิลทำงานเองจนจบ (autopilot skill)

รับงานจากข้อความบรรทัดเดียว แล้ววางแผนเอง แก้เอง ตรวจเอง ส่งกลับเป็น patch

```bash
bash .agents/skills/onestep/onestep.sh "งาน: <งานที่ต้องการ>"
```

## ทำงานยังไง
1. **รับงาน** → `.onestep/TASK.md` + ตอบ `✅ พร้อมทำงาน`
2. **วางแผน** → `.onestep/PLAN.md` (ไฟล์ที่เกี่ยว + ขั้นตอน + คำสั่งตรวจ)
3. **ลงมือ** → agent แก้ให้น้อยที่สุด เฉพาะไฟล์ในขอบเขต
4. **ตรวจ** → `onestep.py check` (lint/test/typecheck หรือ syntax) + `onestep.py review` (diff)
5. **ปิดงาน** → `onestep.py done` → `/tmp/onestep.patch` + `.onestep/REPORT.md`

## คำสั่ง
| ทำอะไร | คำสั่ง |
|---|---|
| รับงาน | `bash .agents/skills/onestep/onestep.sh "งาน: ..."` |
| บรรทัดเดียว | `…/onestep.sh --brief "งาน: ..."` |
| JSON | `…/onestep.sh --json "งาน: ..."` |
| ตรวจความพร้อม | `bash .agents/skills/onestep/install.sh` |
| ทดสอบทั้งวงจร | `bash .agents/skills/onestep/demo.sh` |
| ตรวจ/ปิดงาน | `python3 .agents/skills/onestep/onestep.py check\|review\|done` |

## ใช้กับโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills/onestep && cp -r .agents/skills/onestep /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/onestep/demo.sh
```

> ต้องการแค่ `bash` + `python3` · ไม่ผูกกับเว็บหรือ repo ใด · ข้อมูลอยู่ใน `.onestep/` ของโปรเจกต์ที่ใช้
