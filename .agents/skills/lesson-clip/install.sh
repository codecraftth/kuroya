#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# lesson-clip / install.sh — "ตรวจความพร้อมของสกิล" (ไม่แก้อะไร ไม่เริ่มงาน)
# ตรวจ: python3 · ไฟล์สกิลครบ · clip.py ใช้งานได้ · data/lessons.json ถูกต้อง · ที่ว่างดิสก์ · git
#   bash .agents/skills/lesson-clip/install.sh [--quiet]
# exit 0 = พร้อมใช้ · exit 1 = ยังไม่พร้อม
# หมายเหตุ: "ไม่เชื่อมไดรฟ์" ไม่ทำให้ติดตั้งไม่ผ่าน — เป็นแค่คำเตือน (ตามที่ผู้ใช้กำหนด)
# ─────────────────────────────────────────────────────────────
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
QUIET=0; [ "${1:-}" = "--quiet" ] && QUIET=1
PY="$(command -v python3 || command -v python || true)"
say() { [ "$QUIET" -eq 1 ] || printf '%s\n' "$*"; }
ok()  { printf '  \033[32m✓\033[0m %s\n' "$*"; }
bad() { printf '  \033[31m✗\033[0m %s\n' "$*"; }
wrn() { printf '  \033[33m!\033[0m %s\n' "$*"; }
FAILED=0

say "════ lesson-clip · พร้อมใช้หรือยัง @ $ROOT ════"
if [ -n "$PY" ]; then ok "python3: $("$PY" -V 2>&1)"; else bad "ไม่พบ python3 — สกิลใช้ไม่ได้"; FAILED=1; fi
for f in SKILL.md STYLE.md CLIP.md LINT.md clip.py clip.sh preflight.sh install.sh setup.sh demo.sh data/lessons.json; do
  [ -f "$DIR/$f" ] && ok "lesson-clip/$f" || { bad "ขาด $f"; FAILED=1; }
done
[ -x "$DIR/clip.sh" ] && ok "clip.sh รันได้" || { bad "clip.sh ไม่ได้ chmod +x"; FAILED=1; }
if [ -n "$PY" ]; then
  "$PY" -m py_compile "$DIR/clip.py" 2>/dev/null && ok "clip.py คอมไพล์ผ่าน" || { bad "clip.py มี syntax ผิด"; FAILED=1; }
  rm -rf "$DIR/__pycache__"
  N="$("$PY" -c 'import json;print(len(json.load(open("'"$DIR"'/data/lessons.json"))["lessons"]))' 2>/dev/null || echo 0)"
  [ "${N:-0}" -ge 30 ] && ok "บทเรียนใน data: $N" || { bad "data/lessons.json มี ${N:-0} บท (ต้องมี 30)"; FAILED=1; }
  T="$(mktemp -d)"
  if ( cd "$T" && "$PY" "$DIR/clip.py" lesson --list >/dev/null 2>&1 && "$PY" "$DIR/clip.py" brief >/dev/null 2>&1 ); then
    ok "ทดสอบ lesson/brief ในโฟลเดอร์ชั่วคราวได้"
  else
    bad "clip.py ใช้งานไม่ได้"; FAILED=1
  fi
  rm -rf "$T"
fi
FREE=$(df -m "$ROOT" 2>/dev/null | awk 'NR==2 {print $4}')
[ -n "${FREE:-}" ] && { [ "$FREE" -gt 20 ] && ok "พื้นที่ว่าง ${FREE} MB" || wrn "พื้นที่ว่างเหลือ ${FREE} MB"; }
cd "$ROOT" 2>/dev/null || { bad "เข้า $ROOT ไม่ได้"; FAILED=1; }
if git rev-parse --git-dir >/dev/null 2>&1; then ok "git repo ($(git rev-parse --abbrev-ref HEAD 2>/dev/null))"
else say "  (ไม่ใช่ git repo — ใช้ได้ แต่จะไม่ได้ patch)"; fi

# ไดรฟ์: เตือนเท่านั้น ไม่นับเป็น fail
if [ -f "$ROOT/.clips/drive-index.json" ]; then ok "ไดรฟ์งาน: มี .clips/drive-index.json"
else wrn "ไดรฟ์งาน: ยังไม่ยืนยันการเชื่อม (ติดตั้งผ่าน แต่ก่อนสร้างคลิปต้องเชื่อมก่อน)"; fi

printf '\n'
[ "$FAILED" -eq 0 ] && { printf '\033[32m✅ พร้อมใช้ — ย้ายโฟลเดอร์นี้ไปโปรเจกต์ไหนก็ได้\033[0m\n'; exit 0; }
printf '\033[31m❌ ยังไม่พร้อม — ดูข้อ ✗ ด้านบน\033[0m\n'; exit 1
