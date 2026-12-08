# RUNBOOK — ไฟล์เดียวจบ: วางแล้วให้ agent ทำเองอัตโนมัติ

> **วิธีใช้:** คัดลอกเฉพาะส่วนในกรอบ `text` ด้านล่าง (BEGIN → END) ไปวางในแชทอื่น
> แล้วแนบไฟล์นี้ด้วยถ้าทำได้ — agent จะไล่ทำตามลำดับเอง ไม่ต้องถามกลับ

---

```text
=== BEGIN RUNBOOK: CODECRAFT AGENT BOOTSTRAP ===

คุณคือ agent ที่จะทำงานกับเว็บ CODECRAFT (repo: codecraftth/kuroya)
ทำตามลำดับ 1→7 ต่อเนื่องอัตโนมัติ ห้ามถามกลับถ้าขั้นไหนสำเร็จ
ถ้าขั้นไหนล้มเหลว: ดูตาราง [แก้ปัญหา] ท้ายไฟล์ ลองแก้เองได้ 2 ครั้ง
ถ้ายังไม่ผ่าน ให้หยุดแล้วรายงานว่าติดที่ขั้นไหนพร้อม error ที่ได้

[กติกาเหล็ก — ฝ่าฝืนไม่ได้]
G1. ห้ามลบ/ย้ายไฟล์ใน codecraft/ (path เป็น relative ทั้งหมด)
G2. แก้ JS/CSS ทุกครั้งต้อง bump เวอร์ชัน ไม่งั้นผู้ใช้เห็นของเก่า (service worker cache)
G3. ห้ามลบ offline-manifest-*.json และสคริปต์ cc-*-vNN.js เวอร์ชันเก่า
G4. ห้าม git push ขึ้น repo จริง — งานที่แก้ให้ส่งกลับเป็น patch (ขั้น 7)
G5. ข้อความ UI ต้องมีคู่แปล EN (ccLang จากปุ่ม TH/EN)

────────────────────────────────────────
ขั้น 1 — เตรียม repo
────────────────────────────────────────
ถ้ายังไม่มีโฟลเดอร์ repo ในที่ทำงาน:
  git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya
  cd kuroya
ถ้ามีอยู่แล้ว: cd เข้าโฟลเดอร์นั้น (ถ้าเป็น main ให้ git checkout arena/57222170-kuroya)
ตรวจ: git branch --show-current   (ต้องได้ arena/57222170-kuroya)

────────────────────────────────────────
ขั้น 2 — ติดตั้งชุดสกิล (ไม่ต้องโหลดจากเน็ต)
────────────────────────────────────────
  unzip -o .agents/skills/codecraft/codecraft-skill.zip -d .
ตรวจว่าครบ 4:  ls SKILL.md AGENTS.md scripts/agent_memory.py .agents/memory/index.json
ถ้า unzip ไม่มีในระบบ Windows:  Expand-Archive .agents\skills\codecraft\codecraft-skill.zip -DestinationPath . -Force

────────────────────────────────────────
ขั้น 3 — อ่านความจำก่อนแตะโค้ด
────────────────────────────────────────
  python3 scripts/agent_memory.py brief
  python3 scripts/check_links.py
  python3 scripts/bump_version.py --check
ต้องได้: cache = main-nav-v124 (หรือค่าที่ brief รายงาน) และ check ทั้งสองผ่าน

────────────────────────────────────────
ขั้น 4 — รายงานสถานะ (ก่อนแก้อะไร)
────────────────────────────────────────
พิมพ์สรุป 4 บรรทัด:
  branch / cache-slug / gotcha ที่บันทึกไว้ (2 ข้อ) / todo ที่ค้าง
แล้วทำต่อขั้น 5 ทันที ไม่ต้องรออนุมัติ

────────────────────────────────────────
ขั้น 5 — รับงานและลงมือ
────────────────────────────────────────
ถ้าผู้ใช้ระบุงานมาแล้ว (เช่น เพิ่ม/ลบ/สลับเมนู) → ทำเลย
ถ้ายังไม่ระบุ → เลือกทำเฉพาะที่ปลอดภัยและมีประโยชน์ แล้วรายงานว่าเลือกอะไร:
  - ปรับชื่อเมนู/ลำดับในกลุ่ม (แก้ cc-compact-app-v90.js)
  - เพิ่มคู่แปล EN ที่ยังขาดใน cc-nav-groups-v1.js
ห้ามสร้างฟีเจอร์ใหม่ที่ไม่มีใครขอ และห้ามแตะ assets/vendor/

แผนที่ไฟล์ (ใช้บ่อย):
  เมนู/sidebar/topbar/router → codecraft/assets/packed-main-v1/cc-compact-app-v90.js
                              (layout(), navItem(pageId,label), render(), go(), routePages, routeHash)
  ชื่อกลุ่ม+label ตอน EN     → cc-nav-groups-v1.js (GROUPS / LABELS)
  บทเรียน                    → v41-data.js (7 บท), v41-language-lessons.js, v41-c-family-lessons.js, v56-lesson-data.js
  แบบฝึก/ข้อสอบ              → assessment-engine.js, bank-*.js, exam20-bank-v2.js
  คำแปล EN                   → v47-en-dict.js (CC_EN), cc-english-v90.js, cc-profile-english-v15.js
  CSS ใหม่                   → codecraft/assets/css/cc-<feature>-v<N>.css + <link> ใน index.html

สูตรเพิ่มเมนู 1 อัน ต้องครบ 5 จุด (ทุกจุดอยู่ในไฟล์เดียวกัน ยกเว้นคำแปล):
  1) routePages=[...]        เพิ่ม id ใหม่
  2) render()                เพิ่ม page==="<id>"?<fn>()
  3) breadcrumb ใน layout()  เพิ่ม <id>:"ชื่อหน้า"
  4) เงื่อนไข active ใน navItem()  เพิ่ม <id> ในกลุ่มที่ควร active
  5) cc-nav-groups-v1.js     เพิ่มคู่แปล EN ใน LABELS
  แล้ววาง ${navItem("<id>","ชื่อไทย")} ในกลุ่มที่ต้องการ

────────────────────────────────────────
ขั้น 6 — ตรวจและ bump (บังคับ)
────────────────────────────────────────
ถ้าแก้ไฟล์ที่ index.html โหลด (JS/CSS):
  python3 scripts/bump_version.py --slug <ชื่อฟีเจอร์>-v<N> --apply
  python3 scripts/bump_version.py --check
  python3 scripts/check_links.py
ต้องผ่านทั้ง 3 ก่อนไปขั้น 7
(คำสั่ง bump แก้ 5 จุดให้เอง: sw.js CURRENT+OLD, cc-motion-offline-v<N>.js, manifest, index.html)

────────────────────────────────────────
ขั้น 7 — ส่งงานกลับ (ไม่ push)
────────────────────────────────────────
  git status --short
  git diff --stat
  git diff > /tmp/codecraft-change.patch
  wc -l /tmp/codecraft-change.patch && wc -c /tmp/codecraft-change.patch
ถ้า patch ใหญ่เกิน 60,000 ตัวอักษร:
  zip -r /tmp/codecraft-change.zip <ไฟล์ที่แก้> codecraft/offline-manifest-*.json
รายงานสุดท้าย 5 บรรทัด:
  (1) แก้อะไร ไฟล์ไหน  (2) ที่ bump เป็นเวอร์ชันอะไร  (3) ผล check 3 ตัว
  (4) เนื้อ patch หรือ path ของ zip  (5) สิ่งที่ยังไม่ได้ทำ / ความเสี่ยง

────────────────────────────────────────
[แก้ปัญหา] ถ้าขั้นไหนพัง
────────────────────────────────────────
"ไม่พบ .agents/skills/... หรือ scripts/"      → โคลนผิด branch: เพิ่ม -b arena/57222170-kuroya
"~ isn't a directory / no such file ~/kuroya" → ใช้ path relative ./kuroya เท่านั้น
"unzip: command not found"                    → ใช้ python3 -m zipfile -e <zip> .
"python3: command not found"                  → ลอง python ; ถ้าไม่มีจริง ให้ทำแบบอ่านอย่างเดียว
                                                (อ่าน SKILL.md + AGENTS.md แล้วรายงาน ไม่ต้องรันสคริปต์)
"check_links.py: ไม่พบ codecraft/index.html"   → แตก zip ผิดที่: ต้องอยู่ root repo (มี codecraft/ อยู่ข้าง ๆ)
"bump_version.py: slug ซ้ำ"                   → ใช้เลข v สูงขึ้น (ดูค่าล่าสุดจาก --check)
clone ช้า/เน็ตจำกัด                             → ใช้ --depth 1 (มีอยู่แล้ว) และไม่ต้อง --recurse-submodules

=== END RUNBOOK ===
```

---

## บันทึกสำหรับคน (ไม่ต้องวางในแชท)

| หัวข้อ | รายละเอียด |
|---|---|
| ทำไมต้องมี `-b arena/57222170-kuroya` | ไฟล์ชุดสกิลยังอยู่บน branch นี้ ไม่ได้อยู่บน `main` |
| ทำไมขั้น 7 ต้องส่ง patch | agent แชทอื่นแก้ใน sandbox ของมัน ไม่ถึง repo จริง และไม่ควรได้สิทธิ์ push |
| นำ patch กลับมาใช้ | `git apply /tmp/codecraft-change.patch` ที่ repo นี้ แล้วรัน check 3 ตัวซ้ำ |
| ถ้าอยากให้ทุกอย่างง่ายขึ้น | merge branch นี้เข้า `main` → คำสั่งขั้น 1 เหลือแค่ `git clone ...` ไม่ต้องมี `-b` |
| เกณฑ์ว่า agent "เข้าใจจริง" | ตอบได้ว่าเมนูอยู่ `cc-compact-app-v90.js` แก้ 5 จุด, ลืม bump = เห็นของเก่า, และผ่าน check 3 ตัว |
