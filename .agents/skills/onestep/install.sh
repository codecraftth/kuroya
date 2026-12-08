#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# onestep / install.sh — "ตรวจความพร้อม" ของสกิล (ไม่แก้อะไร ไม่เริ่มงาน)
# ใช้เมื่อ: เพิ่งคัดลอกสกิลมาแล้วอยากรู้ว่าใช้ได้ไหม
# ตรวจ: python3 · ไฟล์สกิลครบ · สคริปต์รันได้ · task/brief ทำงาน · พื้นที่ดิสก์ · git
#   bash .agents/skills/onestep/install.sh [--quiet]
# exit 0 = พร้อมใช้ · exit 1 = ยังไม่พร้อม (ดูบรรทัด ✗)
# ─────────────────────────────────────────────────────────────
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
QUIET=0; [ "${1:-}" = "--quiet" ] && QUIET=1
PY="$(command -v python3 || command -v python || true)"
say() { [ "$QUIET" -eq 1 ] || printf '%s\n' "$*"; }
ok()  { printf '  \033[32m✓\033[0m %s\n' "$*"; }
bad() { printf '  \033[31m✗\033[0m %s\n' "$*"; }
FAILED=0

say "════ onestep · พร้อมใช้หรือยัง @ $ROOT ════"
if [ -n "$PY" ]; then ok "python: $PY ($("$PY" -V 2>&1))"; else bad "ไม่พบ python3 — สกิลใช้ไม่ได้"; FAILED=1; fi
for f in SKILL.md onestep.py onestep.sh; do
  [ -f "$DIR/$f" ] && ok "onestep/$f" || { bad "ขาด $f"; FAILED=1; }
done
[ -x "$DIR/onestep.sh" ] && ok "onestep.sh รันได้" || { bad "onestep.sh ไม่ได้ chmod +x"; FAILED=1; }
if [ -n "$PY" ]; then
  TMP="$(mktemp -d)"
  if ( cd "$TMP" && "$PY" "$DIR/onestep.py" task "install check" >/dev/null 2>&1 \
        && [ -f .onestep/TASK.md ] && "$PY" "$DIR/onestep.py" brief --json >/dev/null 2>&1 ); then
    ok "ทดสอบ task/brief ในโฟลเดอร์ชั่วคราวได้"
  else
    bad "onestep.py ใช้งานไม่ได้"; FAILED=1
  fi
  rm -rf "$TMP"
fi
FREE=$(df -m "$ROOT" 2>/dev/null | awk 'NR==2 {print $4}')
[ -n "${FREE:-}" ] && { [ "$FREE" -gt 20 ] && ok "พื้นที่ว่าง ${FREE} MB" || { bad "พื้นที่ว่างเหลือ ${FREE} MB"; FAILED=1; }; }
cd "$ROOT" 2>/dev/null || { bad "เข้า $ROOT ไม่ได้"; FAILED=1; }
if git rev-parse --git-dir >/dev/null 2>&1; then ok "git repo ($(git rev-parse --abbrev-ref HEAD 2>/dev/null))"
else say "  (ไม่ใช่ git repo — ใช้ได้ แต่จะไม่ได้ patch)"; fi
printf '\n'
[ "$FAILED" -eq 0 ] && { printf '\033[32m✅ พร้อมใช้ — ย้ายโฟลเดอร์นี้ไปโปรเจกต์ไหนก็ได้\033[0m\n'; exit 0; }
printf '\033[31m❌ ยังไม่พร้อม — ดูข้อ ✗ ด้านบน\033[0m\n'; exit 1
