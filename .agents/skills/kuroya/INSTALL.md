# INSTALL — ติดตั้งสกิล kuroya

## วิธีที่ 1 — มี repo อยู่แล้ว (เร็วสุด)
```bash
cd <repo> && unzip -o .agents/skills/kuroya/kuroya-skill.zip -d . && bash .agents/skills/kuroya/install.sh
```

## วิธีที่ 2 — ยังไม่มี repo
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/install.sh
```

## วิธีที่ 3 — Windows PowerShell
```powershell
Expand-Archive .agents\skills\kuroya\kuroya-skill.zip -DestinationPath . -Force
bash .agents/skills/kuroya/install.sh
```

## ตรวจว่าติดตั้งถูก
```bash
ls AGENTS.md .agents/memory/index.json scripts/agent_memory.py .agents/skills/kuroya/SKILL.md
```

## ถอนการติดตั้ง
```bash
rm -rf .agents/skills/kuroya
```
