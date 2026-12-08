# CODECRAFT — ห้องเรียนเขียนโค้ด (v124)

เว็บหลัก CODECRAFT เวอร์ชัน **v123-new-video** — สื่อเรียนรู้การเขียนโปรแกรม
C, Python, C++, C# และ Java พร้อมแบบฝึกและแบบประเมิน

- **ไฟล์ต้นทาง:** `CODECRAFT-v123-new-video.zip` (Google Drive)
- **Drive File ID:** `12i4mQ-b0Q2U9YxdpGZpB2UxLhNAwmXu8`
- **วันที่ไฟล์:** 2026-11-25
- **คำอธิบาย:** v123 — เพิ่มคลิปวิดีโอบท "ชนิดข้อมูลและตัวแปร" (mp4/webm), mascot พร้อมเสียง, custom video player
- **URL เดิม:** https://bisque-garden-tau.vercel.app/

## เครื่องมือช่วย (จาก root ของ repo)

```bash
python3 scripts/serve_codecraft.py --port 8000   # เปิดดูในเครื่อง (codecraft/ เป็น root)
python3 scripts/check_links.py                   # ตรวจ asset / manifest / sw.js ว่าครบ
python3 scripts/bump_version.py --check          # ตรวจว่า cache+manifest+index ตรงกัน
python3 scripts/bump_version.py --slug <ชื่อ>-v125 --apply   # ออกเวอร์ชันใหม่
```

รายละเอียดขั้นตอนแก้เว็บ (เมนู, บทเรียน, CSS, การ bump เวอร์ชัน)
อยู่ใน [`../AGENTS.md`](../AGENTS.md) และ
[`../.agents/skills/codecraft/SKILL.md`](../.agents/skills/codecraft/SKILL.md)

## เอกสาร

- **[HOSTING.md](HOSTING.md)** — วิธีเอาเว็บขึ้น host (Vercel / Netlify /
  Cloudflare Pages / GitHub Pages / รันเอง)
- **[docs/FILE-INVENTORY.md](docs/FILE-INVENTORY.md)** — บัญชีไฟล์:
  ไฟล์ที่ใช้งานจริง, ไฟล์ประวัติ, ไฟล์ซ้ำ, ไฟล์ vendor ใหญ่

## โครงสร้าง

- `index.html` — หน้าเว็บหลัก
- `classroom-speed-test.html` — หน้าทดสอบความพร้อมห้องเรียน
- `sw.js` — service worker (ออฟไลน์/PWA)
- `offline-manifest-main-video-v123.json` — manifest ปัจจุบัน (v123)
- `offline-manifest-main-*.json` — manifest ประวัติแต่ละเวอร์ชัน (ห้ามย้าย/ลบ
  ดูเหตุผลใน FILE-INVENTORY)
- `assets/css/` — สไตล์ (ธีม graphite + โมดูล cc-*)
- `assets/packed-main-v1/` — สคริปต์หลักของเว็บ (บทเรียน, บัญชี, โปรไฟล์ ฯลฯ)
- `assets/images/`, `assets/fonts/` — รูปภาพและฟอนต์
- `assets/offline/`, `assets/vendor/` — ตัวรันโค้ดออฟไลน์ (Clang / Pyodide WASM)
- `vercel.json` / `netlify.toml` / `_headers` / `.nojekyll` — config สำหรับ host

รวม 636 ไฟล์ (~163 MB — ~112 MB เป็น vendor WASM, ~39 MB เป็นคลิปวิดีโอบทเรียน 4 ไฟล์)

> ⚠️ เว็บนี้ใช้ relative path — host ได้ทั้ง root และ subfolder
> (เช่น GitHub Pages ที่ `...github.io/kuroya/`) แต่ห้ามย้ายไฟล์
> แยกจากโครงสร้าง `codecraft/` โดยไม่แก้โค้ด

## วิธีรัน (ดูตัวอย่าง)

```bash
cd codecraft
python3 -m http.server 8000
# เปิด http://localhost:8000/
```

> โฟลเดอร์นี้อยู่แยกจากแอป Anime Notebook (Streamlit) ที่ root ของ repo
> (`app.py`) ไม่ได้ทับกัน
