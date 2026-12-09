# COMMANDS — lesson-clip (สกิลเดียวใน repo นี้)

## ติดตั้ง (บรรทัดเดียว)
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/lesson-clip/setup.sh
```

## เริ่มสร้างคลิป (บรรทัดเดียว)
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/lesson-clip/clip.sh "งาน: สร้างคลิป C บทที่ 11"
```

## มี repo อยู่แล้ว
```bash
cd kuroya && bash .agents/skills/lesson-clip/clip.sh --lesson c-11
```

## ทุกคำสั่ง
| ทำอะไร | คำสั่ง |
|---|---|
| ติดตั้ง + เช็กไดรฟ์ | `bash .agents/skills/lesson-clip/setup.sh` · `--json` |
| ตรวจความพร้อม | `bash .agents/skills/lesson-clip/install.sh` |
| ทดสอบทั้งวงจร | `bash .agents/skills/lesson-clip/demo.sh` |
| เช็กเว็บ+ไดรฟ์ | `bash .agents/skills/lesson-clip/preflight.sh` |
| รับงานสร้างคลิป | `bash .agents/skills/lesson-clip/clip.sh "งาน: ..."` · `--lesson c-11` · `--brief` · `--json` |
| ดู 30 บท | `python3 .agents/skills/lesson-clip/clip.py lesson --list` |
| แผนของบท | `python3 .agents/skills/lesson-clip/clip.py plan --lesson c-11` |
| ตรวจ 8 ด่าน | `python3 .agents/skills/lesson-clip/clip.py lint --lesson c-11 --strict` |
| บันทึกข้อผิดพลาด | `python3 .agents/skills/lesson-clip/clip.py record --lesson c-11 --result fix --kind timing --issue "..." --fix "..."` |
| ข้อผิดพลาดค้าง | `python3 .agents/skills/lesson-clip/clip.py brief` |
| แพ็กส่งมอบ | `python3 .agents/skills/lesson-clip/clip.py pack --lesson c-11` |
| งบพื้นที่ 25 MB | `bash scripts/check_budget.sh` |
