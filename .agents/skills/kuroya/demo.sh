#!/usr/bin/env bash
# kuroya — ทดสอบ workspace + สาธิต + คืนสภาพ (ไม่ผูกกับเว็บ)
#   bash .agents/skills/kuroya/demo.sh [--keep] [--json]
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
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
before() { git status --porcelain | sed 's/^...//' | sort; }
BEFORE="$(before)"
BEFORE_UNTRACKED="$(git ls-files --others --exclude-standard | sort)"

head1 "1/3 ตรวจ workspace"
bash "$DIR/install.sh" --quiet >/dev/null 2>&1 && pass "install: workspace พร้อม" || { fail "install ไม่ผ่าน"; FAILED=1; }

head1 "2/3 เทสเครื่องมือกลาง"
if [ -n "$PY" ]; then
  "$PY" -m py_compile scripts/*.py 2>/dev/null && pass "python compile (scripts/*.py)" || { fail "python compile"; FAILED=1; }
  "$PY" scripts/agent_memory.py brief >/dev/null 2>&1 && pass "agent_memory brief" || { fail "agent_memory brief"; FAILED=1; }
  "$PY" scripts/agent_memory.py verify >/dev/null 2>&1 && pass "agent_memory verify (บันทึกผล)" || { fail "verify"; FAILED=1; }
  # verify เขียนไฟล์ความจำ → อัปเดต snapshot เพื่อไม่ให้นับเป็น diff จากสาธิต
  BEFORE="$(before)"; BEFORE_UNTRACKED="$(git ls-files --others --exclude-standard | sort)"
else
  fail "ไม่มี python — ข้ามการเทส"; FAILED=1
fi
for sh in "$DIR"/*.sh; do bash -n "$sh" && pass "syntax: $(basename "$sh")" || { fail "syntax: $sh"; FAILED=1; }; done

head1 "3/3 สาธิต + คืนสภาพ"
DEMO_FILE=".agents/skills/$SKILL_NAME/.demo-check.txt"
printf 'demo %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$DEMO_FILE"
[ -f "$DEMO_FILE" ] && pass "เขียนไฟล์ทดสอบชั่วคราวได้" || { fail "เขียนไฟล์ไม่ได้"; FAILED=1; }
if [ "$KEEP" -eq 1 ]; then
  echo "  (--keep) เก็บไฟล์ตัวอย่างไว้"
else
  rm -f "$DEMO_FILE"
  comm -13 <(printf '%s\n' "$BEFORE_UNTRACKED") <(git ls-files --others --exclude-standard | sort) \
    | while IFS= read -r f; do [ -n "$f" ] && [ -f "$f" ] && rm -f "$f"; done
  [ "$(before)" = "$BEFORE" ] && pass "คืนสภาพแล้ว (working tree เหมือนเดิม)" || { fail "สถานะไม่ตรง"; FAILED=1; }
fi

# ---------------- พร้อมใช้ทันที
if [ ! -f .agents/TASK.md ]; then
  mkdir -p .agents
  cat > .agents/TASK.md <<'TASK'
# งานที่ต้องทำ

<!-- เขียนงานตรงนี้ 1-3 บรรทัด -->

## วิธีทำงาน
- อ่าน .agents/skills/kuroya/SKILL.md
- อ่านไฟล์จริงก่อนแก้ เปลี่ยนให้น้อยที่สุด
- ทดสอบสิ่งที่แก้
- ห้าม push — ส่งกลับเป็น: git diff > /tmp/kuroya-change.patch
TASK
  pass "สร้าง .agents/TASK.md (เทมเพลต)"
fi

STATUS="ready"; [ "$FAILED" -ne 0 ] && STATUS="failed"
if [ "$JSON" -eq 1 ]; then
  printf '{"status":"%s","repo":"%s","branch":"%s","task":".agents/TASK.md","failed":%d}\n' \
    "$STATUS" "$ROOT" "$(git rev-parse --abbrev-ref HEAD 2>/dev/null)" "$FAILED"
else
  printf '\n%s════ พร้อมใช้งาน ════%s\n' "$BOLD" "$RST"
  printf '  repo   : %s\n' "$ROOT"
  printf '  branch : %s\n' "$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '-')"
  printf '  งาน    : .agents/TASK.md\n'
  printf '\n  %sไม่ต้องพิมพ์คำสั่งเพิ่ม — บอก agent ว่า:%s\n' "$GRN" "$RST"
  printf '    "อ่าน .agents/TASK.md แล้วลงมือ, ทดสอบ, ส่งกลับเป็น git diff (ห้าม push)"\n'
  printf '\n  ตั้งงานใหม่: bash .agents/skills/%s/go.sh "งาน: ..."\n' "$SKILL_NAME"
fi
[ "$FAILED" -eq 0 ] && exit 0 || exit 1
