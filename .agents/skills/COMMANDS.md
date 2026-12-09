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
| อัปเดตสกิล (แล้วหยุด) | `bash .agents/skills/onestep/sync.sh` · `--check` · `--json` |
| ติดตั้งให้เสร็จ + หยุด | `bash .agents/skills/onestep/setup.sh` · `--json` |
| ตรวจความพร้อม | `bash .agents/skills/onestep/install.sh` |
| ทดสอบทั้งวงจร | `bash .agents/skills/onestep/demo.sh` |
| วางแผนใหม่ | `python3 .agents/skills/onestep/onestep.py plan` |
| ตรวจ lint/test/syntax | `python3 .agents/skills/onestep/onestep.py check` |
| ตรวจ diff | `python3 .agents/skills/onestep/onestep.py review` |
| ปิดงาน (patch+report) | `python3 .agents/skills/onestep/onestep.py done` |
| สถานะ + งานค้าง | `python3 .agents/skills/onestep/onestep.py brief` |
| สรุปความจำ | `python3 .agents/skills/onestep/onestep.py memory` |
| ดูสิ่งที่ทำไป | `python3 .agents/skills/onestep/onestep.py recall --tag action` |
| ผลสั้น | เติม `--brief` ทุกคำสั่ง หรือ `ONESTEP_BRIEF=1` |
| ความจำ | `onestep.py remember "..." --tag gotcha` · `recall <คำ>` |

## ใช้กับโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills/onestep && cp -r .agents/skills/onestep /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/onestep/demo.sh
```

## สกิลที่ 2 — lesson-clip (สร้างคลิปบทเรียน CODECRAFT)
```bash
# ติดตั้ง + เช็กการเชื่อมไดรฟ์ (ไม่เชื่อม = เตือน ไม่บล็อก)
bash .agents/skills/lesson-clip/setup.sh

# เริ่มสร้างคลิป 1 บท (เดาบทจากข้อความเอง)
bash .agents/skills/lesson-clip/clip.sh "งาน: สร้างคลิป C บทที่ 11"
bash .agents/skills/lesson-clip/clip.sh --lesson c-11 --brief
```
| ทำอะไร | คำสั่ง |
|---|---|
| เช็กเว็บ+ไดรฟ์ | `bash .agents/skills/lesson-clip/preflight.sh` |
| ดู 30 บท | `python3 .agents/skills/lesson-clip/clip.py lesson --list` |
| แผนของบท | `clip.py plan --lesson c-11` |
| ตรวจ 8 ด่าน | `clip.py lint --lesson c-11 --strict` |
| บันทึกข้อผิดพลาด | `clip.py record --lesson c-11 --result fix --kind timing --issue "..." --fix "..."` |
| ข้อผิดพลาดค้าง | `clip.py brief` |
| แพ็กส่งมอบ | `clip.py pack --lesson c-11` |
| ทดสอบทั้งวงจร | `bash .agents/skills/lesson-clip/demo.sh` |
