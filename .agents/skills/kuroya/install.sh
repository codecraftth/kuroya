#!/usr/bin/env bash
# CODECRAFT agent bootstrap — ติดตั้งชุดสกิล + ตรวจความพร้อม ในคำสั่งเดียว
#
#   bash .agents/skills/codecraft/install.sh          # หลังโคลน repo แล้ว
#   bash install.sh --quiet                           # เอาไว้ใช้ใน CI
#
# ทำ: แตก kuroya-skill.zip → ตรวจไฟล์ครบ → brief → check_links → bump_version --check
# ถ้าขั้นใดล้มเหลว: exit 1 พร้อมบอกวิธีแก้

set -uo pipefail

QUIET=0
[ "${1:-}" = "--quiet" ] && QUIET=1

say() { [ "$QUIET" -eq 1 ] || printf '%s\n' "$*"; }
ok()   { printf '  \033[32m✓\033[0m %s\n' "$*"; }
bad()  { printf '  \033[31m✗\033[0m %s\n' "$*"; }
box()  { [ "$QUIET" -eq 1 ] || { printf '\n\033[1m%s\033[0m\n' "$*"; }; }

die() {
  bad "$1"
  [ -n "${2:-}" ] && printf '    แก้: %s\n' "$2"
  exit 1
}

PY=""
for c in python3 python; do
  command -v "$c" >/dev/null 2>&1 && { PY="$c"; break; }
done

# ---------------------------------------------------------------- 1. หา root ของ repo
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"   # .agents/skills/codecraft → repo root
cd "$ROOT" || die "cd เข้า $ROOT ไม่ได้"

box "CODECRAFT bootstrap @ $ROOT"

[ -d codecraft ] || die "ไม่พบโฟลเดอร์ codecraft/ — ต้องรันที่ root ของ repo" \
  "แตก zip ผิดที่ หรือยังไม่ได้ cd เข้า repo"

BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '?')"
say "branch: $BRANCH"
case "$BRANCH" in
  arena/57222170-kuroya|main|arena/*) : ;;
  ?) say "  (ไม่ใช่ git repo — ข้ามการตรวจ branch)" ;;
  *) say "  ⚠ branch นี้ไม่ใช่ branch ที่มีชุดสกิลล่าสุด (ปกติคือ arena/57222170-kuroya)" ;;
esac

# ---------------------------------------------------------------- 2. ติดตั้งชุดสกิล
ZIP="$SCRIPT_DIR/kuroya-skill.zip"
box "1/4 ติดตั้งชุดสกิล"
[ -f "$ZIP" ] || die "ไม่พบ $ZIP" "โคลน branch ที่ถูก: git clone -b arena/57222170-kuroya ..."

if command -v unzip >/dev/null 2>&1; then
  unzip -oq "$ZIP" -d "$ROOT" || die "unzip ล้มเหลว"
elif [ -n "$PY" ]; then
  "$PY" -m zipfile -e "$ZIP" "$ROOT" || die "python -m zipfile ล้มเหลว"
else
  die "ไม่มีทั้ง unzip และ python" "ติดตั้ง unzip หรือ python3 ก่อน"
fi
# zip มี HOWTO.txt ติดมา — ไม่ต้องเก็บไว้ใน repo
[ -f HOWTO.txt ] && rm -f HOWTO.txt
for f in .agents/skills/kuroya/SKILL.md AGENTS.md scripts/agent_memory.py .agents/memory/index.json; do
  [ -f "$f" ] || die "ติดตั้งแล้วแต่ขาด $f"
done
ok "ไฟล์ครบ 4 (สกิล, AGENTS.md, scripts/, .agents/memory/)"

# ---------------------------------------------------------------- 3. อ่านความจำ
box "2/4 อ่านความจำ"
if [ -n "$PY" ]; then
  if ! "$PY" scripts/agent_memory.py brief; then
    die "agent_memory.py brief ล้มเหลว"
  fi
  ok "อ่านความจำสำเร็จ"
else
  say "  (ไม่มี python — ข้าม brief; อ่าน .agents/memory/MEMORY.md แทน)"
  [ -f .agents/memory/MEMORY.md ] && head -20 .agents/memory/MEMORY.md
fi

# ---------------------------------------------------------------- 4. ตรวจความพร้อม
FAILED=0
box "3/4 ตรวจ asset / manifest / service worker"
if [ -n "$PY" ] && [ -f scripts/check_links.py ]; then
  if "$PY" scripts/check_links.py --quiet; then ok "check_links ผ่าน"; else bad "check_links ไม่ผ่าน"; FAILED=1; fi
else
  say "  (ข้าม — ไม่มี python หรือสคริปต์)"
fi

box "4/4 ตรวจความสอดคล้องเวอร์ชัน"
if [ -n "$PY" ] && [ -f scripts/bump_version.py ]; then
  if "$PY" scripts/bump_version.py --check; then ok "version ตรงกัน"; else bad "version ไม่ตรง"; FAILED=1; fi
else
  say "  (ข้าม)"
fi

# ---------------------------------------------------------------- สรุป
printf '\n'
if [ "$FAILED" -eq 0 ]; then
  printf '\033[32m✅ พร้อมทำงาน\033[0m — cache/manifest ตรงกัน, asset ครบ\n'
  [ "$QUIET" -eq 1 ] || cat <<'NEXT'

ขั้นต่อไป (วางเป็นข้อความให้ agent):
  "งานที่ต้องทำ: <ระบุงาน>  — แก้ให้ครบตามสูตรใน SKILL.md,
   bump เวอร์ชัน, รัน check 3 ตัว, แล้วส่งกลับเป็น git diff (ห้าม push)"

คำสั่งที่ใช้บ่อย:
  python3 scripts/agent_memory.py brief        # ทบทวนสถานะ+ความจำ
  python3 scripts/agent_memory.py verify       # ตรวจและบันทึกผล
  python3 scripts/serve_codecraft.py --port 8000   # เปิดดูเว็บในเครื่อง
NEXT
  exit 0
fi

printf '\033[31m❌ ยังไม่พร้อม\033[0m — ดูข้อ ✗ ด้านบน\n'
exit 1
