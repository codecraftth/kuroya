#!/usr/bin/env bash
# kuroya — ตั้งงานไว้ให้ agent อ่าน (.agents/TASK.md)
#   bash .agents/skills/kuroya/go.sh "งาน: ..."
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
TASK="${*:-}"
cd "$ROOT" || exit 1
bash "$DIR/install.sh" --quiet || exit 1

if [ -n "$TASK" ]; then
  mkdir -p .agents
  {
    echo "# งานที่ต้องทำ"
    echo
    echo "$TASK"
    echo
    echo "## วิธีทำงาน"
    echo "- อ่าน .agents/skills/kuroya/SKILL.md ก่อนลงมือ"
    echo "- อ่านไฟล์จริงก่อนแก้ เปลี่ยนให้น้อยที่สุด ไม่แตะไฟล์นอกขอบเขต"
    echo "- ทดสอบสิ่งที่แก้ (รันคำสั่ง/ตรวจผลลัพธ์)"
    echo "- ห้าม push — ส่งกลับเป็น: git diff > /tmp/kuroya-change.patch"
  } > .agents/TASK.md
  echo "📌 ตั้งงานไว้ที่ .agents/TASK.md → $TASK"
fi

echo
echo "════ พร้อมทำงาน ════"
echo "  repo   : $ROOT"
echo "  branch : $(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '-')"
echo "  งาน    : ${TASK:-'(ดู .agents/TASK.md)'}"
echo
echo "สั่ง agent: \"อ่าน .agents/TASK.md และ .agents/skills/kuroya/SKILL.md แล้วลงมือ, ส่งกลับเป็น git diff (ห้าม push)\""
