# REGISTRY — สกิลใน repo นี้

> **มีสกิลเดียว: `lesson-clip`** (สกิลสร้างคลิปบทเรียน CODECRAFT 30 บท)
> รูปแบบคำสั่งคงที่: clone → cd → bash .agents/skills/<slug>/<script>.sh

- branch ที่ใช้: `arena/57222170-kuroya`
- จำนวนสกิล: 1

| สกิล | สถานะ | สคริปต์ |
|---|---|---|
| `lesson-clip` | ครบ | setup.sh, install.sh, demo.sh, clip.sh, preflight.sh, sync.sh |

## คำสั่งของสกิล

```bash
# ติดตั้ง + เช็กไดรฟ์งาน (ไม่เชื่อม = เตือน ไม่บล็อก)
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/lesson-clip/setup.sh

# ทดสอบทั้งวงจร
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/lesson-clip/demo.sh

# สร้างคลิป 1 บท
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/lesson-clip/clip.sh "งาน: สร้างคลิป C บทที่ 11"
```
