#!/usr/bin/env bash
# kuroya — ตรวจความพร้อมของสกิล (ใช้ได้กับโปรเจกต์ใดก็ได้ ไม่ต้องมี repo นี้)
#   bash .agents/skills/kuroya/install.sh [--quiet]
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"   # .agents/skills/<slug> → project root
QUIET=0; [ "${1:-}" = "--quiet" ] && QUIET=1
PY="$(command -v python3 || command -v python || true)"
cd "$ROOT" || { echo "✗ cd $ROOT ไม่ได้"; exit 1; }

say() { [ "$QUIET" -eq 1 ] || printf '%s\n' "$*"; }
ok()  { printf '  \033[32m✓\033[0m %s\n' "$*"; }
bad() { printf '  \033[31m✗\033[0m %s\n' "$*"; }
FAILED=0

say "════ kuroya · พร้อมใช้หรือยัง @ $ROOT ════"

# 1) python (จำเป็นสำหรับความจำ)
if [ -n "$PY" ]; then ok "python: $PY ($("$PY" -V 2>&1))"
else bad "ไม่พบ python3 — ใช้ได้แค่ไฟล์ข้อความ"; FAILED=1; fi

# 2) ไฟล์ที่สกิลต้องใช้ (อยู่ในโฟลเดอร์สกิลเอง)
for f in SKILL.md memory.py code.py; do
  [ -f "$DIR/$f" ] && ok "$(basename "$DIR")/$f" || { bad "ขาด $f"; FAILED=1; }
done
for s in install.sh go.sh demo.sh; do
  [ -f "$DIR/$s" ] && ok "$(basename "$DIR")/$s" || { bad "ขาด $s"; FAILED=1; }
done

# 3) ความจำใช้งานได้จริง (ทดสอบเขียน/อ่านแบบไม่ทิ้งไฟล์)
if [ -n "$PY" ]; then
  TMP="$(mktemp -d)"
  if ( cd "$TMP" && mkdir -p .agents/skills && cp -r "$DIR" .agents/skills/ \
        && "$PY" .agents/skills/kuroya/memory.py learn "install check" --tag fact >/dev/null \
        && "$PY" .agents/skills/kuroya/memory.py recall install >/dev/null ); then
    ok "memory.py ทำงานได้ (learn/recall)"
  else
    bad "memory.py ใช้งานไม่ได้"; FAILED=1
  fi
  rm -rf "$TMP"
fi

# 3.5) code.py ใช้งานได้
if [ -n "$PY" ]; then
  if ( cd "$ROOT" && "$PY" "$DIR/code.py" scan --json >/dev/null 2>&1 ); then
    ok "code.py ทำงานได้ (scan/plan/check/review)"
  else
    bad "code.py ใช้งานไม่ได้"; FAILED=1
  fi
fi

# 4) พื้นที่ว่าง
FREE=$(df -m "$ROOT" 2>/dev/null | awk 'NR==2 {print $4}')
[ -n "${FREE:-}" ] && { [ "$FREE" -gt 50 ] && ok "พื้นที่ว่าง ${FREE} MB" || { bad "พื้นที่ว่างเหลือ ${FREE} MB"; FAILED=1; }; }

# 5) git (ไม่บังคับ)
if git rev-parse --git-dir >/dev/null 2>&1; then ok "git repo ($(git rev-parse --abbrev-ref HEAD 2>/dev/null))"
else say "  (ไม่ใช่ git repo — ใช้ได้ แต่จะไม่ได้ patch/ประวัติ)"; fi

printf '\n'
[ "$FAILED" -eq 0 ] && { printf '\033[32m✅ พร้อมใช้ — ย้ายโฟลเดอร์นี้ไปโปรเจกต์ไหนก็ได้\033[0m\n'; exit 0; }
printf '\033[31m❌ ยังไม่พร้อม — ดูข้อ ✗ ด้านบน\033[0m\n'; exit 1
