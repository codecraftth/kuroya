#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# lesson-clip / preflight.sh — "เช็กการเชื่อมต่อก่อนสร้างคลิป"
# ตรวจ 4 อย่าง: python3 · ไฟล์สกิลครบ · เว็บบทเรียน 30 บท · ไดรฟ์งาน (CODECRAFT)
#   bash .agents/skills/lesson-clip/preflight.sh          # ตรวจแล้วรายงาน
#   bash .agents/skills/lesson-clip/preflight.sh --json   # ผลแบบเครื่องอ่าน
#   bash .agents/skills/lesson-clip/preflight.sh --drive  # เช็กเฉพาะไดรฟ์
# exit 0 = ใช้ได้ (มี ⚠️ ได้) · exit 1 = ขาดของจำเป็น (❌)
# กติกา: ไม่เชื่อมไดรฟ์ = ยังติดตั้ง/ใช้งานได้ แต่ต้องขึ้นเตือนและห้ามเดาเนื้อหาบทเรียน
# ─────────────────────────────────────────────────────────────
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
SLUG="$(basename "$DIR")"
JSON=0; ONLY_DRIVE=0
for a in "$@"; do
  case "$a" in
    --json)  JSON=1 ;;
    --drive) ONLY_DRIVE=1 ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
  esac
done
PY="$(command -v python3 || command -v python || true)"
GRN=$'\033[32m'; YLW=$'\033[33m'; RED=$'\033[31m'; DIM=$'\033[2m'; RST=$'\033[0m'
WARN=0; FAIL=0
ok()   { [ "$JSON" -eq 1 ] || printf '  %s✓%s %s\n' "$GRN" "$RST" "$*"; }
warn() { WARN=$((WARN+1)); [ "$JSON" -eq 1 ] || printf '  %s!%s %s\n' "$YLW" "$RST" "$*"; }
bad()  { FAIL=$((FAIL+1)); [ "$JSON" -eq 1 ] || printf '  %s✗%s %s\n' "$RED" "$RST" "$*"; }

# ── 1) python3 (จำเป็น) ─────────────────────────────────────
if [ "$ONLY_DRIVE" -eq 1 ]; then :; else
  [ "$JSON" -eq 1 ] || printf '\n════ lesson-clip · preflight @ %s ════\n' "$ROOT"
  if [ -n "$PY" ]; then ok "python3: $("$PY" -V 2>&1)"; else bad "ไม่พบ python3 — สกิลใช้ไม่ได้ (apt install python3)"; fi
  MISS=0
  for f in SKILL.md STYLE.md CLIP.md LINT.md clip.py clip.sh preflight.sh install.sh setup.sh demo.sh sync.sh data/lessons.json; do
    [ -f "$DIR/$f" ] || { bad "ขาดไฟล์ $f"; MISS=1; }
  done
  [ "$MISS" -eq 0 ] && ok "ไฟล์สกิลครบ (12 ไฟล์)"
  [ -f "$DIR/data/lessons.json" ] && [ -n "$PY" ] && {
    N="$("$PY" -c 'import json;print(len(json.load(open("'"$DIR"'/data/lessons.json"))["lessons"]))' 2>/dev/null)"
    [ "${N:-0}" -ge 30 ] && ok "รายการบทเรียน $N/30" || warn "รายการบทเรียนมี ${N:-0} (ควร 30)"
  }
fi

# ── 2) เว็บบทเรียน 30 บท (ไม่บังคับ — ไม่มีเน็ตก็สร้างได้) ────
if [ "$ONLY_DRIVE" -eq 0 ]; then
  SITE="https://bisque-garden-tau.vercel.app/#learn"
  if command -v curl >/dev/null 2>&1 && curl -s -o /dev/null --max-time 12 "https://bisque-garden-tau.vercel.app/"; then
    ok "เว็บบทเรียนตอบสนอง: $SITE"
  else
    warn "เชื่อมเว็บบทเรียนไม่ได้ ($SITE) — ใช้ data/lessons.json ที่มีอยู่แทน"
  fi
fi

# ── 3) ไดรฟ์งาน (สำคัญ: ถ้าไม่เชื่อม = เตือน ไม่ใช่หยุด) ─────
DIDX="$ROOT/.clips/drive-index.json"
[ -f "$DIDX" ] || DIDX="$DIR/data/drive-index.json"   # ค่าเริ่มต้นที่มากับสกิล (ตรวจจากไดรฟ์จริงแล้ว)
if [ -f "$DIDX" ] && [ -n "$PY" ]; then
  RES="$("$PY" - "$DIDX" <<'PY' 2>/dev/null
import json,sys
d=json.load(open(sys.argv[1],encoding="utf-8"))
print(f"{d.get('root_name','?')}|{len(d.get('items',[]))}|{d.get('checked_at','?')}")
PY
)"
  if [ -n "$RES" ]; then
    DNAME="${RES%%|*}"; REST="${RES#*|}"; DN="${REST%%|*}"; DAT="${REST#*|}"
    ok "ไดรฟ์งานเชื่อมแล้ว: $DNAME · $DN รายการ · ตรวจเมื่อ $DAT"
  else
    warn "พบ .clips/drive-index.json แต่อ่านไม่ได้ — ให้ agent สร้างใหม่"
  fi
else
  warn "ยังไม่ได้ยืนยันการเชื่อมไดรฟ์งาน (CODECRAFT) — ติดตั้งได้ แต่ก่อนสร้างคลิปต้องเชื่อมก่อน"
  [ "$JSON" -eq 1 ] || printf '     %sทำอย่างไร: เชื่อม Google Drive ในแชท แล้วให้ agent อ่านโฟลเดอร์ CODECRAFT\n     แล้วเขียน .clips/drive-index.json (รายชื่อโฟลเดอร์/วิดีโอ/SRT)\n     ห้ามเดาเนื้อหาบทเรียนถ้ายังไม่เชื่อม%s\n' "$DIM" "$RST"
fi
if command -v curl >/dev/null 2>&1; then
  curl -s -o /dev/null --max-time 8 "https://www.googleapis.com/drive/v3/about" \
    && ok "เครือข่ายไป Google Drive เปิดอยู่" \
    || warn "เครือข่ายไป Google Drive ไม่ตอบ — สร้างคลิปจากไฟล์ในเครื่องได้ แต่ดึงวิดีโอ/สคริปต์ไม่ได้"
fi

# ── สรุป ────────────────────────────────────────────────────
STATUS="ready"; [ "$WARN" -gt 0 ] && STATUS="ready-with-warnings"; [ "$FAIL" -gt 0 ] && STATUS="blocked"
if [ "$JSON" -eq 1 ]; then
  printf '{"status":"%s","warn":%d,"fail":%d,"project":"%s","skill":"%s","next":"bash .agents/skills/%s/clip.sh \\"plan --lesson c-11\\""}\n' \
    "$STATUS" "$WARN" "$FAIL" "$ROOT" "$SLUG" "$SLUG"
else
  printf '\n'
  if [ "$FAIL" -gt 0 ]; then
    printf '%s❌ ยังใช้ไม่ได้ — แก้ข้อ ✗ ก่อน%s\n' "$RED" "$RST"
  elif [ "$WARN" -gt 0 ]; then
    printf '%s⚠️  พร้อมใช้แบบมีข้อเตือน (%d) — สร้างคลิปได้ แต่ตรวจไดรฟ์/เว็บก่อน%s\n' "$YLW" "$WARN" "$RST"
  else
    printf '%s✅ พร้อมสร้างคลิป — เชื่อมเว็บและไดรฟ์ครบ%s\n' "$GRN" "$RST"
  fi
fi
[ "$FAIL" -eq 0 ] && exit 0 || exit 1
