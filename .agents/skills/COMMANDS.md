# COMMANDS — onestep (สกิลทำงานเองจนจบ)

## รับงานครั้งเดียว
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/onestep/onestep.sh "งาน: <งานที่ต้องการ>"
```

## มี repo อยู่แล้ว
```bash
cd kuroya && bash .agents/skills/onestep/onestep.sh "งาน: <งานที่ต้องการ>"
```

## ตอบบรรทัดเดียว / JSON
```bash
bash .agents/skills/onestep/onestep.sh --brief "งาน: ..."
bash .agents/skills/onestep/onestep.sh --json  "งาน: ..."
```

## ทุกคำสั่ง
| ทำอะไร | คำสั่ง |
|---|---|
| รับงาน + วางแผน | `bash .agents/skills/onestep/onestep.sh "งาน: ..."` |
| ตรวจความพร้อม | `bash .agents/skills/onestep/install.sh` |
| ทดสอบทั้งวงจร | `bash .agents/skills/onestep/demo.sh` |
| วางแผนใหม่ | `python3 .agents/skills/onestep/onestep.py plan` |
| ตรวจ lint/test/syntax | `python3 .agents/skills/onestep/onestep.py check` |
| ตรวจ diff | `python3 .agents/skills/onestep/onestep.py review` |
| ปิดงาน (patch+report) | `python3 .agents/skills/onestep/onestep.py done` |
| สถานะ | `python3 .agents/skills/onestep/onestep.py brief` |
| ความจำ | `onestep.py remember "..." --tag gotcha` · `recall <คำ>` |

## ใช้กับโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills && cp -r .agents/skills/onestep /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/onestep/demo.sh
```
