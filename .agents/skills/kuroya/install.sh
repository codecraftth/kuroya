#!/usr/bin/env bash
# kuroya — ตรวจความพร้อมของ workspace (ไม่ผูกกับเว็บ)
#   bash .agents/skills/kuroya/install.sh [--quiet]
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
QUIET=0; [ "${1:-}" = "--quiet" ] && QUIET=1
PY="$(command -v python3 || command -v python || true)"
cd "$ROOT" || { echo "✗ cd $ROOT ไม่ได้"; exit 1; }

say() { [ "$QUIET" -eq 1 ] || printf '%s\n' "$*"; }
ok()  { printf '  \033[32m✓\033[0m %s\n' "$*"; }
bad() { printf '  \033[31m✗\033[0m %s\n' "$*"; }
FAILED=0

say "════ kuroya · workspace check @ $ROOT ════"

# 1) git repo
if git rev-parse --git-dir >/dev/null 2>&1; then
  ok "git repo (branch: $(git rev-parse --abbrev-ref HEAD 2>/dev/null))"
else
  bad "ไม่ใช่ git repo"; FAILED=1
fi

# 2) ไฟล์กลางของ workspace
for f in AGENTS.md .agents/memory/index.json; do
  [ -f "$f" ] && ok "$f" || { bad "ขาด $f (แตก kuroya-skill.zip ที่ root repo)"; FAILED=1; }
done

# 3) สคริปต์ที่ใช้บ่อย (ไม่บังคับทั้งหมด)
[ -n "$PY" ] && ok "python: $PY" || { bad "ไม่มี python3"; FAILED=1; }
for s in scripts/agent_memory.py; do
  [ -f "$s" ] && ok "$s" || { bad "ขาด $s"; FAILED=1; }
done

# 4) พื้นที่ทำงาน
LIMIT="${WORKSPACE_LIMIT_MB:-128}"
USED=$(du -sm "$ROOT" 2>/dev/null | cut -f1 || echo "")
if [ -n "$USED" ]; then
  if [ "$USED" -gt "$LIMIT" ]; then
    printf '  \033[33m⚠ %s MB > %s MB — ระวัง workspace over budget\033[0m\n' "$USED" "$LIMIT"
    echo "    ถ้าเป็น clone เพื่อทดสอบ ให้ลบ: rm -rf /tmp/kuroya /tmp/*/kuroya"
  else
    ok "พื้นที่ ${USED} MB / ${LIMIT} MB"
  fi
fi

# 5) ไฟล์ค้างที่ไม่ได้ตั้งใจ
DIRTY=$(git status --porcelain | wc -l | tr -d ' ')
if [ "$DIRTY" -eq 0 ]; then ok "working tree สะอาด"
else printf '  \033[33m• มีไฟล์ค้าง %s รายการ (ตรวจด้วย git status)\033[0m\n' "$DIRTY"; fi

printf '\n'
[ "$FAILED" -eq 0 ] && { printf '\033[32m✅ workspace พร้อม\033[0m\n'; exit 0; }
printf '\033[31m❌ ยังไม่พร้อม — ดูข้อ ✗ ด้านบน\033[0m\n'; exit 1
