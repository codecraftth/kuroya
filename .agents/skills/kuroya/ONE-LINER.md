# ONE-LINER — คำสั่งของสกิล kuroya (workspace)

สกิลนี้ไม่ผูกกับเว็บ — ใช้ได้กับทุกไฟล์/โฟลเดอร์ใน repo

## 1. แชทใหม่ ยังไม่มีอะไรเลย
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/kuroya/demo.sh
```

## 2. มี repo อยู่แล้ว
```bash
bash .agents/skills/kuroya/demo.sh
```

## 3. ตรวจความพร้อมอย่างเดียว
```bash
bash .agents/skills/kuroya/install.sh
```

## 4. ตั้งงานให้ agent
```bash
bash .agents/skills/kuroya/go.sh "งาน: <ระบุงาน>"
```
แล้วบอก agent:
```text
อ่าน .agents/TASK.md และ .agents/skills/kuroya/SKILL.md แล้วลงมือ,
ทดสอบสิ่งที่แก้, ส่งกลับเป็น git diff (ห้าม push)
```

## 5. ผลลัพธ์แบบเครื่องอ่าน
```bash
bash .agents/skills/kuroya/demo.sh --json
```

## 6. เก็บสิ่งที่เรียนรู้
```bash
python3 scripts/agent_memory.py learn "..." --tag gotcha --key <คำค้น>
python3 scripts/agent_memory.py recall <คำค้น>
```

## 7. ตรวจก่อนส่งงาน
```bash
python3 -m py_compile scripts/*.py
bash -n .agents/skills/kuroya/*.sh
git diff --stat
```

## 8. ส่งงานกลับ
```bash
git diff > /tmp/kuroya-change.patch
```

## 9. นำ patch กลับมาใช้
```bash
git apply --check /tmp/kuroya-change.patch && git apply /tmp/kuroya-change.patch
```

## 10. ล้าง clone ทดสอบ (กัน workspace เกิน budget)
```bash
rm -rf /tmp/kuroya /tmp/*/kuroya
```
