# RUNBOOK — onestep (คำสั่งเดียวจบ)

## เริ่มงาน (ครั้งเดียว ไม่ต้องสั่งซ้ำ)
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/onestep/onestep.sh "งาน: <งานที่ต้องการ>"
```

## หลังรับงาน — agent ทำเองตามลำดับ
```bash
python3 .agents/skills/onestep/onestep.py plan     # อ่านแผน + ไฟล์ที่เกี่ยว
# ...แก้โค้ด...
python3 .agents/skills/onestep/onestep.py check    # lint/test/syntax
python3 .agents/skills/onestep/onestep.py review   # ตรวจ diff
python3 .agents/skills/onestep/onestep.py done     # patch + report
```

## ทางลัด
| ต้องการ | คำสั่ง |
|---|---|
| ตอบบรรทัดเดียว | `onestep.sh --brief "งาน: ..."` |
| ผล JSON | `onestep.sh --json "งาน: ..."` |
| ตรวจอย่างเดียว | `onestep.py check --syntax-only` |
| จำกัดขอบเขต | `onestep.py review --only src/` |
| สถานะ | `onestep.py brief` |

## ไฟล์ที่สร้าง
`.onestep/TASK.md` · `.onestep/PLAN.md` · `.onestep/REPORT.md` · `.onestep/memory.json` · `.onestep/state.json`
