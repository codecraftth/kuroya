# SPEC — onestep (สกิลทำงานเองจนจบ) · ฉบับละเอียด

> เอกสารนี้คือ "สัญญา" ของสกิล: บอกว่ามันทำอะไร ทำอย่างไร เก็บอะไรไว้ที่ไหน
> คืนค่าอะไร และมีข้อจำกัดอะไร — อ่านจบแล้วไม่ต้องถามซ้ำ
> ไฟล์นี้เดินทางไปกับสกิล (คัดลอกโฟลเดอร์เดียว = ได้ครบ)

เวอร์ชัน: v1 (2025-12) · รันได้ด้วย `bash` + `python3` เท่านั้น ไม่มี dependency ภายนอก

---

## 1. ปัญหาที่สกิลนี้แก้

Agent ทั่วไปมักหลุดเป็น 3 แบบ เวลาทำงานในโปรเจกต์จริง:

| อาการ | ผลเสีย |
|---|---|
| ถามกลับบ่อย ("จะให้แก้ไฟล์ไหน?", "ใช้ฟреймเวิร์กอะไร?") | งานไม่เดิน ต้องนั่งตอบวน |
| แก้กว้างเกินสั่ง (จัดรูปแบบทั้งไฟล์, แตะไฟล์นอกเรื่อง) | diff ใหญ่อ่านไม่ไหว review ไม่ได้ |
| ไม่มีหลักฐานว่า "ตรวจแล้ว" | ส่งงานไปพัง tester เจอเองทีหลัง |

onestep แก้ทั้ง 3 ข้อด้วยกลไกเดียว: **รับงาน 1 บรรทัด → วางแผนเอง → แก้น้อยสุด → ตรวจด้วยคำสั่งจริง → ส่งเป็น patch + รายงาน**

---

## 2. หลักการ 4 ข้อ (บังคับใช้ ไม่ใช่คำแนะนำ)

1. **ไม่ถามกลับ** — ไม่มีงานชัดเจน ให้เลือกงานที่ชัดที่สุดแล้วทำ พร้อมบอกว่าเลือกอะไร
2. **แก้น้อยที่สุด** — ไม่จัดรูปแบบทั้งไฟล์ ไม่เปลี่ยนสไตล์ ไม่แตะไฟล์นอกขอบเขต
3. **ไม่ push** — ส่งกลับเป็น patch (`/tmp/onestep.patch`) เสมอ ให้คนตัดสินใจ merge
4. **มีหลักฐาน** — ทุกงานต้องผ่าน `check` (คำสั่งจริง) + `review` (ตรวจ diff) ก่อน `done`

---

## 3. โครงสร้างไฟล์ (12 ไฟล์ในโฟลเดอร์เดียว)

```
.agents/skills/onestep/
├── SKILL.md              ← คู่มือ agent (อ่านก่อนทำงาน) — front matter name/description
├── SPEC.md               ← เอกสารนี้ (สัญญา/สเปกฉบับละเอียด)
├── README.md             ← คู่มือคน (สั้นกว่า SKILL.md)
├── RUNBOOK.md            ← คำสั่งทีละขั้น + ทางลัด
├── onestep.py   (700 บ.)  ← "สมอง" ทั้งหมด: task/plan/check/review/done/ความจำ
├── onestep.sh            ← ทางเข้าหลัก: task + plan แล้วพิมพ์สรุปให้ agent ทำต่อ
├── go.sh                 ← สำเนาพฤติกรรมเดียวกับ onestep.sh (ชื่อเก่า)
├── install.sh            ← ตรวจความพร้อม (ไม่แก้อะไร) exit 0/1
├── setup.sh              ← ติดตั้งให้เสร็จแล้วหยุด (6 การตรวจ) --json ได้
├── demo.sh               ← ทดสอบทั้งวงจรในโฟลเดอร์ชั่วคราว (3 ด่าน)
├── sync.sh               ← อัปเดตเฉพาะไฟล์ที่ต่างจาก branch แล้วหยุด
└── onestep-skill.zip     ← แพ็กทั้งชุดสำหรับคัดลอกไปเครื่องอื่น
```

**ไม่มีไฟล์ไหน import `scripts/*.py` ของ repo** → ย้ายไปโปรเจกต์ไหนก็ได้

### ใครเรียกใคร

```
onestep.sh ──► onestep.py task  ──► .onestep/TASK.md + state.json + memory
           └─► onestep.py plan  ──► .onestep/PLAN.md  (detect + find_refs)
                 └─► พิมพ์: งาน / ไฟล์ที่เกี่ยว / คำสั่งตรวจ / ขั้นตอน 4 ข้อ

setup.sh ──► install.sh ──► (ทดสอบ task/brief ใน mktemp)
demo.sh  ──► install.sh + วงจรครบใน mktemp + onestep.sh --brief ใน mktemp
sync.sh  ──► git clone --depth 1 --sparse → cmp ไฟล์ → cp ทับเฉพาะที่ต่าง
```

---

## 4. สถานะและความจำ อยู่ที่ `.onestep/` ในโปรเจกต์ผู้ใช้

| ไฟล์ | เนื้อหา | ใครเขียน |
|---|---|---|
| `TASK.md` | งานปัจจุบัน + กติกา 3 ข้อ | `task` |
| `PLAN.md` | ภาษา/จำนวนไฟล์ · ไฟล์ที่น่าจะเกี่ยว (พร้อมคะแนน) · ขั้นตอน · คำสั่งตรวจ | `plan` |
| `state.json` | `{task, started}` | `task` |
| `memory.json` | รายการความจำ `{id, tag, text, at}` + `next` | ทุกคำสั่ง |
| `MEMORY.md` | ความจำจัดกลุ่มตาม tag (อ่านง่าย, 20 รายการล่าสุด/tag) | อัตโนมัติ |
| `journal.md` | log ต่อท้ายทุกครั้ง `- เวลา [#id] tag: ข้อความ` | อัตโนมัติ |
| `REPORT.md` | สรุปปิดงาน: check/review ผ่านไหม · patch · "อะไรยังไม่ได้ทำ" | `done` |

**tag ที่ใช้ได้:** `fact` `convention` `gotcha` `decision` `command` `todo` `todo-done` `action`
- `todo` = งานค้าง (ตั้งตอน `task`) → เปลี่ยนเป็น `todo-done` ตอน `done`
- `action` = สิ่งที่ agent ทำ (บันทึกเองทุก plan/check/review/done, ตัดรายการซ้ำติดกันให้)

**กติกาขอบเขต:** สกิลเขียนได้แค่ `.onestep/` ของโปรเจกต์ที่เรียกใช้ ไม่แตะ `.onestep/` ของโปรเจกต์อื่น (demo/setup ทดสอบใน `mktemp -d` เท่านั้น)

---

## 5. คำสั่งทั้งหมด · flag · exit code

### ทางเข้า (bash)
| คำสั่ง | ทำอะไร | exit |
|---|---|---|
| `onestep.sh "งาน: ..."` | task + plan + พิมพ์สรุปให้ agent ทำต่อ | 0 / 1 (ตั้งงานไม่ได้) |
| `onestep.sh --brief "งาน: ..."` | เหมือนบน แต่ตอบ **1 บรรทัด** | 0 |
| `onestep.sh --json "งาน: ..."` | `{status,project,task,files,checks,state}` | 0 |
| `echo "งาน..." \| onestep.sh` | รับงานจาก stdin (วางข้อความยาวได้) | 0 |
| `go.sh` | เหมือน `onestep.sh` ทุกอย่าง | 0 |
| `install.sh [--quiet]` | ตรวจความพร้อม (python · ไฟล์ 3 ตัว · สิทธิ์รัน · task/brief · ดิสก์ · git) ไม่แก้อะไร | 0 พร้อม / 1 ไม่พร้อม |
| `setup.sh [--json]` | ติดตั้ง 6 ขั้น: python · ไฟล์ครบ · chmod · install · ทดสอบความจำใน mktemp · git → **หยุด** | 0 / 1 |
| `demo.sh [--json] [--help]` | ทดสอบ 3 ด่านในโฟลเดอร์ชั่วคราว | 0 ทุกอย่างผ่าน |
| `sync.sh [--check] [--json]` | อัปเดตสกิลแล้วหยุด → `updated` `up-to-date` `update-available` `offline` `not-found` | 0 |

> `onestep.sh` ตัด prefix `งาน:` ให้อัตโนมัติ และถ้าไม่ส่งงานมาเลยจะใช้ `TASK.md` เดิม ถ้ายังว่างจะตั้งงานสำรวจโปรเจกต์ให้เอง — **ไม่หยุดถาม**

### สมอง (python)
| คำสั่ง | ทำอะไร | exit |
|---|---|---|
| `onestep.py task "ข้อความ"` | เขียน TASK.md + state + todo | 0 / 2 ไม่มีข้อความ |
| `onestep.py plan [ข้อความ]` | วิเคราะห์โปรเจกต์ + ไฟล์ที่เกี่ยว + ขั้นตอน | 0 |
| `onestep.py check [--only X] [--dry-run] [--syntax-only]` | รัน lint/typecheck/test ที่ detect ได้ ถ้าไม่มี = ตรวจ syntax | 0 ผ่าน / 1 ไม่ผ่าน |
| `onestep.py review [--only src/ docs/]` | ตรวจ diff: debug code · ไฟล์ใหญ่ · นอกขอบเขต · แตะหลายไฟล์ | 0 / 1 มีข้อควรแก้ |
| `onestep.py done` | check + review (เงียบ) + `git diff > /tmp/onestep.patch` + REPORT.md | 0 / 1 |
| `onestep.py brief [--json]` | สถานะ: งาน · แผนมีไหม · ภาษา · คำสั่งตรวจ · ความจำ · งานค้าง · ทำล่าสุด 3 | 0 |
| `onestep.py memory [--json]` | จำนวนตาม tag + ที่อยู่ไฟล์ | 0 |
| `onestep.py remember "..." --tag gotcha` | จำเอง | 0 |
| `onestep.py recall [คำ] [--tag action] [--limit N]` | ค้นความจำ | 0 |
| `onestep.py todos [--json]` | งานค้าง | 0 |
| `onestep.py forget <id>` | ลบ 1 รายการ | 0 |

**โหมดผลลัพธ์ 3 แบบ (ใช้ได้ทุกคำสั่ง):** ปกติ (อ่านรู้เรื่อง) · `--brief` (1 บรรทัด) · `--json` (เครื่องอ่าน) — หรือตั้ง `ONESTEP_BRIEF=1` / `ONESTEP_DIR=<dir>` ผ่าน env

---

## 6. เจาะลึกว่าแต่ละด่านตรวจอะไรจริง ๆ

### 6.1 `plan` — หาไฟล์ที่เกี่ยวได้อย่างไร
1. `detect()` เดินไฟล์ทั้งโปรเจกต์ (สูงสุด 4 000 ไฟล์) นับตามนามสกุล → บอกภาษาและจำนวน
2. ข้ามโฟลเดอร์: `.git node_modules .venv venv env __pycache__ dist build out target vendor coverage .next .nuxt .cache assets static public media videos images img fonts generated .onestep` และโฟลเดอร์ที่ขึ้นต้นด้วย `.`
3. `kw()` ดึงคำสำคัญจากงาน: คำอังกฤษ/ไทย ≥ 4 ตัวอักษร ตัด stopword (`the and for with this that ให้ แล้ว และ ของ กับ ที่ การ อย่าง`) เอา 8 คำแรก
4. `find_refs()` ให้คะแนนไฟล์ = จำนวนครั้งที่คำค้นปรากฏในเนื้อไฟล์ (+10 ถ้าชื่อไฟล์ตรงคำค้น) ข้ามไฟล์ > 400 KB และไฟล์ lock/manifest/min
5. เรียงจากคะแนนมาก → จำกัด **3 ไฟล์ต่อโฟลเดอร์** และ **12 ไฟล์รวม** (กันแผนบวม)
6. ตรวจคำสั่งทดสอบ: `package.json` (lint/typecheck/test/build ตามตัวจัดการที่เห็น), `Makefile` (lint/test/check), `pytest` ถ้ามี `tests/`, `ruff`/`mypy` ถ้ามี config, `go test`+`go vet`, `cargo test`+`clippy`

### 6.2 `check` — มีคำสั่งทดสอบหรือไม่มี
- ถ้า detect เจอคำสั่ง → รันตามลำดับ, exit 3/4/5 ของ test ถือว่า "ไม่มีอะไรให้ตรวจ" (⚠️) ไม่นับว่าพัง
- ถ้าไม่มีเลย หรือสั่ง `--syntax-only` → ตรวจ syntax ไฟล์ที่แก้ ตามตาราง:

| นามสกุล | คำสั่ง |
|---|---|
| `.py` | `python3 -m py_compile` |
| `.sh` | `bash -n` |
| `.json` | `python3 -m json.tool` |
| `.js` `.mjs` | `node --check` |

- "ไฟล์ที่แก้" = `git ls-files --others --exclude-standard --modified` ตัดไฟล์ใน `.onestep/` `.agent/` `.agents/`
- ไม่มี git → ใช้ไฟล์ที่ mtime ภายใน 15 นาที

### 6.3 `review` — 7 ด่านตรวจ diff
1. **debug code** ในบรรทัดที่เพิ่ม: `console.log(` · `debugger` · `breakpoint(` · `pdb.set_trace` · `print(` (ต้นบรรทัด)
2. **ไฟล์ใหญ่ผิดปกติ**: ไฟล์เดียวเปลี่ยน > 400 บรรทัด
3. **นอกขอบเขต**: ถ้าใส่ `--only src/` แล้วมีไฟล์อื่นโผล่
4. **แตะหลายไฟล์**: เกิน 12 ไฟล์
5. **ไฟล์ใหม่ (untracked)**: นับรวมเป็น diff ด้วย (อ่านเนื้อไฟล์ทั้งไฟล์)
6. ตัด `.agents/skills/**` ออกจาก diff — ไฟล์ของสกิลเองไม่ใช่โค้ดผู้ใช้ (จึงไม่โดนจับ `print()` ของตัวเอง)
7. ผลลัพธ์: รายชื่อไฟล์ + จำนวนบรรทัด, ผ่าน = ไม่มี ⚠️

### 6.4 `done`
รัน `check` + `review` แบบเงียบ → `git diff > /tmp/onestep.patch` → เขียน `REPORT.md` → ปิด todo → exit 0 ก็ต่อเมื่อ **ทั้งสองผ่าน**

---

## 7. ข้อจำกัดที่พิสูจน์แล้ว (ทดสอบจริง ไม่ใช่การเดา)

| # | ข้อจำกัด | หลักฐาน | ผลกระทบ |
|---|---|---|---|
| 1 | **ไฟล์ใหม่ไม่เข้า patch** — `done` ใช้ `git diff` ซึ่งไม่รวม untracked | ทดสอบ: เพิ่ม `src/new_file.py` → `/tmp/onestep.patch` มีแต่ `src/app.py` | งานที่สร้างไฟล์ใหม่ ต้อง `git add -N` เองก่อน `done` |
| 2 | syntax check ไม่รู้จัก `.c .cpp .ts .tsx .vue .html .css .go .rs` | ตารางใน §6.2 มีแค่ 4 นามสกุล | โปรเจกต์ C/TS/Vue จะขึ้น "(ไม่มีไฟล์ py/sh/js/json ที่แก้ — ต้องทดสอบด้วยมือ)" |
| 3 | `check` ไม่มี lint จริงถ้าโปรเจกต์ไม่มี config | `detect()` อ่านเฉพาะ package.json/Makefile/pyproject/go.mod/Cargo.toml | โปรเจกต์เปล่า ๆ ได้แค่ syntax check |
| 4 | `review` จับ `print()` แบบ python ด้วย | regex `^\s*print\s*\(` | สคริปต์ CLI ที่ตั้งใจ print จะโดนเตือน (ต้อง `--only` หรือแยกโฟลเดอร์) |
| 5 | `find_refs` มองไม่เห็นไฟล์ใน `assets/ static/ public/ media/` | `SKIP_DIRS` | งานที่เกี่ยวกับ asset ต้องชี้ไฟล์เอง |
| 6 | `sync.sh` เทียบเฉพาะไฟล์ชั้นบนสุด (`-maxdepth 1`) ไม่แตะ zip | โค้ด `find "$NEW" -maxdepth 1` | สกิลที่ซ้อนโฟลเดอร์ย่อยจะไม่อัปเดต |
| 7 | ต้องมี `python3` | `setup.sh` ตรวจเป็นข้อแรก | เครื่องที่ไม่มี python ใช้ไม่ได้ |
| 8 | ข้อความใน `setup.sh` พิมพ์ "7 ไฟล์หลัก" แต่ลูปตรวจจริง 6 ไฟล์ | ข้อความ `ok "ไฟล์สกิลครบ (7 ไฟล์หลัก)"` | แค่คำผิด ไม่กระทบการทำงาน |

---

## 8. เกณฑ์ยอมรับ (Acceptance) — ผ่านแล้วทั้งหมด

`bash .agents/skills/onestep/demo.sh` → 10/10 ✅
install ผ่าน · task เขียน TASK.md · plan หาไฟล์เจอ · check ผ่านไฟล์ดี · check จับ syntax พังได้ · done ออก patch+report · ความจำบันทึกเอง · `--brief` = 1 บรรทัด · `onestep.sh` เขียน TASK.md ในโฟลเดอร์ทดสอบ · ตอบ "พร้อมทำงาน"

เพิ่มเกณฑ์ที่ควรมี (ยังไม่มีใน v1):
- [ ] patch รวมไฟล์ใหม่ (`git add -N` ก่อน diff)
- [ ] syntax check ขยายเป็น `.c .cpp .ts .tsx .vue .go .rs .html` (ถ้ามี tool ในเครื่อง)
- [ ] `review` แยกกฎ `print()` ตามภาษา (ไม่เตือน Python CLI)
- [ ] `--only` หลายโฟลเดอร์ทำงานสม่ำเสมอทั้ง check และ review

---

## 9. สรุป 1 บรรทัด

> **onestep = รับงานบรรทัดเดียว แล้วเดินจนจบเอง: plan → แก้น้อยสุด → check ด้วยคำสั่งจริง → review diff → ส่ง patch + report โดยไม่ถามและไม่ push**

ถ้าจะให้ทำต่อ เลือกได้ 3 ทาง: (ก) ปิดข้อจำกัด §7 ข้อ 1–3 · (ข) เพิ่ม SPEC นี้เข้า `onestep-skill.zip` + `sync.sh` · (ค) ปล่อยไว้แล้วไปทำงานจริง
