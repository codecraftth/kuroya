# งานที่ต้องทำ (kuroya)

<!-- เขียนงานตรงนี้ 1-3 บรรทัด เช่น: เพิ่มเมนู "ผลการเรียน" ต่อจาก "แบบทดสอบและประเมิน" -->

## กติกา (อ่านก่อนลงมือ)
- อ่าน .agents/skills/kuroya/SKILL.md
- เมนู/router → codecraft/assets/packed-main-v1/cc-compact-app-v90.js
- คำแปล EN ของเมนู → cc-nav-groups-v1.js
- เพิ่มเมนูต้องแก้ 5 จุด: routePages, render(), breadcrumb, active, คำแปล EN
- แก้ JS/CSS ต้อง bump: python3 scripts/bump_version.py --slug <ชื่อ>-v<N> --apply
- ต้องผ่าน: scripts/check_links.py + scripts/bump_version.py --check
- ห้าม push — ส่งกลับเป็น: git diff > /tmp/kuroya-change.patch
