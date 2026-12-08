# REGISTRY — สกิลทั้งหมดใน repo นี้

> สร้างอัตโนมัติด้วย `python3 scripts/new_skill.py --refresh` (หรือทุกครั้งที่สร้างสกิลใหม่)
> **ห้ามแก้มือ** — รูปแบบคำสั่งคงที่: clone → cd → bash .agents/skills/<slug>/<script>.sh

- branch ที่ใช้: `arena/57222170-kuroya`
- จำนวนสกิล: 1

| สกิล | สถานะ | สคริปต์ |
|---|---|---|
| `kuroya` | ครบ | install.sh, go.sh, demo.sh |

## คำสั่งของแต่ละสกิล

### kuroya
```bash
# ทดสอบ + สาธิต + คืนสภาพ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/demo.sh

# ติดตั้ง + ตรวจ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/install.sh

# ตั้งงานให้ agent
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/go.sh "งาน: <ระบุงาน>"
```
