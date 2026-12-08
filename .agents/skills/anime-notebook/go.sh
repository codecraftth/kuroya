#!/usr/bin/env bash
# Anime Notebook — ติดตั้ง + ตั้งงานไว้ให้ agent อ่าน (.agents/TASK.md)
#   bash .agents/skills/anime-notebook/go.sh "งาน: ..."
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../.." && pwd)"
TASK="${*:-}"
cd "$ROOT" || exit 1
bash "$DIR/install.sh" || exit 1

if [ -n "$TASK" ]; then
  mkdir -p .agents
  {
    echo "# งานที่ต้องทำ (anime-notebook)"
    echo
    echo "$TASK"
    echo
    echo "## กติกา/ไฟล์อ้างอิง"
    echo "- อ่าน .agents/skills/anime-notebook/SKILL.md ก่อนลงมือ"
    echo "- ต้องผ่าน: bash .agents/skills/anime-notebook/install.sh"
    echo "- ห้าม push — ส่งกลับเป็น: git diff > /tmp/anime-notebook-change.patch"
  } > .agents/TASK.md
  echo
  echo "📌 ตั้งงานไว้ที่ .agents/TASK.md → $TASK"
fi
echo
echo "════ พร้อมทำงาน: anime-notebook ════"
echo "สั่ง agent: อ่าน .agents/TASK.md และ .agents/skills/anime-notebook/SKILL.md แล้วลงมือ, ส่งกลับเป็น git diff (ห้าม push)"
