#!/usr/bin/env bash
# kuroya — ทดสอบสกิลแบบพกพา: ติดตั้ง/ความจำ/สาธิต/คืนสภาพ (ไม่ต้องมีrepo นี้)
#   bash .agents/skills/kuroya/demo.sh [--keep] [--json]
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"   # .agents/skills/<slug> → project root
SKILL_NAME="$(basename "$DIR")"
KEEP=0; JSON=0
for a in "$@"; do case "$a" in --keep) KEEP=1;; --json) JSON=1;; esac; done
PY="$(command -v python3 || command -v python || true)"
cd "$ROOT" || { echo "✗ cd $ROOT ไม่ได้"; exit 1; }

BOLD=$'\033[1m'; GRN=$'\033[32m'; RED=$'\033[31m'; RST=$'\033[0m'
head1() { [ "$JSON" -eq 1 ] || printf '\n%s════ %s ════%s\n' "$BOLD" "$*" "$RST"; }
pass() { [ "$JSON" -eq 1 ] || printf '  %s✓%s %s\n' "$GRN" "$RST" "$*"; }
fail() { [ "$JSON" -eq 1 ] || printf '  %s✗%s %s\n' "$RED" "$RST" "$*"; }
FAILED=0
before() { git status --porcelain 2>/dev/null | sed 's/^...//' | sort; }
BEFORE="$(before)"

head1 "1/4 ตรวจความพร้อม"
bash "$DIR/install.sh" --quiet >/dev/null 2>&1 && pass "install: พร้อมใช้" || { fail "install ไม่ผ่าน"; FAILED=1; }

head1 "2/4 ทดสอบความจำ (แยกโฟลเดอร์ชั่วคราว ไม่แตะโปรเจกต์จริง)"
if [ -n "$PY" ]; then
  TMP="$(mktemp -d)"
  mkdir -p "$TMP/.agents/skills" && cp -r "$DIR" "$TMP/.agents/skills/"
  if ( cd "$TMP" && "$PY" .agents/skills/kuroya/memory.py learn "demo fact" --tag fact >/dev/null \
        && "$PY" .agents/skills/kuroya/memory.py recall demo >/dev/null \
        && "$PY" .agents/skills/kuroya/memory.py brief >/dev/null ); then
    pass "learn / recall / brief ทำงาน"
  else
    fail "memory.py ทำงานผิด"; FAILED=1
  fi
  rm -rf "$TMP"
  bash -n "$DIR/demo.sh" && pass "syntax: demo.sh" || { fail "syntax demo.sh"; FAILED=1; }
  bash -n "$DIR/go.sh" && pass "syntax: go.sh" || { fail "syntax go.sh"; FAILED=1; }
else
  fail "ไม่มี python"; FAILED=1
fi

head1 "3/4 ตัวช่วยเขียนโค้ด (code.py)"
CP="$DIR/code.py"; PYF="$(command -v python3 || command -v python || true)"
if [ -n "$PYF" ]; then
  CTMP="$(mktemp -d)"
  printf 'x = 1\n' > "$CTMP/ok.py"
  printf 'def broken(:\n' > "$CTMP/bad.py"
  # ใช้ --syntax-only --paths → ผลแน่นอน ไม่ขึ้นกับว่าเครื่องมี pytest/ruff/npm อะไร
  ( cd "$CTMP" && "$PYF" "$CP" scan --json >/dev/null 2>&1 ) \
    && pass "scan อ่านโปรเจกต์ได้" || { fail "scan ไม่ทำงาน"; FAILED=1; }
  ( cd "$CTMP" && "$PYF" "$CP" plan "งานสาธิต" >/dev/null 2>&1 && [ -f .agent/PLAN.md ] ) \
    && pass "plan เขียน .agent/PLAN.md" || { fail "plan ไม่ทำงาน"; FAILED=1; }

  ( cd "$CTMP" && "$PYF" "$CP" check --syntax-only --paths ok.py >/dev/null 2>&1 ); RC_OK=$?
  [ "$RC_OK" -eq 0 ] && pass "check: ไฟล์ถูก = ผ่าน (exit 0)" \
    || { fail "check ผิดพลาดกับไฟล์ที่ถูก (exit $RC_OK)"; FAILED=1; }

  ( cd "$CTMP" && "$PYF" "$CP" check --syntax-only --paths bad.py >/dev/null 2>&1 ); RC_BAD=$?
  [ "$RC_BAD" -eq 1 ] && pass "check: จับ syntax ผิดได้ (exit 1)" \
    || { fail "check ไม่จับไฟล์เสีย (exit $RC_BAD)"; FAILED=1; }
  rm -rf "$CTMP"
else
  fail "ไม่มี python (code.py ใช้ไม่ได้)"; FAILED=1
fi

# ถ้าอยู่ใน repo จริง ใช้ repo นั้น; ถ้าไม่ใช่ ให้สาธิตในโฟลเดอร์ชั่วคราว
TOP="$(git rev-parse --show-toplevel 2>/dev/null || true)"
if [ -n "$TOP" ] && [ "$(cd "$TOP" && pwd)" = "$(cd "$ROOT" && pwd)" ]; then
  WORK="$ROOT"; SANDBOX=0
else
  WORK="$(mktemp -d)"; SANDBOX=1
fi
cd "$WORK" || exit 1
head1 "4/4 สาธิตในโปรเจกต์ + คืนสภาพ (${WORK})"
DEMO=".agent/.demo-check.txt"
mkdir -p .agent && printf 'demo\n' > "$DEMO"
[ -f "$DEMO" ] && pass "เขียนไฟล์ทดสอบในโปรเจกต์ได้" || { fail "เขียนไม่ได้"; FAILED=1; }
if [ "$KEEP" -eq 1 ]; then
  echo "  (--keep) เก็บไฟล์ไว้"
else
  rm -f "$DEMO"
  if [ "$SANDBOX" = "1" ]; then
    LEFT=$(find . -type f -not -path "./.agents/*" | wc -l | tr -d ' ')
    [ "$LEFT" -eq 0 ] && pass "คืนสภาพแล้ว (sandbox ว่าง)" || { fail "ยังมีไฟล์ค้าง $LEFT"; FAILED=1; }
  else
    [ "$(before)" = "$BEFORE" ] && pass "คืนสภาพแล้ว" || { fail "สถานะไม่ตรง"; FAILED=1; }
  fi
fi

if [ "$SANDBOX" = "0" ] && [ ! -f .agent/TASK.md ]; then
  printf '  (ยังไม่มี .agent/TASK.md — สร้างให้ตอนคุณสั่งงานด้วย go.sh "งาน: ...")\n'
fi

STATUS="ready"; [ "$FAILED" -ne 0 ] && STATUS="failed"
if [ "$JSON" -eq 1 ]; then
  printf '{"status":"%s","project":"%s","task":".agent/TASK.md","failed":%d}\n' "$STATUS" "$ROOT" "$FAILED"
else
  printf '\n%s════ พร้อมใช้งาน ════%s\n' "$BOLD" "$RST"
  printf '  project: %s\n' "${TOP:-$ROOT}"
  if [ -s .agent/TASK.md ] && ! grep -q 'เขียนงานตรงนี้' .agent/TASK.md 2>/dev/null; then
    printf '  งาน    : .agent/TASK.md (มีงานแล้ว)\n'
    printf '\n  %sสั่ง agent ต่อได้เลย:%s\n' "$GRN" "$RST"
    printf '    "อ่าน .agent/TASK.md แล้วลงมือทำจนจบ, ทดสอบ, ส่งกลับเป็น git diff (ห้าม push)"\n'
  else
    printf '  งาน    : (ยังไม่มี)\n'
    printf '\n  %sขั้นต่อไป — เลือกอย่างใดอย่างหนึ่ง (ไม่ต้องถามกลับว่าเอาแบบไหน):%s\n' "$GRN" "$RST"
    printf '    ตั้งงานแล้วให้ลงมือเลย: bash .agents/skills/%s/go.sh "งาน: <งานที่ต้องการ>"\n' "$SKILL_NAME"
    printf '    ให้ agent สำรวจ+เสนอแนะ: bash .agents/skills/%s/go.sh "สำรวจโปรเจกต์ สรุปสิ่งที่ควรปรับ แล้วเสนอแผน"\n' "$SKILL_NAME"
  fi
  printf '\n  หรือใช้เอง: python3 .agents/skills/%s/code.py auto | check | review\n' "$SKILL_NAME"
fi
[ "${SANDBOX:-0}" = "1" ] && rm -rf "$WORK"
[ "$FAILED" -eq 0 ] && exit 0 || exit 1
