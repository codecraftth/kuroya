# COMMANDS — คำสั่งมาตรฐานของทุกสกิล (รูปแบบเดียวเท่านั้น)

> **กติกากลาง:** ทุกสกิลใน repo นี้ใช้รูปแบบคำสั่งเดียวกันเสมอ
> ทุกครั้งที่ขอยืนยัน/ขอคำสั่ง ต้องตอบในรูปแบบนี้ทันที
>
> ```
> git clone --depth 1 -b <branch> https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/<slug>/<script>.sh
> ```
>
> - `<branch>` = `arena/57222170-kuroya` (branch ที่มีสกิลทั้งหมด; เปลี่ยนเป็น `main` เมื่อ merge แล้ว)
> - `<script>` = `demo.sh` (ทดสอบ+สาธิต+คืนสภาพ) · `install.sh` (ติดตั้ง+ตรวจ) · `go.sh "งาน: …"` (ตั้งงาน)
> - ห้ามใช้ `~/` และห้ามครอบลิงก์แบบ markdown ในคำสั่ง

---

## codecraft — เว็บหลัก (static site ใน codecraft/)

**ทดสอบ+สาธิต (คำสั่งที่ใช้บ่อยสุด)**
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/demo.sh
```

**ติดตั้ง + ตรวจอย่างเดียว**
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/install.sh
```

**ตั้งงานให้ agent ลงมือ**
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/codecraft/go.sh "งาน: เพิ่มเมนู ผลการเรียน ต่อจาก แบบทดสอบและประเมิน"
```

**มี repo อยู่แล้ว (ไม่ต้องโคลน)**
```bash
cd "$(git rev-parse --show-toplevel)" && bash .agents/skills/codecraft/demo.sh
```

---

## anime-notebook — Streamlit app (app.py + data/watchlist.json)

```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/anime-notebook/demo.sh
```

ตั้งงาน:
```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && bash .agents/skills/anime-notebook/go.sh "งาน: เพิ่มช่องกรองตามปีที่ฉาย"
```

---

## สร้างสกิลใหม่ (ให้ได้รูปแบบเดียวกันเสมอ)

```bash
python3 scripts/new_skill.py <slug> --title "<ชื่อ>" --desc "<อธิบาย>" --paths "<ไฟล์1,ไฟล์2>" --required "<ไฟล์ที่ต้องมี>" --pack
```

ตัวอย่าง:
```bash
python3 scripts/new_skill.py portfolio --title "Portfolio" --desc "หน้า portfolio static" --paths "portfolio/index.html" --pack
```

ผลลัพธ์: `.agents/skills/<slug>/` มี `SKILL.md`, `README.md`, `install.sh`, `go.sh`, `demo.sh`, `<slug>.zip`
→ ใช้ได้ทันทีด้วยคำสั่งรูปแบบเดียวกัน:
```bash
… && bash .agents/skills/<slug>/demo.sh
```

---

## ตรวจว่าสกิลทั้งหมดยังใช้ได้ (รันใน repo)

```bash
for s in .agents/skills/*/; do [ -f "$s/install.sh" ] && { echo "== $s"; bash "$s/install.sh" >/dev/null && echo "  ✓ ok" || echo "  ✗ fail"; }; done
```

## สิ่งที่ "คงที่" และสิ่งที่ "เปลี่ยนได้" เมื่อมีสกิลใหม่

| คงที่เสมอ (ห้ามเปลี่ยน) | เปลี่ยนได้ตามสกิล |
|---|---|
| `git clone --depth 1 -b <branch> <repo>.git ./kuroya && cd kuroya && bash` | `<slug>` (ชื่อสกิล) |
| โครงสร้าง `bash .agents/skills/<slug>/<script>.sh` | `<script>` ในชุด `demo.sh` / `install.sh` / `go.sh` |
| ชื่อสคริปต์ 3 ตัวในทุกสกิล | เนื้อใน `SKILL.md`, ไฟล์ที่ตรวจ, งานใน `go.sh` |
| กติกา: ห้าม push, ส่งกลับเป็น `git diff` | ค่า `<branch>` — เปลี่ยนเป็น `main` เมื่อ merge แล้ว |

> ทุกครั้งที่มีสกิลใหม่: `REGISTRY.md` จะถูกสร้างใหม่ให้อัตโนมัติ
> ( ลำดับเดียวกัน, คำสั่ง format เดียวกัน) → ตรวจได้ที่ [REGISTRY.md](REGISTRY.md)

## กติกาเมื่อเขียนสกิลใหม่
1. ชื่อโฟลเดอร์ = slug (a-z0-9-)
2. ต้องมีสคริปต์ครบ 3: `install.sh`, `go.sh`, `demo.sh` + `SKILL.md`
3. `install.sh` ต้อง exit 0 เมื่อพร้อม / exit 1 เมื่อไม่พร้อม พร้อมบอกวิธีแก้
4. `demo.sh` ต้อง **คืนสภาพ repo** (checkout + ลบไฟล์ที่สร้างเอง) และรันเทสซ้ำ
5. ห้าม push — งานที่แก้ให้ส่งกลับเป็น `git diff > /tmp/<slug>-change.patch`
