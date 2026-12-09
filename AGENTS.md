# AGENTS.md — CODECRAFT (repo kuroya)

ไฟล์นี้คือคู่มือสำหรับ AI agent / ผู้พัฒนาที่เข้ามาแก้ repo นี้
อ่านก่อนแตะโค้ด แล้วทำตามข้อตกลงด้านล่าง

> คู่มือแบบละเอียด (ขั้นตอนทีละสเต็ป) อยู่ที่
> [`.agents/skills/onestep/SKILL.md`](.agents/skills/onestep/SKILL.md)

## เริ่มงานทุกครั้ง: อ่านความจำก่อน

```bash
python3 scripts/agent_memory.py brief     # สถานะ repo + ความจำทั้งหมด (~1 หน้าจอ)
python3 scripts/agent_memory.py verify    # รันตรวจแล้วบันทึกผลลงความจำ
```

- ความจำจริงอยู่ที่ `.agents/memory/index.json` (`.agents/memory/MEMORY.md` เป็นสำเนาที่генerate ไว้ให้อ่าน)
- เรียนรู้สิ่งใหม่ระหว่างทำงาน → `python3 scripts/agent_memory.py learn "..." --tag gotcha --key <คำค้น>`
- งานค้างให้ลง `--tag todo` แล้วมา `forget <id>` เมื่อทำเสร็จ
- **ห้ามแก้ `MEMORY.md` มือ** (จะถูกเขียนทับ) — ให้ `learn` เท่านั้น

> ข้อจำกัดที่ต้องรู้: ผม (agent) เริ่ม session ใหม่ด้วยความจำว่าง
> ไฟล์ใน repo คือความจำที่แท้จริง — ถ้าไม่ถูกอ่าน/ไม่ถูกรัน มันจะไม่มีผล
> จึงมี `AGENTS.md` (ตัวชี้ทาง) + `scripts/agent_memory.py brief` (คำสั่งเดียวจบ)

## repo นี้มีอะไร

| ส่วน | รายละเอียด |
|---|---|
| `codecraft/` | **เว็บหลัก CODECRAFT v123** — static site ไม่มี build step, `codecraft/` ต้องเป็น root ของ host |
| `app.py` + `data/` | Streamlit app เล็ก ๆ (Anime Notebook) แยกจากเว็บหลักโดยสิ้นเชิง |
| `scripts/` | เครื่องมือช่วย: ตรวจ asset, bump เวอร์ชัน, เสิร์ฟดูตัวอย่าง, จัดการความจำ agent |
| `.agents/memory/` | ความจำของ agent (facts/gotchas/todos) — อ่านด้วย `agent_memory.py brief` |
| `.github/workflows/pages.yml` | deploy `codecraft/` ขึ้น GitHub Pages |

## กติกาที่ห้ามละเมิด

1. **ห้ามย้าย/ลบไฟล์ใน `codecraft/`** — ทุก path เป็น relative
   (`assets/...`, `sw.js`, `offline-manifest-*.json`) ถ้าย้ายไฟล์ เว็บจะพังทั้งออฟไลน์และ PWA
   ดูเหตุผลใน [`codecraft/docs/FILE-INVENTORY.md`](codecraft/docs/FILE-INVENTORY.md)
2. **ห้ามอัปโหลด `assets/vendor/` (~112 MB WASM) ใหม่ซ้ำ** — มีของจริงอยู่ใน repo แล้ว
3. **แก้โค้ด JS ต้อง bump เวอร์ชัน** (cache name / manifest / สคริปต์ออฟไลน์)
   ไม่เช่นนั้นผู้ใช้จะยังเห็นไฟล์เก่าจาก service worker

   ```bash
   python3 scripts/bump_version.py --slug <ชื่อฟีเจอร์>-v<เลข> --apply
   python3 scripts/bump_version.py --check     # ต้องผ่าน
   ```
4. **ไฟล์เวอร์ชันเก่าไม่ถูกลบ** — `offline-manifest-main-*.json` (90+ ไฟล์)
   และ `*.js` ที่ขึ้นต้นด้วย `cc-*-vNN.js` เป็นประวัติ และถูกอ้างใน `sw.js` / manifest บางจุด
   ห้าม "ทำความสะอาด" ด้วยการลบ
5. **ฟีเจอร์ใหม่ต้องมี CSS/JS เป็นไฟล์แยก** ชื่อมีเลขเวอร์ชัน
   (`cc-<feature>-v<N>.css`, `cc-<feature>-v<N>.js`) แล้วเพิ่ม `<link>`/`<script>`
   ใน `codecraft/index.html` แบบ relative
6. **path ทุกอย่างต้อง relative** — ห้ามใช้ `/assets/...` เพราะเว็บต้องรันได้ทั้ง
   root และ subfolder (`...github.io/kuroya/`)
7. ข้อความ UI เป็นไทยเป็นหลัก และต้องมีคู่ภาษาอังกฤษในพจนานุกรม EN
   (`cc-english-v90.js` / `cc-profile-english-v15.js` / `CC_EN` ใน `v47-en-dict.js`)
   เพราะมีปุ่มสลับ TH/EN

## โครงสร้าง runtime ที่ต้องรู้

- `codecraft/index.html` โหลดสคริปต์ ~57 ไฟล์ตามลำดับ **ลำดับสำคัญมาก**
  (ข้อมูลบทเรียน → engine → UI → ฟีเจอร์ cc-*)
- `assets/packed-main-v1/cc-compact-app-v90.js` = แกนแอป:
  `layout()` (sidebar + topbar), `navItem()`, `render()`, `go()`,
  `routePages`, `routeHash()`, `routeState()`
- `sw.js` = service worker, เก็บ `CURRENT` cache name และรายการ `OLD` (ห้ามลบอันเก่า)
- `assets/packed-main-v1/cc-motion-offline-v123.js` = ตัวเตรียมออฟไลน์
  (fetch `offline-manifest-*.json` + register `sw.js`)
- บทเรียนมาจาก `v41-data.js` (7 บท) + `v41-*`/`v56-*` ที่ `lessons.push(...)`
  รวมกันได้ 43 บท

## ก่อน commit

```bash
python3 scripts/check_links.py        # asset / manifest / sw ครบไหม (ต้องผ่าน)
python3 scripts/bump_version.py --check
python3 -m py_compile scripts/*.py    # ถ้าแก้ script
```

## ดูตัวอย่างในเครื่อง

```bash
python3 scripts/serve_codecraft.py --port 8000   # เปิด http://localhost:8000/
```

เปิด DevTools → Application → Service workers → **Update on reload**
เพื่อไม่ให้ cache ขวางตอนพัฒนา

## Deploy

push ขึ้น branch ที่ `pages.yml` ฟังอยู่ → GitHub Actions publish `codecraft/`
ขึ้น Pages (`Settings → Pages → Source = GitHub Actions`)
ชื่อ environment/URL อยู่ใน log ของ workflow

> **งบพื้นที่: ≤ 25 MB ต่อ session** — ตรวจด้วย `bash scripts/check_budget.sh` ก่อนจบงานทุกครั้ง
> วิธีติดตั้งแบบเบา (2 MB) อยู่ใน [INSTALL.md](INSTALL.md) — ห้ามโคลน `codecraft/assets/vendor` และ `assets/videos`
