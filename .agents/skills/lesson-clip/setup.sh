#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# lesson-clip / setup.sh — "ติดตั้งให้เสร็จแล้วหยุด" (ไม่ถาม ไม่เริ่มสร้างคลิป)
# ขั้น: python3 → ไฟล์ครบ → chmod +x → install check → ทดสอบใน mktemp → git → เช็กไดรฟ์ (เตือน)
#   bash .agents/skills/lesson-clip/setup.sh           # ติดตั้ง + ตรวจ + หยุด
#   bash .agents/skills/lesson-clip/setup.sh --json
# exit 0 = พร้อมใช้ · exit 1 = มีปัญหา (ดูข้อ ✗)
# สำคัญ: ถ้ายังไม่เชื่อมไดรฟ์งาน สกิลยังติดตั้งได้ แต่จะขึ้นเตือนให้เชื่อมก่อนสร้างคลิป
# ─────────────────────────────────────────────────────────────
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
SLUG="$(basename "$DIR")"
JSON=0; [ "${1:-}" = "--json" ] && JSON=1
PY="$(command -v python3 || command -v python || true)"
BOLD=$'\033[1m'; GRN=$'\033[32m'; YLW=$'\033[33m'; RED=$'\033[31m'; RST=$'\033[0m'
WARN=0; MISS=0
ok()  { [ "$JSON" -eq 1 ] || printf '  %s✓%s %s\n' "$GRN" "$RST" "$*"; }
wr()  { WARN=$((WARN+1)); [ "$JSON" -eq 1 ] || printf '  %s!%s %s\n' "$YLW" "$RST" "$*"; }
bad() { [ "$JSON" -eq 1 ] || printf '  %s✗%s %s\n' "$RED" "$RST" "$*"; }

finish() {  # finish <status> <failed>
  if [ "$JSON" -eq 1 ]; then
    printf '{"status":"%s","failed":%d,"warn":%d,"project":"%s","skill":"%s","drive":"%s",' \
      "$1" "$2" "$WARN" "$ROOT" "$SLUG" "$([ -f "$ROOT/.clips/drive-index.json" ] || [ -f "$DIR/data/drive-index.json" ] && echo linked || echo not-linked)"
    printf '"next":"bash .agents/skills/%s/clip.sh --lesson c-11"}\n' "$SLUG"
  else
    printf '\n%s════ %s ════%s\n' "$BOLD" \
      "$([ "$2" -eq 0 ] && echo '✅ ติดตั้งเสร็จ — พร้อมใช้ (หยุดตรงนี้ ไม่ได้เริ่มสร้างคลิป)' || echo '❌ ติดตั้งไม่สำเร็จ — ดูข้อ ✗ ด้านบน')" "$RST"
    [ "$WARN" -gt 0 ] && printf '  %s⚠️  มีข้อเตือน %d ข้อ — ดูด้านบน (ไม่ขัดการติดตั้ง)%s\n' "$YLW" "$WARN" "$RST"
    [ "$2" -eq 0 ] && printf '\n  เริ่มงานเมื่อพร้อม: bash .agents/skills/%s/clip.sh "งาน: สร้างคลิป C บทที่ 11"\n' "$SLUG"
  fi
  exit "$([ "$2" -eq 0 ] && echo 0 || echo 1)"
}

cd "$ROOT" || { bad "เข้าโฟลเดอร์โปรเจกต์ไม่ได้: $ROOT"; finish failed 1; }
[ "$JSON" -eq 1 ] || printf '%s════ lesson-clip · ติดตั้ง ════%s\n  project: %s\n' "$BOLD" "$RST" "$ROOT"

# 1) python3
if [ -n "$PY" ]; then ok "python: $PY ($("$PY" -V 2>&1))"; else bad "ไม่พบ python3 — ติดตั้งก่อน: apt install python3"; finish failed 1; fi

# 2) ไฟล์ครบ
for f in SKILL.md STYLE.md CLIP.md LINT.md clip.py clip.sh preflight.sh install.sh demo.sh data/lessons.json; do
  [ -f "$DIR/$f" ] || { bad "ขาดไฟล์ $f"; MISS=1; }
done
[ "$MISS" -eq 0 ] && ok "ไฟล์สกิลครบ (11 ไฟล์)"

# 3) สิทธิ์รัน
chmod +x "$DIR"/*.sh 2>/dev/null && ok "ตั้งสิทธิ์รันสคริปต์แล้ว"

# 4) install check
if bash "$DIR/install.sh" --quiet >/dev/null 2>&1; then ok "install check ผ่าน"; else bad "install check ไม่ผ่าน — รัน: bash .agents/skills/$SLUG/install.sh"; MISS=1; fi

# 5) ทดสอบในโฟลเดอร์ชั่วคราว (ไม่แตะ .clips ของจริง)
T="$(mktemp -d)"
if ( cd "$T" && git init -q 2>/dev/null; mkdir -p .agents/skills && cp -r "$DIR" .agents/skills/ \
     && "$PY" .agents/skills/lesson-clip/clip.py plan --lesson c-11 >/dev/null 2>&1 \
     && [ -f .clips/c-11/PLAN.md ] ); then
  ok "ทดสอบ plan c-11 ในโฟลเดอร์ชั่วคราวได้"
else
  bad "plan ใช้งานไม่ได้"; MISS=1
fi
rm -rf "$T"

# 6) git
git rev-parse --git-dir >/dev/null 2>&1 && ok "git repo ($(git rev-parse --abbrev-ref HEAD 2>/dev/null))" || wr "ไม่มี git (ใช้ได้ แต่ไม่ได้ patch)"

# 7) ไดรฟ์งาน — เตือนเท่านั้น
DIDX="$ROOT/.clips/drive-index.json"; [ -f "$DIDX" ] || DIDX="$DIR/data/drive-index.json"
if [ -f "$DIDX" ]; then
  ok "ไดรฟ์งานเชื่อมแล้ว ($(basename "$(dirname "$DIDX")")/drive-index.json)"
else
  wr "ยังไม่เชื่อมไดรฟ์งาน CODECRAFT — ติดตั้งผ่าน แต่ก่อนสร้างคลิปต้องเชื่อมก่อน (ห้ามเดาเนื้อหาบทเรียน)"
fi

[ "$MISS" -eq 0 ] && finish ready 0 || finish failed 1
