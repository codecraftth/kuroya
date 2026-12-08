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

## ติดตั้งให้เสร็จแล้วหยุด (ไม่ถาม)
```bash
bash .agents/skills/onestep/setup.sh          # ตรวจทั้งชุด + ตั้งสิทธิ์รัน + หยุด
bash .agents/skills/onestep/setup.sh --json
```

## อัปเดตสกิลแล้วหยุดทันที (ไม่เริ่มงาน)
```bash
bash .agents/skills/onestep/sync.sh          # อัปเดตเวอร์ชันล่าสุด → จบ
bash .agents/skills/onestep/sync.sh --check  # ดูว่ามีของใหม่ไหม (ไม่แก้อะไร)
bash .agents/skills/onestep/sync.sh --json   # {"status":"updated|up-to-date|...","changed":N}
```

## ทางลัด
| ต้องการ | คำสั่ง |
|---|---|
| ตอบบรรทัดเดียว | `onestep.sh --brief "งาน: ..."` |
| ผล JSON | `onestep.sh --json "งาน: ..."` |
| ตรวจอย่างเดียว | `onestep.py check --syntax-only` |
| จำกัดขอบเขต | `onestep.py review --only src/` |
| สถานะ | `onestep.py brief` |

## ความจำ + โหมดสั้น
```bash
onestep.py brief            # งานค้าง + ทำล่าสุด (เริ่ม session ใหม่ควรรันก่อน)
onestep.py memory           # สรุปความจำตาม tag
onestep.py recall --tag action
onestep.py check --brief    # ผลสั้นบรรทัดเดียว
ONESTEP_BRIEF=1 bash .agents/skills/onestep/onestep.sh "งาน: ..."
```

## ไฟล์ที่สร้าง
`.onestep/TASK.md` · `.onestep/PLAN.md` · `.onestep/REPORT.md` · `.onestep/memory.json` · `.onestep/MEMORY.md` · `.onestep/journal.md` · `.onestep/state.json`
