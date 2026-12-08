# INSTALL — คำสั่งติดตั้งชุดสกิล (คัดลอกวางได้เลย)

> ทุกบล็อกเป็นคำสั่งเดียวจบ: **แตกไฟล์ + ตรวจว่าพร้อม** ทันที
> ถ้าต้องการแค่ให้ agent "เข้าใจ repo" ไม่ต้องติดตั้ง → ใช้แบบ C ใน [COMMAND.md](COMMAND.md)

---

## แบบ 0 — ⭐ แชทที่ยังไม่มีอะไรเลย (ใช้บ่อยที่สุด)

ถ้า agent ฟ้องทำนอง **"~/kuroya doesn't exist / provide project files"**
ให้ส่งบล็อกนี้ไปทั้งก้อน — มันจะสร้างทุกอย่างเองแล้วรายงานผล:

```bash
git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya \
  && cd kuroya \
  && unzip -o .agents/skills/codecraft/codecraft-skill.zip -d . \
  && python3 scripts/agent_memory.py brief \
  && python3 scripts/check_links.py
```

> ⚠️ **ต้องมี `-b arena/57222170-kuroya`** — branch `main` ยังไม่มีชุดสกิล
> (ไฟล์อยู่บน branch ที่ทำงานอยู่) ถ้าโคลน `main` จะเจอ error
> `.agents/skills/codecraft/codecraft-skill.zip: No such file`
>
> ถ้า clone ด้วย branch แล้วแต่ยังไม่เจอไฟล์ ให้ตรวจว่าอยู่ branch ถูก:
> `git branch --show-current && ls .agents/skills/codecraft/`

หมายเหตุ 3 ข้อ (บอก agent ไปด้วยได้เลย):
- ใช้ path **relative** (`./kuroya`) ไม่ใช่ `~` — บาง workspace ไม่มี home dir จริง
- repo หนัก ~230 MB (มี WASM/video) ถ้าโคลนช้าให้ใช้ `--depth 1` ตามด้านบน
- สาขาที่มีชุดสกิล: `arena/57222170-kuroya` (ยังไม่ merge เข้า `main`)

---

## แบบ 1 — มี repo อยู่แล้ว (เร็วสุด, ไม่ต้องโหลดอะไร)

ชุดสกิลถูก commit ไว้ใน repo นี้แล้วที่ `.agents/skills/codecraft/codecraft-skill.zip`

```bash
cd ~/kuroya && unzip -o .agents/skills/codecraft/codecraft-skill.zip -d . && python3 scripts/agent_memory.py brief
```

เปลี่ยน `~/kuroya` เป็นที่อยู่ repo จริงของคุณ

---

## แบบ 2 — ยังไม่มี repo (โคลน + ติดตั้ง รวดเดียว)

```bash
git clone --depth 1 https://github.com/codecraftth/kuroya.git ~/kuroya && cd ~/kuroya && unzip -o .agents/skills/codecraft/codecraft-skill.zip -d . && python3 scripts/agent_memory.py brief
```

---

## แบบ 3 — โหลด zip จาก Google Drive (ไม่ใช้ git)

```bash
mkdir -p ~/kuroya && cd ~/kuroya && curl -L "https://drive.google.com/uc?export=download&id=1qx-KXh1PgET8InBqzgNuIZZQC9BwlM2x" -o skill.zip && unzip -o skill.zip && python3 scripts/agent_memory.py brief
```

> ไฟล์ใหญ่มาก/Google ขึ้นหน้าเตือน → ใช้ `unzip skill.zip` หลังโหลดผ่านเบราว์เซอร์แทน

---

## แบบ 4 — Windows PowerShell

```powershell
cd $HOME\kuroya
Expand-Archive .agents\skills\codecraft\codecraft-skill.zip -DestinationPath . -Force
python scripts\agent_memory.py brief
```

ถ้ายังไม่มี repo:
```powershell
git clone --depth 1 https://github.com/codecraftth/kuroya.git $HOME\kuroya
cd $HOME\kuroya
Expand-Archive .agents\skills\codecraft\codecraft-skill.zip -DestinationPath . -Force
python scripts\agent_memory.py brief
```

---

## แบบ 5 — Android / Termux

```bash
pkg install -y python git unzip
git clone --depth 1 https://github.com/codecraftth/kuroya.git ~/kuroya && cd ~/kuroya && unzip -o .agents/skills/codecraft/codecraft-skill.zip -d . && python3 scripts/agent_memory.py brief
```

---

## หลังติดตั้ง: ข้อความสั่ง agent (วางต่อท้าย)

```text
ติดตั้งชุดสกิลเรียบร้อยแล้ว (unzip ไว้ที่ root repo)
ตอนนี้ให้: (a) อ่าน AGENTS.md และ .agents/skills/codecraft/SKILL.md
(b) รัน python3 scripts/agent_memory.py brief
(c) รายงาน cache/manifest ปัจจุบัน, gotcha, todo — ห้ามแก้โค้ดก่อนรายงาน
```

---

## ตรวจว่าติดตั้งถูก (ต้องเห็นครบ 4)

```bash
ls SKILL.md AGENTS.md scripts/agent_memory.py .agents/memory/index.json
```

ถ้าขึ้น `No such file` → แตก zip ผิดที่ (ต้องอยู่ที่ root repo ไม่ใช่โฟลเดอร์ลูก)

---

## ถอนการติดตั้ง (ไม่ทำลาย repo)

```bash
cd ~/kuroya && rm -rf SKILL.md AGENTS.md TRY-IT.md COMMAND.md \
  scripts/agent_memory.py scripts/check_links.py scripts/bump_version.py scripts/serve_codecraft.py \
  .agents
```

> ⚠️ `scripts/` ใน repo นี้มีแค่ 4 ไฟล์ของชุดสกิล — ถ้า repo ปลายทางมี script อื่น
> อย่าลบทั้งโฟลเดอร์ ให้ลบเฉพาะชื่อไฟล์ข้างบน
