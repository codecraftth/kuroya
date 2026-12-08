# INSTALL — onestep (สกิลทำงานเองจนจบ)

> `/path/to/project` และ `./kuroya` เป็น **ตัวอย่าง** — แทนที่ด้วยพาธจริงของเครื่องคุณ

## แบบเร็ว (มี repo แล้ว)
```bash
cd kuroya && bash .agents/skills/onestep/demo.sh
```

## แบบไม่มี repo (โคลน + พร้อมรับงาน)
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/onestep/onestep.sh "งาน: <งานที่ต้องการ>"
```

## ใช้กับโปรเจกต์อื่น (คัดลอกโฟลเดอร์)
```bash
mkdir -p /path/to/project/.agents/skills/onestep && cp -r .agents/skills/onestep /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/onestep/demo.sh
```

## จาก zip (ไม่ต้องมี repo)
```bash
mkdir -p .agents/skills/onestep && unzip onestep-skill.zip -d .agents/skills/onestep && bash .agents/skills/onestep/onestep.sh "งาน: ..."
```

## ข้อกำหนดขั้นต่ำ
- `bash` (macOS/Linux/WSL/Git Bash)
- `python3` (จำเป็น)
- `git` ไม่บังคับ — ถ้าไม่มี จะไม่มี patch ให้ส่งกลับ

## ตรวจว่าติดตั้งถูก
```bash
ls .agents/skills/onestep/{SKILL.md,onestep.py,onestep.sh,install.sh,demo.sh}
bash .agents/skills/onestep/install.sh
```

## ถอน
```bash
rm -rf .agents/skills/onestep .onestep
```
