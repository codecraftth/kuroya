#!/usr/bin/env bash
# CODECRAFT — คำสั่งเดียวจบ: เตรียม repo + ติดตั้ง + ตรวจ + รับงาน
#
#   bash .agents/skills/codecraft/go.sh                       # เตรียมให้พร้อมแล้วรอรับงาน
#   bash .agents/skills/codecraft/go.sh "เพิ่มเมนู ผลการเรียน"   # เตรียม + ตั้งงานไว้ให้ agent อ่าน
#
# ใช้ร่วมกับ clone บรรทัดเดียว:
#   git clone --depth 1 -b arena/57222170-kuroya https://github.com/codecraftth/kuroya.git ./kuroya \
#     && cd kuroya && bash .agents/skills/codecraft/go.sh "งานที่ต้องทำ"

set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
TASK="${*:-}"
cd "$ROOT" || { echo "cd $ROOT ไม่ได้"; exit 1; }

echo "════════ CODECRAFT · one-command bootstrap ════════"
bash "$DIR/install.sh" || exit 1

# ------------------------------------------------------------------ ตั้งงาน
if [ -n "$TASK" ]; then
  {
    echo "# งานที่ต้องทำ"
    echo
    echo "$TASK"
    echo
    echo "## กติกา (จาก AGENTS.md / SKILL.md)"
    echo "- เมนู/router → codecraft/assets/packed-main-v1/cc-compact-app-v90.js"
    echo "- คำแปล EN ของเมนู → cc-nav-groups-v1.js (GROUPS/LABELS)"
    echo "- เพิ่มเมนูต้องแก้ 5 จุด: routePages, render(), breadcrumb, active, คำแปล EN"
    echo "- แก้ JS/CSS ต้อง bump: python3 scripts/bump_version.py --slug <ชื่อ>-v<N> --apply"
    echo "- ต้องผ่าน: check_links.py + bump_version.py --check"
    echo "- ห้าม push — ส่งกลับเป็น: git diff > /tmp/codecraft-change.patch"
  } > .agents/TASK.md
  echo
  echo "📌 ตั้งงานไว้ที่ .agents/TASK.md"
  echo "   $TASK"
fi

# ------------------------------------------------------------------ สรุปให้ agent ใช้ต่อ
CACHE="$(grep -o "const CURRENT='[^']*'" codecraft/sw.js 2>/dev/null | head -1 | cut -d"'" -f2)"
echo
echo "════════ พร้อมทำงาน ════════"
echo "repo    : $ROOT"
echo "branch  : $(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '-')"
echo "cache   : ${CACHE:-?}"
echo "งาน     : $([ -n "$TASK" ] && echo "$TASK" || echo '(ยังไม่ระบุ — ดู .agents/TASK.md)')"
cat <<'AGENT'

สั่ง agent (วางเป็นข้อความ):
  อ่าน .agents/TASK.md, AGENTS.md และ .agents/skills/codecraft/SKILL.md
  แล้วลงมือทำตามสูตร, bump เวอร์ชัน, รัน check 3 ตัวให้ผ่าน,
  ส่งกลับเป็น git diff (ห้าม push) พร้อมรายงานว่าแก้อะไรบ้าง
AGENT
exit 0
