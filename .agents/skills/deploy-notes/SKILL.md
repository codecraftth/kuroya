---
name: deploy-notes
description: >
  สกิลสำหรับ Deploy Notes — บันทึกวิธี deploy/rollback เว็บ CODECRAFT
  ใช้เมื่อต้องแก้/ตรวจ codecraft/HOSTING.md, .github/workflows/pages.yml
---

# SKILL: Deploy Notes

## บริบท
บันทึกวิธี deploy/rollback เว็บ CODECRAFT

## ไฟล์ที่เกี่ยวข้อง
- `codecraft/HOSTING.md`
- `.github/workflows/pages.yml`

## คำสั่งบรรทัดเดียว (มาตรฐานกลาง)
```bash
git clone --depth 1 -b <branch> <repo>.git ./<dir> && cd <dir> && bash .agents/skills/deploy-notes/demo.sh
```

## สูตรงาน (เติมเองให้ครบ)
1. TODO: ขั้นตอนที่ 1
2. TODO: ขั้นตอนที่ 2
3. ตรวจ: `bash .agents/skills/deploy-notes/install.sh`
4. ปิดงาน: `git diff > /tmp/deploy-notes-change.patch` (ห้าม push)

## กับดัก
- TODO: บันทึกกับดักที่เจอจริง ที่นี่

## นิยามงานเสร็จ
- [ ] `bash .agents/skills/deploy-notes/install.sh` ผ่าน
- [ ] `bash .agents/skills/deploy-notes/demo.sh` ผ่าน
- [ ] ส่ง patch/รายงานครบ
