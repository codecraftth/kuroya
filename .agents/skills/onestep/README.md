# onestep — สกิลทำงานเองจนจบ (autopilot)

> `/path/to/project` ในตัวอย่างเป็น placeholder — ใช้พาธจริงของโปรเจกต์คุณ

รับงานจาก **ข้อความบรรทัดเดียว** แล้ววางแผนเอง แก้เอง ตรวจเอง ส่งกลับเป็น patch

```bash
bash .agents/skills/onestep/onestep.sh "งาน: <งานที่ต้องการ>"
```

## อยากเข้าใจละเอียดก่อนใช้
อ่าน [`SPEC.md`](SPEC.md) — สเปกฉบับเต็ม: หลักการ 4 ข้อ · โครงสร้าง 12 ไฟล์ · ทุกคำสั่ง + flag + exit code ·
ด่านตรวจของ check/review · **ข้อจำกัด 8 ข้อที่ทดสอบจริง** · เกณฑ์ยอมรับ

## ทำอะไรได้
- ตั้งงาน + วิเคราะห์โปรเจกต์ + หาไฟล์ที่เกี่ยวข้อง → `.onestep/{TASK,PLAN}.md`
- รัน lint/test/typecheck ที่ตรวจพบ (หรือตรวจ syntax ให้ถ้าไม่มี)
- ตรวจ diff ก่อนส่ง (console.log, print, TODO, ไฟล์นอกขอบเขต, ไฟล์เปลี่ยนเยอะเกิน)
- ปิดงาน → `/tmp/onestep.patch` + `.onestep/REPORT.md`

## จดจำการทำงานของตัวเอง
ทุกคำสั่งจะบันทึกอัตโนมัติ → `.onestep/MEMORY.md` + `journal.md`
```bash
python3 .agents/skills/onestep/onestep.py brief     # งานค้าง + ทำล่าสุด
python3 .agents/skills/onestep/onestep.py memory    # สรุปความจำ
python3 .agents/skills/onestep/onestep.py todos     # งานค้าง
python3 .agents/skills/onestep/onestep.py recall --tag action
```

## โหมดสั้น
เติม `--brief` ให้คำสั่งไหนก็ได้ หรือ `ONESTEP_BRIEF=1`

## คำสั่ง
| ทำอะไร | คำสั่ง |
|---|---|
| รับงาน (ครั้งเดียว) | `bash .agents/skills/onestep/onestep.sh "งาน: ..."` |
| รับงานแบบบรรทัดเดียว | `…/onestep.sh --brief "งาน: ..."` |
| สถานะเครื่องอ่าน | `…/onestep.sh --json "งาน: ..."` |
| วางแผนใหม่ | `python3 .agents/skills/onestep/onestep.py plan` |
| ตรวจ lint/test | `onestep.py check` |
| ตรวจ diff | `onestep.py review` |
| ปิดงาน | `onestep.py done` |
| ความจำ | `onestep.py remember "..." --tag gotcha` · `recall <คำ>` |

## ติดตั้งให้เสร็จแล้วหยุด
```bash
bash .agents/skills/onestep/setup.sh
```

## อัปเดตสกิล
```bash
bash .agents/skills/onestep/sync.sh          # อัปเดตแล้วหยุดทันที
bash .agents/skills/onestep/sync.sh --check  # เช็กเฉย ๆ
```

## ติดตั้งในโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills/onestep && cp -r .agents/skills/onestep /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/onestep/demo.sh
```
