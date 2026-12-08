#!/usr/bin/env bash
# kuroya — ตั้งงานไว้ให้ agent อ่าน (.agent/TASK.md) ใช้ได้ทุกโปรเจกต์
#   bash .agents/skills/kuroya/go.sh "งาน: ..."
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"   # .agents/skills/<slug> → project root
TASK="${*:-}"
cd "$ROOT" || exit 1
bash "$DIR/install.sh" --quiet || exit 1

if [ -n "$TASK" ]; then
  mkdir -p .agent
  {
    echo "# งานที่ต้องทำ"
    echo
    echo "$TASK"
    echo
    echo "## วิธีทำงาน"
    echo "- อ่าน .agents/skills/kuroya/SKILL.md"
    echo "- อ่านไฟล์จริงก่อนแก้ เปลี่ยนให้น้อยที่สุด"
    echo "- ทดสอบสิ่งที่แก้"
    echo "- ห้าม push — ส่งกลับเป็น: git diff > /tmp/change.patch"
  } > .agent/TASK.md
  PY="$(command -v python3 || command -v python || true)"
  [ -n "$PY" ] && "$PY" "$DIR/memory.py" learn "งานปัจจุบัน: $TASK" --tag todo --key task >/dev/null 2>&1
  echo "📌 ตั้งงานไว้ที่ .agent/TASK.md → $TASK"
fi

PY2="$(command -v python3 || command -v python || true)"
# วิเคราะห์งานให้เลย ไม่ต้องรอสั่งซ้ำ (scan + หาไฟล์ + แผน → .agent/PLAN.md)
if [ -n "$PY2" ]; then "$PY2" "$DIR/code.py" auto "$TASK" >/dev/null 2>&1 || true; fi

echo
echo "════ พร้อมทำงาน ════"
echo "  project: $ROOT"
echo "  งาน    : ${TASK:-'(ดู .agent/TASK.md)'}"
[ -f .agent/PLAN.md ] && echo "  แผน    : .agent/PLAN.md (Files + ขั้นตอน + คำสั่งตรวจ พร้อมแล้ว)"
echo
echo "ลงมือได้เลย — agent อ่าน .agent/TASK.md + .agent/PLAN.md แล้วทำจนจบ, ทดสอบ, ส่งกลับเป็น git diff (ห้าม push)"
