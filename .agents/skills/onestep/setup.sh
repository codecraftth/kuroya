#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# onestep / setup.sh — "ติดตั้งให้เสร็จแล้วหยุด" (ไม่ถาม ไม่เริ่มงาน)
# ใช้เมื่อ: เพิ่งโคลน repo มา และต้องการให้สกิลพร้อมใช้ทันทีในคำสั่งเดียว
#   bash .agents/skills/onestep/setup.sh            # ติดตั้ง + ตรวจ + หยุด
#   bash .agents/skills/onestep/setup.sh --json
# exit 0 = ติดตั้งเสร็จพร้อมใช้ · exit 1 = มีปัญหา (ดูบรรทัด ✗)
# ─────────────────────────────────────────────────────────────
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
SLUG="$(basename "$DIR")"
JSON=0; [ "${1:-}" = "--json" ] && JSON=1
PY="$(command -v python3 || command -v python || true)"
BOLD=$'\033[1m'; GRN=$'\033[32m'; RED=$'\033[31m'; RST=$'\033[0m'

ok()   { [ "$JSON" -eq 1 ] || printf '  %s✓%s %s\n' "$GRN" "$RST" "$*"; }
bad()  { [ "$JSON" -eq 1 ] || printf '  %s✗%s %s\n' "$RED" "$RST" "$*"; }
done_() {  # done_ <status> <failed>
  if [ "$JSON" -eq 1 ]; then
    printf '{"status":"%s","failed":%d,"project":"%s","skill":"%s","next":"bash .agents/skills/%s/onestep.sh \\"งาน: ...\\""}\n' \
      "$1" "$2" "$ROOT" "$SLUG" "$SLUG"
  else
    printf '\n%s════ %s ════%s\n' "$BOLD" \
      "$([ "$2" -eq 0 ] && echo '✅ ติดตั้งเสร็จ — พร้อมใช้ (หยุดตรงนี้ ไม่ได้เริ่มงาน)' || echo '❌ ติดตั้งไม่สำเร็จ — ดูข้อ ✗ ด้านบน')" "$RST"
    [ "$2" -eq 0 ] && printf '\n  เริ่มงานเมื่อพร้อม: bash .agents/skills/%s/onestep.sh "งาน: <งานที่ต้องการ>"\n' "$SLUG"
  fi
  exit "$([ "$2" -eq 0 ] && echo 0 || echo 1)"
}

cd "$ROOT" || { bad "เข้าโฟลเดอร์โปรเจกต์ไม่ได้: $ROOT"; done_ failed 1; }
[ "$JSON" -eq 1 ] || printf '%s════ onestep · ติดตั้ง ════%s\n  project: %s\n' "$BOLD" "$RST" "$ROOT"

# 1) python3 (จำเป็น)
if [ -n "$PY" ]; then ok "python: $PY ($("$PY" -V 2>&1))"; else bad "ไม่พบ python3 — ติดตั้งก่อน: apt install python3"; done_ failed 1; fi

# 2) ไฟล์สกิลครบ
MISS=0
for f in SKILL.md onestep.py onestep.sh install.sh demo.sh sync.sh; do
  [ -f "$DIR/$f" ] || { bad "ขาดไฟล์ $f"; MISS=1; }
done
[ "$MISS" -eq 0 ] && ok "ไฟล์สกิลครบ (7 ไฟล์หลัก)"

# 3) ให้สิทธิ์รันสคริปต์ (จำเป็นเมื่อโคลนจากบางระบบ)
chmod +x "$DIR"/*.sh 2>/dev/null && ok "ตั้งสิทธิ์รันสคริปต์แล้ว"

# 4) ตรวจความพร้อมของสกิล
if bash "$DIR/install.sh" --quiet >/dev/null 2>&1; then ok "install check ผ่าน"; else bad "install check ไม่ผ่าน — รัน: bash .agents/skills/$SLUG/install.sh"; MISS=1; fi

# 5) ความจำ/สถานะใช้ได้ (ทดสอบในโฟลเดอร์ชั่วคราว ไม่แตะ .onestep ของจริง)
T="$(mktemp -d)"
if ( cd "$T" && "$PY" "$DIR/onestep.py" task "setup check" >/dev/null 2>&1 && [ -f .onestep/TASK.md ] ); then
  ok "ความจำ/สถานะทำงาน (.onestep/)"
else
  bad "ความจำ/สถานะใช้งานไม่ได้"; MISS=1
fi
rm -rf "$T"

# 6) git (ไม่บังคับ — ใช้ทำ patch)
if git rev-parse --git-dir >/dev/null 2>&1; then ok "git repo ($(git rev-parse --abbrev-ref HEAD 2>/dev/null))"; else ok "ไม่มี git (ใช้ได้ แต่จะไม่ได้ patch)"; fi

[ "$MISS" -eq 0 ] && done_ ready 0 || done_ failed 1
