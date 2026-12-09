---
name: lesson-clip
description: >
  สกิลสร้างคลิปบทเรียน CODECRAFT — อ้างอิงเว็บ 30 บท (bisque-garden-tau.vercel.app/#learn)
  และคลิป/SRT ในไดรฟ์งานเป็นแม่แบบสไตล์ การวาง การพูด การสอน · ครั้งแรกพยายามให้ผิดน้อยที่สุด
  ครั้งต่อไปจำข้อผิดพลาดเดิมแล้วแก้ให้ดีขึ้น · เช็กการเชื่อมไดรฟ์ตอนติดตั้ง (ไม่เชื่อม = เตือน)
  ใช้ได้ทุกโปรเจกต์ ต้องการแค่ bash + python3
---

# SKILL: lesson-clip — สร้างคลิปบทเรียนให้ตรงสไตล์ของจริง

> เอกสารคู่กัน: [`STYLE.md`](STYLE.md) (สไตล์/สี/การวาง) · [`CLIP.md`](CLIP.md) (สูตร 9 ขั้น) ·
> [`LINT.md`](LINT.md) (ด่านตรวจ 8 ข้อ) · [`SPEC.md`](SPEC.md) (สเปกเต็ม)

## 0. ติดตั้ง + เช็กไดรฟ์ (คำสั่งเดียว แล้วหยุด)
```bash
bash .agents/skills/lesson-clip/setup.sh
```
- `ready` / `ready-with-warnings` = ใช้ได้
- ถ้ายังไม่เชื่อมไดรฟ์งาน → ขึ้น **⚠️ เตือน** และบอกว่าต้องเชื่อมก่อนสร้างคลิป (ไม่บล็อกการติดตั้ง)

## 1. เริ่มงาน (คำสั่งเดียว)
```bash
bash .agents/skills/lesson-clip/clip.sh "งาน: สร้างคลิป C บทที่ 11"
bash .agents/skills/lesson-clip/clip.sh --lesson c-11
```
เดาบทจากข้อความเอง ("บทที่ 11" → `c-11`) เขียน `.clips/TASK.md` + `.clips/c-11/PLAN.md`
แล้ว agent **ทำต่อจนจบโดยไม่ถามกลับ**

## 2. ลำดับที่ต้องทำ (ห้ามข้าม)
0. `bash .agents/skills/lesson-clip/preflight.sh` — เว็บ + ไดรฟ์ + python
1. `clip.py brief` — อ่านข้อผิดพลาดค้าง **ก่อน**เริ่ม (สำคัญที่สุด)
2. `clip.py plan --lesson c-11` — วัตถุดิบครบ/ขาดอะไร
3. ดูวิดีโอ + สคริปต์/SRT อ้างอิงในไดรฟ์ (วัดความยาว cue จริง)
4. เขียน `script.py` + `build.py` → `cues.json` `lessonXX.en.srt` `narration.en.md` `player.html`
5. `clip.py lint --lesson c-11 --strict` — ไม่ผ่าน = ห้ามส่ง
6. ตรวจด้วยตา 3 จุด (0:00 / กลางเรื่อง / 10 วินาทีสุดท้าย)
7. `clip.py record --lesson c-11 --result ok|fix|fail --kind ... --issue ... --fix ...` ← **บังคับ**
8. `clip.py pack --lesson c-11` → zip ส่งมอบ + วิธีอัปโหลด (ไม่ทับของเดิม)

## 3. กติกาที่ห้ามละเมิด
- **ห้ามเดาเนื้อหาบทเรียน** ถ้ายังไม่เชื่อมไดรฟ์/อ่านสคริปต์จริง
- ตัวอักษรบนจอ + ซับ = อังกฤษเท่านั้น (โหมด EN) · **ไม่ใส่เสียงบรรยาย**
- ตัวละครต้องขยับ ≥ 4 อย่าง: หายใจ · พยักหน้า · กะพริบตา · ปากขยับตาม cue
- สี/ฟอนต์/การวาง ตาม `STYLE.md` ห้ามคิดเอง
- ห้าม push · ห้ามอัปโหลดทับไฟล์เดิมในไดรฟ์
- จบทุกคลิปต้อง `record` แม้ผ่าน — เพื่อให้ครั้งหน้าไม่ผิดซ้ำ

## 4. คำสั่งทั้งหมด
| ทำอะไร | คำสั่ง |
|---|---|
| เช็กการเชื่อม | `bash .agents/skills/lesson-clip/preflight.sh [--json]` |
| ดู 30 บท | `clip.py lesson --list` |
| แผนของบท | `clip.py plan --lesson c-11` |
| ตรวจ 8 ด่าน | `clip.py lint --lesson c-11 [--strict]` |
| บันทึกผล/ข้อผิดพลาด | `clip.py record --lesson c-11 --result fix --kind timing --issue "..." --fix "..."` |
| สรุปข้อผิดพลาดค้าง | `clip.py brief` |
| แพ็กส่งมอบ | `clip.py pack --lesson c-11` |
| รายงานรวม | `clip.py report` |
| ติดตั้ง/ตรวจ/ทดสอบ/อัปเดต | `setup.sh` · `install.sh` · `demo.sh` · `sync.sh` |

kind ของข้อผิดพลาด: `style` · `timing` · `content` · `lang` · `tech`

## 5. ย้ายไปโปรเจกต์อื่น
```bash
mkdir -p /path/to/project/.agents/skills/lesson-clip && cp -r .agents/skills/lesson-clip /path/to/project/.agents/skills/ && cd /path/to/project && bash .agents/skills/lesson-clip/setup.sh
```
(`/path/to/project` เป็นตัวอย่าง — ใช้พาธจริง)

ข้อมูลของสกิลอยู่ที่ `.clips/` ในโปรเจกต์ที่เรียกใช้ (ไม่ปนข้ามโปรเจกต์)
