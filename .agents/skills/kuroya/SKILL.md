---
name: codecraft
description: >
  วิธีแก้เว็บ CODECRAFT (static site ใน codecraft/) อย่างปลอดภัย — เพิ่มบทเรียน,
  เพิ่มเมนู/sidebar, เพิ่มหน้าใหม่, แตะ CSS/JS, bump เวอร์ชัน cache+manifest,
  และตรวจ asset ก่อน commit ใช้สกิลนี้ทุกครั้งที่ต้องแก้ไฟล์ใน codecraft/
---

# SKILL: CODECRAFT (v123)

> เว็บหลักเป็น **static site ไม่มี build step** — สิ่งที่ push คือสิ่งที่ผู้ใช้เห็น
> แต่มี service worker + offline manifest เป็นชั้น cache ที่ทำให้ "แก้แล้วไม่เห็นผล"
> ถ้าลืม bump เวอร์ชัน

## 0. Checklist 30 วินาทีก่อนเริ่ม

```bash
git branch --show-current                  # ★ ต้องเป็น branch ของ session เท่านั้น
python3 scripts/agent_memory.py brief      # ★ อ่านความจำ: สถานะ + กับดัก + งานค้าง
python3 scripts/check_links.py             # สถานะเริ่มต้นควรผ่าน
```

## 0.1 วงจรความจำ (ทำทุก session)

1. **ต้นงาน** — `agent_memory.py brief` (ได้ทั้งสถานะ repo และกับดักที่เคยเจอ)
2. **เจอสิ่งใหม่** — `learn "..." --tag gotcha|convention|decision|command --key <คำค้น>`
3. **เจอ drift** — ถ้า `brief` เตือนว่าความจำล้าสมัย (เช่น cache name ไม่ตรง) ให้ `learn` ทับด้วยค่าใหม่
4. **ปิดงาน** — `agent_memory.py verify` (บันทึกผลว่าตรวจผ่านเมื่อไร)

รายการ tag: `fact`, `convention`, `gotcha`, `decision`, `command`, `todo`

อ่าน `codecraft/docs/FILE-INVENTORY.md` ถ้าต้องย้ายไฟล์ (สรุป: **อย่าย้าย**)

## 1. แผนที่ไฟล์

| อยากแก้อะไร | ไฟล์ |
|---|---|
| เมนูด้านซ้าย / topbar / breadcrumb | `assets/packed-main-v1/cc-compact-app-v90.js` → `layout()`, `navItem()` |
| ชื่อหน้าใน breadcrumb | object ใน `layout()` (`{home:"ภาพรวม", ...}`) |
| routing / hash / ปุ่ม back | `routePages`, `routeHash()`, `routeState()`, `go()` (ไฟล์เดียวกัน) |
| หน้าจอแต่ละหน้า | `render()` → `home()`, `learning()`, `lesson()`, ... |
| ข้อมูลบทเรียน C | `v41-data.js` (`lessons=[...]`) |
| บทเรียนภาษาอื่น | `v41-language-lessons.js`, `v41-c-family-lessons.js` (`lessons.push(...)`) |
| บทเรียนขั้นสูง | `v56-lesson-data.js` |
| แบบฝึก/ข้อสอบ | `assessment-engine.js`, `bank-*.js`, `exam20-bank-v2.js` |
| บัญชี/โปรไฟล์ | `cc-account-split-v99.js`, `cc-shared-profiles-v106.js`, `cc-compact-account-v67.js` |
| เกม/กิจกรรม | `open1-v96-gamification.js`, `open1-v41-adventure.js` |
| คำแปล EN | `cc-english-v90.js`, `cc-profile-english-v15.js`, `v47-en-dict.js` |
| ชื่อกลุ่มเมนู + label เมนูตอนเป็น EN | `cc-nav-groups-v1.js` (`window.ccNavTr`, `window.ccNavTranslate`) |
| สไตล์ | `assets/css/cc-<feature>-v<N>.css` แล้วเพิ่ม `<link>` ใน `index.html` |
| offline / PWA | `sw.js`, `cc-motion-offline-v123.js`, `offline-manifest-main-video-v123.json` |

สคริปต์ถูกโหลดตามลำดับใน `index.html` — **ตัวที่โหลดทีหลังเขียนทับตัวก่อน**
(เช่น `cc-compact-app-v90.js` ต้องมาหลัง `cc-compact-app-v1.js`)

## 2. สูตร: เพิ่มเมนู / จัดลำดับเมนูใหม่

เมนูสร้างจาก `layout()` ใน `cc-compact-app-v90.js` โครงสร้าง:

```js
<div class="nav-group" role="group" aria-label="ฝึกทักษะ">
  <div class="nav-group-title">ฝึกทักษะ</div>
  ${navItem("editor","ห้องเขียนโค้ด")}
  ${navItem("gamehub","ฝึกทักษะและกิจกรรม")}
</div>
```

ขั้นตอน:

1. `navItem(pageId, ข้อความไทย, badge?)` — `pageId` **ต้องเป็นคีย์ที่ `render()`
   และ `routePages` รู้จัก** ไม่งั้นคลิกแล้วได้หน้าเปล่า
2. เพิ่ม/สลับ/ลบ บรรทัด `${navItem(...)}` หรือย้ายไป `<div class="nav-group">` อื่น
3. ถ้าเป็นหน้าใหม่ ต้องทำครบ 4 จุดในไฟล์เดียวกัน:
   - `routePages=[...]` เพิ่ม id
   - `render()` เพิ่ม `page==="<id>"?<fn>()`
   - `layout()` breadcrumb object เพิ่ม `<id>:"ชื่อหน้า"`
   - ปุ่มที่ควร active: เงื่อนไข `class="nav-item ..."` ใน `navItem()`
4. ไอคอน: `ccNavIcons` (+ fallback `ccNavIcons.learn`) หรือเพิ่ม `icon<name>` ใน `icon` map
5. ข้อความ EN: ใส่คู่แปลใน `cc-english-v90.js` (`dictionary`) หรือ `CC_EN`
   - **ชื่อกลุ่ม** (`nav-group-title`) และ **label ของ `navItem`** ยังไม่ถูกแปลโดย
     `ccTranslate` (มันไม่แตะ node ที่เป็น container) → ใส่คู่แปลใน
     `cc-nav-groups-v1.js` (`GROUPS` / `LABELS`) ด้วย ไม่งั้นเมนูจะค้างเป็นไทยตอนกด TH / EN
6. ทดสอบคลิก + ปุ่ม back (hash routing) + ความกว้างมือถือ
7. **bump เวอร์ชัน** (ข้อ 5) แล้ว `python3 scripts/check_links.py`

> ⚠️ ห้ามแก้ `${navItem(...)}` ให้ใช้ path แบบ absolute หรือ `href="/..."` —
> ใช้ `data-nav` ตามเดิมเพื่อให้ router ทำงาน

## 3. สูตร: เพิ่มบทเรียน

```js
lessons.push({
  id:"python-files", num:"44", icon:"◈",
  title:"อ่านและเขียนไฟล์", subtitle:"...", time:"25 นาที",
  tag:"พื้นฐานภาษา Python", intro:"...", /* ...ฟิลด์ตามบทอื่น... */
});
```

- `id` ต้องไม่ซ้ำ และ `num` เรียงต่อจากบทสุดท้าย
- ถ้าเป็นภาษาใหม่ ตรวจ `CC48_INTERMEDIATE` / `CC48_ADVANCED` ใน
  `cc-compact-app-v90.js` (ใช้จัดระดับ/ล็อกบท)
- เพิ่มโจทย์ใน `bank-*.js` ถ้าต้องการแบบฝึก (ตรวจ schema จาก bank ที่มีอยู่)
- บทมีผลกับ progress (`codecraft-done`), manifest และหน้า `/sitemap.xml` ถ้าเป็นหน้าจริง

## 4. สูตร: เพิ่ม CSS ใหม่

1. สร้าง `codecraft/assets/css/cc-<feature>-v<N>.css` (เลขต่อจากล่าสุดในโฟลเดอร์)
2. เพิ่ม `<link rel="stylesheet" href="assets/css/...">` **ก่อน `</head>`**
   (ตัวท้ายสุดชนะ)
3. ใช้ selector ที่มี prefix เฉพาะ (`.cc<version>-*`) ลดผลข้างเคียง
4. ใช้ตัวแปรสีของธีมถ้ามี (ดู `graphite1-style.css`) — เว็บมีโหมด light/dark
   และ `prefers-reduced-motion`

## 5. สูตร: bump เวอร์ชัน (จำเป็นทุกครั้งที่แก้ JS/CSS ที่ผู้ใช้เห็น)

```bash
python3 scripts/bump_version.py --slug main-nav-v124          # dry-run ดูแผนก่อน
python3 scripts/bump_version.py --slug main-nav-v124 --apply
python3 scripts/bump_version.py --check                       # ต้อง ✓ ทั้งหมด
python3 scripts/check_links.py                               # ต้อง ✓
```

คำสั่งนี้จะ: เปลี่ยน `CURRENT` ใน `sw.js` + ดันของเก่าเข้า `OLD`,
สร้าง `cc-motion-offline-v<N+1>.js` ชี้ cache/manifest ใหม่,
สร้าง `offline-manifest-main-<slug>.json` ที่มี asset ใหม่ครบ,
สลับ `<script>` ใน `index.html`

**ทำมือก็ได้** แต่ต้องแก้ให้ครบ 4 จุดนี้ ไม่งั้นออฟไลน์จะพังเงียบ ๆ

## 6. กับดักที่เจอบ่อยใน repo นี้

| อาการ | สาเหตุ |
|---|---|
| แก้แล้วไม่เห็นผล | ยังไม่ bump cache / service worker ยังค้าง → DevTools → Update on reload |
| คลิกเมนูแล้วหน้าว่าง | `pageId` ไม่มีใน `render()` / `routePages` |
| หน้าใหม่ขึ้น `undefined` ใน breadcrumb | ลืมเพิ่มใน object ของ `layout()` |
| ไอคอนหาย | `ccNavIcon()` fallback ไป `learn` — เพิ่มใน `ccNavIcons` |
| path พังบน GitHub Pages | ใช้ `/assets/...` แทน `assets/...` |
| deploy ไม่ขึ้น | workflow ฟัง branch ไม่ตรงกับ branch ที่ push (ดู `pages.yml`) |
| `lessonLocked()` ค้าง | เงื่อนไข `prerequisitesComplete()` — ต้องจบ C + Python ก่อน |

## 7. นิยามงานเสร็จ

- [ ] ฟีเจอร์ทำงานในเบราว์เซอร์ (ทดสอบด้วย `scripts/serve_codecraft.py`)
- [ ] TH/EN ครบ + aria-label ยังถูกต้อง
- [ ] `scripts/check_links.py` ผ่าน
- [ ] `scripts/bump_version.py --check` ผ่าน
- [ ] ไม่มีการย้าย/ลบไฟล์เดิมใน `codecraft/`
- [ ] commit message บอกเวอร์ชัน เช่น `feat(nav): เพิ่มเมนูผลการเรียน (v125)`
- [ ] `python3 scripts/agent_memory.py learn "..."` สิ่งที่เรียนรู้ + `verify`
- [ ] ปิด `todo` ที่ทำเสร็จแล้ว (`agent_memory.py forget <id>`)
