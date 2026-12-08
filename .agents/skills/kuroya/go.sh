#!/usr/bin/env bash
# kuroya — รับงานแล้วตอบกลับ "พร้อมทำงาน" ในครั้งเดียว ไม่ถามกลับ
#   bash .agents/skills/kuroya/go.sh "งาน: ..."
#   echo "งาน..." | bash .agents/skills/kuroya/go.sh
#   bash .agents/skills/kuroya/go.sh --brief "งาน: ..."     # บรรทัดเดียว สำหรับวางในแชท
#   bash .agents/skills/kuroya/go.sh --json "งาน: ..."      # เครื่องอ่าน
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"   # .agents/skills/<slug> → project root
SLUG="$(basename "$DIR")"

BRIEF=0; JSON=0; ARGS=()
for a in "$@"; do
  case "$a" in
    --brief) BRIEF=1 ;;
    --json)  JSON=1 ;;
    *)       ARGS+=("$a") ;;
  esac
done
TASK="${ARGS[*]:-}"
TASK="$(printf '%s' "$TASK" | sed 's/^[[:space:]]*งาน[[:space:]]*:[[:space:]]*//')"

# รับงานจาก stdin ได้ (กรณีวางข้อความยาว ๆ หรือ heredoc)
if [ -z "$TASK" ] && [ ! -t 0 ]; then
  TASK="$(cat 2>/dev/null | tr '\n' ' ' | sed 's/  */ /g; s/^ *//; s/ *$//')"
fi
# ถ้าไม่มีงานเลย → ใช้จากไฟล์ที่วางไว้ก่อนหน้า (.agent/TASK.md) หรือโฟลเดอร์ inbox
if [ -z "$TASK" ]; then
  for f in .agent/TASK.md .agent/inbox.txt TASK.txt; do
    [ -s "$f" ] || continue
    BODY="$(sed '1,2d' "$f" 2>/dev/null | sed '/## วิธีทำงาน/,$d' | tr '\n' ' ' | sed 's/<!--.*-->//g; s/  */ /g; s/^ *//; s/ *$//')"
    [ -n "$BODY" ] && { TASK="$BODY"; break; }
  done
fi

cd "$ROOT" || exit 1
bash "$DIR/install.sh" --quiet >/dev/null 2>&1 || { echo "❌ install check ไม่ผ่าน — รัน: bash $DIR/install.sh"; exit 1; }
PY="$(command -v python3 || command -v python || true)"

mkdir -p .agent
if [ -z "$TASK" ]; then
  TASK="สำรวจโปรเจกต์นี้ สรุปสิ่งที่ควรปรับปรุง และลงมือทำส่วนที่ชัดเจนที่สุด (ไม่ต้องถามกลับ)"
fi

if [ -n "$TASK" ]; then
  {
    echo "# งานที่ต้องทำ"
    echo
    echo "$TASK"
    echo
    echo "## วิธีทำงาน"
    echo "- อ่าน .agents/skills/$SLUG/SKILL.md และ .agent/PLAN.md"
    echo "- อ่านไฟล์จริงก่อนแก้ เปลี่ยนให้น้อยที่สุด"
    echo "- ทดสอบสิ่งที่แก้"
    echo "- ห้าม push — ส่งกลับเป็น: git diff > /tmp/change.patch"
    echo "- ทำจนจบแล้วรายงาน 4 บรรทัด: แก้อะไร/ไฟล์ไหน · ทดสอบอะไรผ่าน · patch อยู่ไหน · อะไรยังไม่ได้ทำ"
  } > .agent/TASK.md
  [ -n "$PY" ] && "$PY" "$DIR/memory.py" learn "งานปัจจุบัน: $TASK" --tag todo --key task >/dev/null 2>&1
fi

# วิเคราะห์ + วางแผนทันที (scan + ไฟล์ที่เกี่ยว + ขั้นตอน → .agent/PLAN.md)
PLAN_OK=0
if [ -n "$PY" ]; then
  if "$PY" "$DIR/code.py" auto "$TASK" >/dev/null 2>&1; then PLAN_OK=1; fi
fi
FILES="$(sed -n '/## ไฟล์ที่น่าจะเกี่ยว/,/## สิ่งที่ควรทำ/p' .agent/PLAN.md 2>/dev/null \
  | grep -o '^- `[^`]*`' | sed 's/^- `//; s/`$//' | head -5 | paste -sd', ' - 2>/dev/null || true)"
FILES="$(printf '%s' "$FILES" | sed 's/,  */, /g; s/^, *//; s/, *$//')"

STATUS="ready"; [ "$PLAN_OK" -eq 1 ] || STATUS="plan_failed"

if [ "$JSON" -eq 1 ]; then
  esc() { printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'; }
  printf '{"status":"%s","project":"%s","task":"%s","plan":".agent/PLAN.md","files":"%s"}\n' \
    "$STATUS" "$ROOT" "$(esc "$TASK")" "$(esc "$FILES")"
  exit 0
fi

if [ "$BRIEF" -eq 1 ]; then
  printf 'พร้อมทำงาน | งาน: %s | ไฟล์: %s | แผน: .agent/PLAN.md | เริ่มได้เลย\n' \
    "${TASK:-(ดู .agent/TASK.md)}" "${FILES:-ยังไม่ระบุ}"
  exit 0
fi

echo
echo "════ ✅ พร้อมทำงาน ════"
echo "  project : $ROOT"
echo "  งาน     : ${TASK:-(ยังไม่มี — ใส่ข้อความหลังคำสั่ง หรือ echo \"งาน...\" | bash $DIR/go.sh)}"
[ -f .agent/TASK.md ] && echo "  task    : .agent/TASK.md"
echo "  แผน     : .agent/PLAN.md $([ "$PLAN_OK" -eq 1 ] && echo '(ไฟล์ที่เกี่ยว + ขั้นตอน + คำสั่งตรวจ)')"
[ -n "${FILES:-}" ] && echo "  ไฟล์ที่เกี่ยว: $FILES"
echo
echo "  ขั้นต่อไป: agent อ่าน .agent/TASK.md + .agent/PLAN.md แล้วลงมือจนจบ"
echo "            ทดสอบ → python3 .agents/skills/$SLUG/code.py check"
echo "            ตรวจก่อนส่ง → python3 .agents/skills/$SLUG/code.py review"
echo "            ส่งกลับ → git diff > /tmp/change.patch (ห้าม push)"
