#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# onestep / demo.sh — "ทดสอบสกิลทั้งวงจร" ในโฟลเดอร์ชั่วคราว (ไม่แตะโปรเจกต์จริง)
# 1/3 ตรวจความพร้อม (install) · 2/3 task→plan→check→done→ความจำ · 3/3 รับงานแบบคำสั่งเดียว
# ใช้เมื่อ: อยากยืนยันว่าสกิลทำงานครบก่อนเริ่มงานจริง
#   bash .agents/skills/onestep/demo.sh [--json] [--help]
# exit 0 = ทุกอย่างผ่าน
# ─────────────────────────────────────────────────────────────
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
JSON=0
case "${1:-}" in
  --json) JSON=1 ;;
  -h|--help)
    echo "ใช้: bash .agents/skills/onestep/demo.sh [--json]"
    echo "  ทดสอบทั้งวงจรในโฟลเดอร์ชั่วคราว (ไม่แตะ .onestep ของโปรเจกต์จริง)"
    exit 0 ;;
esac
PY="$(command -v python3 || command -v python || true)"
BOLD=$'\033[1m'; GRN=$'\033[32m'; RED=$'\033[31m'; RST=$'\033[0m'
head1() { [ "$JSON" -eq 1 ] || printf '\n%s════ %s ════%s\n' "$BOLD" "$*" "$RST"; }
pass() { [ "$JSON" -eq 1 ] || printf '  %s✓%s %s\n' "$GRN" "$RST" "$*"; }
fail() { [ "$JSON" -eq 1 ] || printf '  %s✗%s %s\n' "$RED" "$RST" "$*"; }
FAILED=0

head1 "1/3 ตรวจความพร้อม"
bash "$DIR/install.sh" --quiet >/dev/null 2>&1 && pass "install ผ่าน" || { fail "install ไม่ผ่าน"; FAILED=1; }

head1 "2/3 วงจรงานครบ (ในโฟลเดอร์ชั่วคราว)"
if [ -n "$PY" ]; then
  T="$(mktemp -d)"; cd "$T" || exit 1
  git init -q 2>/dev/null || true
  mkdir -p src .agents/skills && cp -r "$DIR" .agents/skills/
  printf 'x = 1\n' > src/app.py
  "$PY" .agents/skills/onestep/onestep.py task "เพิ่ม validation ใน src/app.py" >/dev/null 2>&1 && [ -f .onestep/TASK.md ] \
    && pass "task → .onestep/TASK.md" || { fail "task ไม่ทำงาน"; FAILED=1; }
  "$PY" .agents/skills/onestep/onestep.py plan >/dev/null 2>&1 && grep -q 'src/app.py' .onestep/PLAN.md \
    && pass "plan หาไฟล์ที่เกี่ยวได้" || { fail "plan ไม่ทำงาน"; FAILED=1; }
  printf 'y = 2\n' > src/app.py
  "$PY" .agents/skills/onestep/onestep.py check >/dev/null 2>&1 && pass "check: ไฟล์ถูก = ผ่าน" || { fail "check ผิด"; FAILED=1; }
  printf 'def broken(:\n' > src/bad.py
  "$PY" .agents/skills/onestep/onestep.py check >/dev/null 2>&1; RC=$?
  [ "$RC" -eq 1 ] && pass "check: จับ syntax ผิดได้" || { fail "check ไม่จับไฟล์เสีย (exit $RC)"; FAILED=1; }
  rm -f src/bad.py
  "$PY" .agents/skills/onestep/onestep.py done >/dev/null 2>&1 && [ -f .onestep/REPORT.md ] \
    && pass "done → /tmp/onestep.patch + REPORT.md" || { fail "done ไม่ทำงาน"; FAILED=1; }
  # ความจำ: บันทึกการทำงานของตัวเองได้
  if grep -q "action" .onestep/MEMORY.md 2>/dev/null && [ -s .onestep/journal.md ] \
     && "$PY" .agents/skills/onestep/onestep.py recall --tag action 2>/dev/null | grep -q "done"; then
    pass "ความจำบันทึกการทำงานเอง (MEMORY.md + journal.md)"
  else fail "ความจำไม่บันทึกการทำงาน"; FAILED=1; fi
  # โหมดสั้น: ผลลัพธ์ไม่เกิน 1 บรรทัด
  BR="$("$PY" .agents/skills/onestep/onestep.py check --brief 2>/dev/null | wc -l | tr -d ' ')"
  [ "$BR" -le 1 ] && pass "โหมดสั้น (--brief) = $BR บรรทัด" || { fail "--brief ยาวเกิน ($BR บรรทัด)"; FAILED=1; }
  cd /; rm -rf "$T"
else
  fail "ไม่มี python3"; FAILED=1
fi

head1 "3/3 รับงานแบบคำสั่งเดียว (โฟลเดอร์ชั่วคราว ไม่แตะ .onestep ของจริง)"
W="$(mktemp -d)"; mkdir -p "$W/.agents/skills" && cp -r "$DIR" "$W/.agents/skills/"
OUT="$( cd "$W" && bash .agents/skills/onestep/onestep.sh --brief "ตรวจว่าสกิลพร้อม" 2>/dev/null )"
[ -f "$W/.onestep/TASK.md" ] && pass "เขียน .onestep/TASK.md ในโฟลเดอร์ทดสอบ" || { fail "ไม่เขียน TASK.md"; FAILED=1; }
rm -rf "$W"
case "$OUT" in
  "พร้อมทำงาน"*) pass "onestep.sh ตอบ: $OUT" ;;
  *) fail "onestep.sh ไม่ตอบพร้อมทำงาน: $OUT"; FAILED=1 ;;
esac

STATUS="ready"; [ "$FAILED" -ne 0 ] && STATUS="failed"
if [ "$JSON" -eq 1 ]; then
  printf '{"status":"%s","project":"%s","skill":"onestep","failed":%d}\n' "$STATUS" "$ROOT" "$FAILED"
else
  printf '\n%s════ %s ════%s\n' "$BOLD" "$([ "$FAILED" -eq 0 ] && echo '✅ พร้อมทำงาน — ทำจนจบได้เลย' || echo '❌ ยังมีข้อไม่ผ่าน')" "$RST"
  printf '\n  รับงานครั้งเดียว: bash .agents/skills/onestep/onestep.sh "งาน: <งานที่ต้องการ>"\n'
  printf '  agent จะทำต่อเอง: plan → แก้ → check → review → done\n'
fi
[ "$FAILED" -eq 0 ] && exit 0 || exit 1
