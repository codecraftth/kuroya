#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# lesson-clip / sync.sh — "อัปเดตสกิล" เป็นเวอร์ชันล่าสุดจาก branch แล้วหยุดทันที
# ไม่เริ่มงาน · ไม่แตะ .clips ของผู้ใช้ · อัปเดตเฉพาะไฟล์ที่ต่าง (sparse checkout)
#   bash .agents/skills/lesson-clip/sync.sh            # อัปเดตแล้วจบ
#   bash .agents/skills/lesson-clip/sync.sh --check    # ดูว่ามีของใหม่ไหม (ไม่แก้อะไร)
#   bash .agents/skills/lesson-clip/sync.sh --json
# สถานะที่คืน: updated · up-to-date · update-available · offline · not-found · no-git
# ─────────────────────────────────────────────────────────────
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
SLUG="$(basename "$DIR")"
REPO="${LESSONCLIP_REPO:-https://github.com/codecraftth/kuroya.git}"
BRANCH="${LESSONCLIP_BRANCH:-arena/57222170-kuroya}"
SUB=".agents/skills/$SLUG"
CHECK=0; JSON=0
for a in "$@"; do
  case "$a" in
    --check) CHECK=1 ;;
    --json)  JSON=1 ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
  esac
done
say()  { [ "$JSON" -eq 1 ] || printf '%s\n' "$*"; }
ok()   { [ "$JSON" -eq 1 ] || printf '  \033[32m✓\033[0m %s\n' "$*"; }
warn() { [ "$JSON" -eq 1 ] || printf '  \033[33m!\033[0m %s\n' "$*"; }
finish() {  # finish <status> <changed> <message> <exit>
  [ "$JSON" -eq 1 ] && printf '{"status":"%s","changed":%d,"skill":"%s","branch":"%s","message":"%s"}\n' \
    "$1" "$2" "$SLUG" "$BRANCH" "$3"
  exit "$4"
}

command -v git >/dev/null 2>&1 || { warn "ไม่มี git — อัปเดตอัตโนมัติไม่ได้ (ใช้ zip แทน)"; finish no-git 0 "ต้องมี git" 1; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

say "════ lesson-clip · sync ════"
say "  repo   : $REPO"
say "  branch : $BRANCH"

if ! git clone -q --depth 1 --filter=blob:none --sparse -b "$BRANCH" "$REPO" "$TMP/src" 2>/dev/null; then
  warn "ดึงข้อมูลไม่ได้ (ไม่มีเน็ต/สิทธิ์) — ใช้ของเดิมต่อ"
  finish offline 0 "โคลนไม่ได้" 1
fi
if ! git -C "$TMP/src" sparse-checkout set "$SUB" >/dev/null 2>&1 || [ ! -d "$TMP/src/$SUB" ]; then
  warn "ไม่พบ $SUB บน branch $BRANCH"
  finish not-found 0 "ไม่พบสกิลบน branch" 1
fi
NEW="$TMP/src/$SUB"; CHANGED=0; LIST=()
while IFS= read -r f; do
  rel="${f#"$NEW"/}"
  case "$rel" in *.zip) continue ;; esac
  cmp -s "$NEW/$rel" "$DIR/$rel" 2>/dev/null || { CHANGED=$((CHANGED+1)); LIST+=("$rel"); }
done < <(find "$NEW" -type f \( -maxdepth 1 -o -path '*/data/*' \) | sort)

if [ "$CHANGED" -eq 0 ]; then say ""; say "✅ สกิลเป็นเวอร์ชันล่าสุดอยู่แล้ว — หยุดทำงาน"; finish up-to-date 0 "ไม่มีอะไรต้องอัปเดต" 0; fi
say ""
if [ "$CHECK" -eq 1 ]; then
  say "มีเวอร์ชันใหม่: $CHANGED ไฟล์"; for f in "${LIST[@]}"; do say "  · $f"; done
  say ""; say "อัปเดตด้วย: bash .agents/skills/$SLUG/sync.sh"
  finish update-available "$CHANGED" "มีของใหม่ $CHANGED ไฟล์" 0
fi
for rel in "${LIST[@]}"; do
  mkdir -p "$(dirname "$DIR/$rel")"
  cp "$NEW/$rel" "$DIR/$rel"
  case "$rel" in *.sh) chmod +x "$DIR/$rel" ;; esac
done
ok "อัปเดต $CHANGED ไฟล์: ${LIST[*]}"
PY="$(command -v python3 || command -v python || true)"
if [ -n "$PY" ] && "$PY" -m py_compile "$DIR/clip.py" 2>/dev/null; then ok "clip.py ใช้งานได้"; else warn "clip.py มีปัญหา — รัน install.sh ดู"; fi
rm -rf "$DIR/__pycache__"
say ""; say "✅ อัปเดตสกิลแล้ว — หยุดทำงาน (ไม่ได้เริ่มสร้างคลิปใด ๆ)"
say "   เริ่มงานเมื่อพร้อม: bash .agents/skills/$SLUG/clip.sh \"งาน: ...\""
finish updated "$CHANGED" "อัปเดต $CHANGED ไฟล์" 0
