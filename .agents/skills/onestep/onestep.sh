#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# onestep / onestep.sh — "รับงาน" แล้วตอบ พร้อมทำงาน ทันที (ไม่ถามกลับ)
# ทำอะไร: เขียน .onestep/TASK.md → วิเคราะห์โปรเจกต์ → .onestep/PLAN.md → พิมพ์ไฟล์ที่เกี่ยว + คำสั่งตรวจ
# ใช้เมื่อ: ต้องการเริ่มงานใหม่ 1 งาน (ทางเข้าหลักของสกิลนี้)
#   bash .agents/skills/onestep/onestep.sh "งาน: ..."
#   echo "งาน..." | bash .agents/skills/onestep/onestep.sh
#   bash .agents/skills/onestep/onestep.sh --brief "งาน: ..."     # บรรทัดเดียว
#   bash .agents/skills/onestep/onestep.sh --json  "งาน: ..."
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"   # .agents/skills/<slug> → project root
PY="$(command -v python3 || command -v python || true)"
OS="$DIR/onestep.py"

BRIEF=0; JSON=0; ARGS=()
for a in "$@"; do
  case "$a" in
    --brief) BRIEF=1 ;;
    --json)  JSON=1 ;;
    *)       ARGS+=("$a") ;;
  esac
done
[ "${ONESTEP_BRIEF:-0}" = "1" ] && BRIEF=1
TASK="${ARGS[*]:-}"
TASK="$(printf '%s' "$TASK" | sed 's/^[[:space:]]*งาน[[:space:]]*:[[:space:]]*//')"

# รับงานจาก stdin (วางข้อความยาวได้)
if [ -z "$TASK" ] && [ ! -t 0 ]; then
  TASK="$(cat 2>/dev/null | tr '\n' ' ' | sed 's/  */ /g; s/^ *//; s/ *$//')"
fi
cd "$ROOT" || { echo "❌ เข้าโฟลเดอร์โปรเจกต์ไม่ได้: $ROOT"; exit 1; }
[ -n "$PY" ] || { echo "❌ ต้องมี python3 (ตรวจ: python3 -V)"; exit 1; }

# ไม่มีงาน → ทำงานที่ชัดเจนที่สุดให้เอง ไม่ถามกลับ
if [ -z "$TASK" ] && [ -f .onestep/TASK.md ]; then
  TASK="$("$PY" "$OS" brief --json 2>/dev/null | sed 's/.*"task": *"\([^"]*\)".*/\1/')"
fi
[ -z "$TASK" ] && TASK="สำรวจโปรเจกต์ สรุปสิ่งที่ควรปรับปรุง และลงมือทำส่วนที่ชัดเจนที่สุด (ไม่ถามกลับ)"

"$PY" "$OS" task "$TASK" >/dev/null || { echo "❌ ตั้งงานไม่สำเร็จ"; exit 1; }
PLAN_JSON="$("$PY" "$OS" plan --json 2>/dev/null)"
FILES="$(printf '%s' "$PLAN_JSON" | "$PY" -c 'import json,sys; d=json.load(sys.stdin); print(", ".join(d.get("refs",[])[:5]))' 2>/dev/null)"
CMDS="$(printf '%s' "$PLAN_JSON" | "$PY" -c 'import json,sys; d=json.load(sys.stdin); print(", ".join(d.get("commands",[])) or "syntax check อัตโนมัติ")' 2>/dev/null)"

if [ "$JSON" -eq 1 ]; then
  "$PY" - "$ROOT" "$TASK" "$FILES" "$CMDS" <<'PY'
import json, sys
root, task, files, cmds = sys.argv[1:5]
print(json.dumps({"status": "ready", "project": root, "task": task,
                  "files": [f for f in files.split(", ") if f],
                  "checks": cmds, "state": ".onestep/"}, ensure_ascii=False))
PY
  exit 0
fi

if [ "$BRIEF" -eq 1 ]; then
  printf 'พร้อมทำงานและทำจนจบ | งาน: %s | ไฟล์: %s | ตรวจ: %s | สถานะ: .onestep/\n' \
    "$TASK" "${FILES:-ยังไม่ระบุ}" "${CMDS:-syntax}"
  exit 0
fi

# งานค้าง/ทำล่าสุด (สั้น)
LAST="$(ls -t .onestep/memory.json 2>/dev/null >/dev/null && "$PY" "$OS" recall --tag action --limit 2 2>/dev/null | sed 's/^/    /')"
TODO="$("$PY" "$OS" todos 2>/dev/null | head -3)"

cat <<TXT

════ ✅ พร้อมทำงาน — ทำจนจบ ════
  project : $ROOT
  งาน     : $TASK
  ไฟล์    : ${FILES:-ยังไม่ระบุ}
  ตรวจ    : ${CMDS:-syntax check อัตโนมัติ}
  สถานะ   : .onestep/{TASK,PLAN}.md$([ -n "$TODO" ] && [ "$TODO" != "(ไม่มีงานค้าง)" ] && printf '\n  ค้างอยู่  : %s' "$(printf '%s' "$TODO" | tr '\n' ' ' | cut -c1-120)")

  ลำดับที่ agent ต้องทำ (ไม่ต้องสั่งซ้ำ):
    1. อ่าน .onestep/PLAN.md แล้วลงมือแก้ให้จบ
    2. onestep.py check   →  📝 บันทึกผลลง .onestep/MEMORY.md อัตโนมัติ
    3. onestep.py review
    4. onestep.py done    →  /tmp/onestep.patch + .onestep/REPORT.md
  (ใส่ --brief หรือ ONESTEP_BRIEF=1 ถ้าต้องการผลสั้นบรรทัดเดียว)
TXT
