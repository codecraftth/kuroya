# COMMANDS — สกิล kuroya (พกพา ใช้ได้ทุกโปรเจกต์)

## ใช้ในโปรเจกต์นี้ (หลังโคลน repo)
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/demo.sh
```

## ย้ายไปโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills
cp -r .agents/skills/kuroya /path/to/project/.agents/skills/
cd /path/to/project && bash .agents/skills/kuroya/demo.sh
```

## หรือจาก zip (ไม่ต้องมี repo)
```bash
mkdir -p .agents/skills && unzip kuroya-skill.zip -d .agents/skills/kuroya && bash .agents/skills/kuroya/demo.sh
```

## คำสั่งหลักของสกิล
| ทำอะไร | คำสั่ง |
|---|---|
| ตรวจ + ทดสอบ + สร้าง TASK | `bash .agents/skills/kuroya/demo.sh` |
| ตรวจอย่างเดียว | `bash .agents/skills/kuroya/install.sh` |
| ตั้งงานให้ agent | `bash .agents/skills/kuroya/go.sh "งาน: ..."` |
| ดูบริบท + ความจำ | `python3 .agents/skills/kuroya/memory.py brief` |
| จำ / ค้น / ลบ | `memory.py learn|recall|forget|stats` |

ข้อมูลที่สร้าง: `.agent/` ในโปรเจกต์ที่ใช้ (ไม่ปนข้ามโปรเจกต์)
