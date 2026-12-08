# ONE-LINER — คำสั่งบรรทัดเดียว (คัดลอกวางได้ทันที)

ทุกบรรทัด **จบในตัว**: โคลน/แตกไฟล์ + ตรวจ + รายงานผล
เลือกบรรทัดเดียวตามสถานการณ์

---

## ⭐ 0.1 ทดสอบ + สาธิตเองในคำสั่งเดียว (ไม่ต้องมีงานก่อน)

```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/demo.sh
```

ทำเองทั้ง 4 ระยะแล้วคืน repo ให้สะอาด:
1. ติดตั้งชุดสกิล + ตรวจความพร้อม
2. เทส: check_links / bump_version --check / memory verify
3. **สาธิตงานจริง**: เพิ่มเมนู "การ์ดความก้าวหน้า" + คำแปล EN → bump → check ซ้ำ → แสดง `git diff`
4. ย้อนกลับ (`git checkout`) + ลบไฟล์ที่สาธิตสร้าง → เทสซ้ำว่ายังผ่าน

เพิ่ม `--keep` ถ้าอยากเก็บตัวอย่างไว้ดู

---

## ⭐ 0. คำสั่งรวมทีเดียว (ติดตั้ง + ตรวจ + ตั้งงาน + บอก agent ว่าต้องทำอะไร)

```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/go.sh "งาน: <ระบุงานที่ต้องการ>"
```

ตัวอย่างจริง:
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/go.sh "เพิ่มเมนู ผลการเรียน ต่อจาก แบบทดสอบและประเมิน"
```

จบแล้วจะได้: repo พร้อม + ชุดสกิลติดตั้ง + check ผ่าน 3 ตัว + ไฟล์ `.agents/TASK.md`
ที่มีงานและกติกากำกับ → agent แชทนั้นอ่านไฟล์เดียวก็ลงมือได้เลย

```text
# ข้อความที่วางต่อจากคำสั่งข้างบน (ให้ agent ทำต่อทันที)
อ่าน .agents/TASK.md, AGENTS.md และ .agents/skills/codecraft/SKILL.md
แล้วลงมือทำตามสูตร, bump เวอร์ชัน, รัน check 3 ตัวให้ผ่าน,
ส่งกลับเป็น git diff (ห้าม push) พร้อมรายงานว่าแก้อะไรบ้าง
```

---

## 1. แชทใหม่ ยังไม่มีอะไรเลย (ใช้บ่อยสุด)

```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/install.sh
```

## 2. มี repo อยู่แล้ว (แตกชุดสกิล + ตรวจ)

```bash
cd "$(git rev-parse --show-toplevel)" && bash .agents/skills/codecraft/install.sh
```

## 3. แบบเงียบ (เอาไว้ให้ agent อ่านผลสั้น ๆ)

```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/install.sh --quiet && echo READY
```

## 4. มีแค่ zip (ไม่มี git) — ดาวน์โหลดจาก Google Drive แล้วติดตั้ง

```bash
mkdir -p ./kuroya && cd ./kuroya && curl -L "https://drive.google.com/uc?export=download&id=1qx-KXh1PgET8InBqzgNuIZZQC9BwlM2x" -o s.zip && python3 -m zipfile -e s.zip . && python3 scripts/agent_memory.py brief
```

> ⚠️ บาง sandbox บล็อกโดเมน Google Drive (curl จะได้ exit 35 / SSL error)
> ถ้าเจอแบบนั้น ใช้บรรทัด **1** (git clone) แทน — zip อยู่ใน repo แล้ว ไม่ต้องโหลด
> หรืออัปโหลด `codecraft-skill.zip` เข้าแชทเป็นไฟล์แนบแล้วรัน:
> ```bash
> mkdir -p ./kuroya && cd ./kuroya && python3 -m zipfile -e /tmp/arena-coding-uploads/codecraft-skill.zip . && python3 scripts/agent_memory.py brief
> ```

## 5. Windows PowerShell (ยังไม่มี repo)

```powershell
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git .\kuroya; cd .\kuroya; bash .agents/skills/codecraft/install.sh
```

> ไม่มี `bash` (Git Bash) ในเครื่อง? ใช้แทน:
> ```powershell
> Expand-Archive .agents\skills\codecraft\codecraft-skill.zip -DestinationPath . -Force; python scripts\agent_memory.py brief
> ```

## 6. ตรวจอย่างเดียว (ไม่ต้องติดตั้ง — repo มีชุดสกิลแล้ว)

```bash
python3 scripts/agent_memory.py brief && python3 scripts/check_links.py && python3 scripts/bump_version.py --check
```

## 7. หลังติดตั้ง: สั่งงานจริง (วางเป็นข้อความ)

```text
งานที่ต้องทำ: <ระบุงาน เช่น เพิ่มเมนู "ผลการเรียน" ต่อจาก "แบบทดสอบและประเมิน">
เงื่อนไข: ทำตามสูตรใน .agents/skills/codecraft/SKILL.md ให้ครบทุกจุด, เพิ่มคำแปล EN,
bump เวอร์ชันด้วย scripts/bump_version.py --apply, รัน check 3 ตัวให้ผ่าน,
แล้วส่งกลับเป็น `git diff` (ห้าม push)
```

## 8. ปิดงาน: เก็บสิ่งที่เรียนรู้ลงความจำ

```bash
python3 scripts/agent_memory.py verify && python3 scripts/agent_memory.py learn "<สิ่งที่เรียนรู้>" --tag gotcha --key <คำค้น>
```

## 9. เปิดดูเว็บในเครื่อง

```bash
python3 scripts/serve_codecraft.py --port 8000
```

## 10. นำ patch จากอีกแชทกลับมาใช้ที่นี่

```bash
git apply --check /tmp/codecraft-change.patch && git apply /tmp/codecraft-change.patch && python3 scripts/check_links.py && python3 scripts/bump_version.py --check
```

---

## ทำไมบรรทัด 1 ใช้ได้เสมอ
`install.sh` จัดการเองทุกอย่าง: หา root ของ repo → แตก `codecraft-skill.zip` →
ตรวจไฟล์ครบ → `agent_memory.py brief` → `check_links` → `bump_version --check`
และถ้าไม่มี `unzip` จะใช้ `python3 -m zipfile` แทน / ถ้าไม่มี python จะบอกให้ทำแบบอ่านอย่างเดียว

**ผลลัพธ์ที่ต้องเห็นท้ายสุด:** `✅ พร้อมทำงาน — cache/manifest ตรงกัน, asset ครบ`
