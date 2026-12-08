# REGISTRY — สกิลทั้งหมดใน repo นี้

> สร้างอัตโนมัติด้วย `python3 scripts/new_skill.py --refresh` (หรือทุกครั้งที่สร้างสกิลใหม่)
> **ห้ามแก้มือ** — รูปแบบคำสั่งคงที่: clone → cd → bash .agents/skills/<slug>/<script>.sh

- branch ที่ใช้: `arena/57222170-kuroya`
- จำนวนสกิล: 3

| สกิล | สถานะ | สคริปต์ |
|---|---|---|
| `anime-notebook` | ครบ | install.sh, go.sh, demo.sh |
| `codecraft` | ครบ | install.sh, go.sh, demo.sh |
| `deploy-notes` | ครบ | install.sh, go.sh, demo.sh |

## คำสั่งของแต่ละสกิล

### anime-notebook
```bash
# ทดสอบ + สาธิต + คืนสภาพ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/anime-notebook/demo.sh

# ติดตั้ง + ตรวจ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/anime-notebook/install.sh

# ตั้งงานให้ agent
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/anime-notebook/go.sh "งาน: <ระบุงาน>"
```

### codecraft
```bash
# ทดสอบ + สาธิต + คืนสภาพ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/demo.sh

# ติดตั้ง + ตรวจ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/install.sh

# ตั้งงานให้ agent
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/go.sh "งาน: <ระบุงาน>"
```

### deploy-notes
```bash
# ทดสอบ + สาธิต + คืนสภาพ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/deploy-notes/demo.sh

# ติดตั้ง + ตรวจ
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/deploy-notes/install.sh

# ตั้งงานให้ agent
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/deploy-notes/go.sh "งาน: <ระบุงาน>"
```
