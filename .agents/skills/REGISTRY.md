# REGISTRY — สกิลทั้งหมดใน repo นี้

> สร้างอัตโนมัติด้วย `python3 scripts/new_skill.py --refresh` (หรือทุกครั้งที่สร้างสกิลใหม่)
> **ห้ามแก้มือ** — รูปแบบคำสั่งคงที่: clone → cd → bash .agents/skills/<slug>/<script>.sh

- branch ที่ใช้: `arena/57222170-kuroya`
- จำนวนสกิล: 1

| สกิล | สถานะ | สคริปต์ |
|---|---|---|
| `onestep` | ครบ | install.sh, go.sh, demo.sh |

## คำสั่งของแต่ละสกิล

### onestep
```bash
# ทดสอบ + สาธิต + คืนสภาพ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/onestep/demo.sh

# ติดตั้ง + ตรวจ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/onestep/install.sh

# ตั้งงานให้ agent
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/onestep/go.sh "งาน: <ระบุงาน>"
```
