# INSTALL — ติดตั้งสกิล kuroya ในโปรเจกต์ใดก็ได้

## วิธีที่ 1 — คัดลอกโฟลเดอร์ (แนะนำ)
```bash
mkdir -p /path/to/project/.agents/skills
cp -r .agents/skills/kuroya /path/to/project/.agents/skills/
cd /path/to/project && bash .agents/skills/kuroya/demo.sh
```

## วิธีที่ 2 — จาก zip
```bash
mkdir -p /path/to/project/.agents/skills
unzip kuroya-skill.zip -d /path/to/project/.agents/skills/kuroya
cd /path/to/project && bash .agents/skills/kuroya/install.sh
```

## วิธีที่ 3 — Windows PowerShell
```powershell
New-Item -ItemType Directory -Force "$HOME\proj\.agents\skills" | Out-Null
Copy-Item -Recurse .agents\skills\kuroya "$HOME\proj\.agents\skills\"
cd $HOME\proj
bash .agents/skills/kuroya/install.sh
```

## ตรวจว่าติดตั้งถูก
```bash
ls .agents/skills/kuroya/{SKILL.md,memory.py,code.py,install.sh,go.sh,demo.sh}
```

## ถอนการติดตั้ง
```bash
rm -rf .agents/skills/kuroya .agent
```

## ข้อกำหนดขั้นต่ำ
- `bash` (macOS/Linux/WSL/Git Bash)
- `python3` (สำหรับความจำ — ถ้าไม่มี ยังใช้ไฟล์ข้อความได้)
- `git` ไม่บังคับ (ถ้ามีจะได้ patch/ประวัติ)
