#!/usr/bin/env bash
# Deploy Notes — ติดตั้ง/ตรวจความพร้อม (ใช้ในคำสั่งเดียว)
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"   # .agents/skills/<slug> → repo root
cd "$ROOT" || { echo "✗ cd $ROOT ไม่ได้"; exit 1; }
PY="$(command -v python3 || command -v python || true)"

echo "════ Deploy Notes · bootstrap ════"
echo "repo   : $ROOT"
echo "branch : $(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '-')"

FAILED=0
# ---- ไฟล์ที่ต้องมี (deploy-notes)
for f in "codecraft/HOSTING.md" ".github/workflows/pages.yml"; do
  if [ -e "$f" ]; then printf '  \033[32m✓\033[0m %s\n' "$f"
  else printf '  \033[31m✗\033[0m ขาดไฟล์: %s\n' "$f"; FAILED=1; fi
done

# ---- ตรวจเฉพาะของสกิลนี้ (แก้ได้ตามโปรเจกต์)
if [ -n "$PY" ] && [ -n "" ] && [ -f "" ]; then
  if "$PY" ; then printf '  \033[32m✓\033[0m %s ผ่าน\n' ""
  else printf '  \033[31m✗\033[0m %s ไม่ผ่าน\n' ""; FAILED=1; fi
else
  echo "  (ไม่มีสคริปต์ตรวจเฉพาะ หรือไม่มี python — ใช้ผลการตรวจไฟล์ด้านบน)"
fi

if [ "$FAILED" -eq 0 ]; then
  printf '\n\033[32m✅ พร้อมใช้งาน: deploy-notes\033[0m\n'
  exit 0
fi
printf '\n\033[31m❌ ยังไม่พร้อม — ดูข้อ ✗ ด้านบน\033[0m\n'
exit 1
