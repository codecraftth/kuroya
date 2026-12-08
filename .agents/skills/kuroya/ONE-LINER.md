# ONE-LINER — คำสั่งย่อของสกิลพกพา kuroya

## ในโปรเจกต์นี้
```bash
bash .agents/skills/kuroya/demo.sh
```

## ในโปรเจกต์อื่น (คัดลอกไปวาง)
```bash
mkdir -p .agents/skills && cp -r /path/to/kuroya/.agents/skills/kuroya .agents/skills/ && bash .agents/skills/kuroya/demo.sh
```

## เริ่มงาน
```bash
python3 .agents/skills/kuroya/memory.py brief
```

## ตั้งงานให้ agent
```bash
bash .agents/skills/kuroya/go.sh "งาน: <ระบุงาน>"
```

## เขียนโค้ด (ครบวงจร)
```bash
python3 .agents/skills/kuroya/code.py scan && python3 .agents/skills/kuroya/code.py plan "งาน: ..."
# แก้โค้ด → แล้ว
python3 .agents/skills/kuroya/code.py check && python3 .agents/skills/kuroya/code.py review
```

## จำ / ค้น
```bash
python3 .agents/skills/kuroya/memory.py learn "..." --tag gotcha --key <คำ>
python3 .agents/skills/kuroya/memory.py recall <คำ>
```

## ส่งงานกลับ
```bash
git diff > /tmp/change.patch
```

## ผลลัพธ์แบบเครื่องอ่าน
```bash
bash .agents/skills/kuroya/demo.sh --json
```
