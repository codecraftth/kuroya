# INSTALL — วิธีติดตั้งให้ใช้พื้นที่น้อย (เพดาน 25 MB)

> **กติกาใหม่: ทุกงานต้องใช้พื้นที่ไม่เกิน 25 MB ต่อ session**
> ถ้าเกิน โปรเจกต์จะถูกตัดไฟล์ทิ้งตอนบันทึก (snapshot) → งานหาย
> ตัวกันคือ `bash scripts/check_budget.sh` (exit 1 = ยังไม่ผ่าน)

## ทำไมต้องใช้ `--sparse`
repo นี้มีของหนักที่ **ไม่ควรโคลนลง session** — เก็บไว้บน GitHub/Drive อยู่แล้ว:

| ของหนัก | ขนาด | หมายเหตุ |
|---|---|---|
| `codecraft/assets/vendor/` (Clang + Pyodide WASM) | ~149 MB | ห้าม re-upload (กฎ repo) |
| `codecraft/assets/videos/` (คลิปบท variables 4 ไฟล์) | ~38 MB | อยู่บน Drive ด้วย |
| ประวัติ git เต็ม (`--depth 1` ตัดได้) | ~70 MB | อยู่บน GitHub |

## คำสั่งติดตั้งที่แนะนำ (เบาสุด — วัดได้ 2 MB / 191 ไฟล์)
```bash
git clone --depth 1 --filter=blob:none --sparse -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && git sparse-checkout set --no-cone '/*' '!/codecraft/assets' && bash scripts/check_budget.sh
```
- ได้ครบ: `app.py` · `scripts/` · `data/` · `clips/` · `.agents/skills/` · `codecraft/` (ยกเว้น assets)
- ต้องการ asset จริงเมื่อไหร่ค่อยดึงเฉพาะไฟล์:
  ```bash
  cd kuroya && git sparse-checkout add codecraft/assets/css codecraft/assets/fonts
  ```
  (อย่าดึง `codecraft/assets/vendor` และ `codecraft/assets/videos` ทั้งโฟลเดอร์)

## ทางเลือก: โคลนแค่สกิล (เล็กสุด ~350 KB)
```bash
git clone --depth 1 --filter=blob:none --sparse -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya && cd kuroya && git sparse-checkout set .agents/skills && bash .agents/skills/lesson-clip/setup.sh
```

## ตรวจงบทุกครั้งก่อนจบงาน
```bash
bash scripts/check_budget.sh          # ← ต้องขึ้น ✅ อยู่ในงบ
bash scripts/check_budget.sh --json   # {"budget_mb":25,"total_mb":2,"files":191,"ok":true}
```
เกณฑ์: รวม ≤ 25 MB · ไฟล์ ≤ 9,000 · ห้ามมีไฟล์เดียว ≥ 1 MB ที่ไม่ใช่โค้ด/เอกสาร
ถ้าเกิน: ลบของหนัก, เพิ่มใน `.gitignore`, หรือย้ายไป Drive — **ห้าม commit ของหนัก**

## กฎที่ผูกกับงบนี้
- `.clips/` และ `clips/**/frames/` ถูก ignore แล้ว (สร้างใหม่ได้)
- `*.skill.zip`, `assets/vendor/`, `*.mp4`, `*.webm` ห้ามอยู่ใน snapshot
- ไฟล์ส่งมอบให้แพ็กเป็น zip เล็ก ๆ (ไม่กี่ร้อย KB) แล้วอัปโหลด Drive ไม่ต้องเก็บไว้ใน repo
