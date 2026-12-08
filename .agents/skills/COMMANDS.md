# COMMANDS — รูปแบบคำสั่งมาตรฐาน

ทุกสกิลใช้รูปแบบเดียวกันเสมอ:

```
git clone --depth 1 -b <branch> <repo>.git ./kuroya && cd kuroya && bash .agents/skills/<slug>/<script>.sh
```

## kuroya (workspace skill — ไม่ผูกกับเว็บ)

```bash
# ทดสอบ + สาธิต + คืนสภาพ + สรุปพร้อมใช้
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/demo.sh

# ตรวจความพร้อม
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/install.sh

# ตั้งงานให้ agent
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/go.sh "งาน: <ระบุงาน>"
```

## สร้างสกิลใหม่ (รูปแบบเดียวกัน)
```bash
python3 scripts/new_skill.py <slug> --title "<ชื่อ>" --paths "<ไฟล์>" --pack
```

## สิ่งที่คงที่ / เปลี่ยนได้
| คงที่ | เปลี่ยนได้ |
|---|---|
| โครง `git clone … && cd … && bash .agents/skills/<slug>/<script>.sh` | `<slug>` |
| ชื่อสคริปต์ 3 ตัว: install / go / demo | งานใน `go.sh`, เนื้อ `SKILL.md` |
| กติกา: ห้าม push, ส่งกลับเป็น `git diff` | `<branch>` (เป็น `main` เมื่อ merge) |
