#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# lesson-clip / demo.sh — ทดสอบทั้งวงจรในโฟลเดอร์ชั่วคราว (ไม่แตะ .clips ของจริง)
# 1/4 ตรวจความพร้อม · 2/4 plan+lint (เคสดี/เคสพัง) · 3/4 ความจำข้อผิดพลาด · 4/4 รับงานคำสั่งเดียว
#   bash .agents/skills/lesson-clip/demo.sh [--json] [--help]
# exit 0 = ทุกอย่างผ่าน
# ─────────────────────────────────────────────────────────────
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
JSON=0
case "${1:-}" in
  --json) JSON=1 ;;
  -h|--help) sed -n '2,8p' "$0"; exit 0 ;;
esac
PY="$(command -v python3 || command -v python || true)"
BOLD=$'\033[1m'; GRN=$'\033[32m'; RED=$'\033[31m'; RST=$'\033[0m'
head1() { [ "$JSON" -eq 1 ] || printf '\n%s════ %s ════%s\n' "$BOLD" "$*" "$RST"; }
pass() { [ "$JSON" -eq 1 ] || printf '  %s✓%s %s\n' "$GRN" "$RST" "$*"; }
fail() { [ "$JSON" -eq 1 ] || printf '  %s✗%s %s\n' "$RED" "$RST" "$*"; }
FAILED=0

head1 "1/4 ตรวจความพร้อม"
bash "$DIR/install.sh" --quiet >/dev/null 2>&1 && pass "install ผ่าน" || { fail "install ไม่ผ่าน"; FAILED=1; }

head1 "2/4 plan + lint (เคสดี / เคสผิด)"
W="$(mktemp -d)"; cd "$W" || exit 1
git init -q 2>/dev/null || true
mkdir -p .agents/skills && cp -r "$DIR" .agents/skills/
C=".agents/skills/lesson-clip/clip.py"

"$PY" "$C" plan --lesson c-11 >/dev/null 2>&1 && grep -q "Searching data in an array" .clips/c-11/PLAN.md \
  && pass "plan c-11 ดึงชื่อบทจาก data ได้" || { fail "plan ไม่ทำงาน"; FAILED=1; }

# เคสดี: 38 cue · 270 วิ · ครบ 10 ฉาก
"$PY" - <<'PY' >/dev/null 2>&1
import json, pathlib
scenes=["intro","concept","compare","algorithm","example","cases","failcase","mistakes","quiz","summary"]
cues=[]; t=0.0
texts=["Welcome back! In this lesson we will search data inside an array step by step."]*38
for i in range(38):
    cues.append({"scene":scenes[min(i*10//38,9)],"start":round(t,2),"end":round(t+7,2),"text":texts[i]})
    t=round(t+7.1,2)
d=pathlib.Path(".clips/c-11"); d.mkdir(parents=True,exist_ok=True)
(d/"cues.json").write_text(json.dumps(cues,ensure_ascii=False))
PY
"$PY" "$C" lint --lesson c-11 --strict >/dev/null 2>&1 \
  && pass "lint --strict ผ่านกับคลิปที่ถูกต้อง" || { fail "lint ไม่ผ่านทั้งที่คลิปถูก"; FAILED=1; }

# เคสพัง: cue ยาว + มีอักษรไทยหลง
"$PY" - <<'PY' >/dev/null 2>&1
import json, pathlib
cues=[{"scene":"intro","start":0,"end":12,"text":"สวัสดีครับ นี่คือบทเรียนที่สิบเอ็ด"},
      {"scene":"summary","start":12.5,"end":19,"text":"See you next time in the next lesson!"}]
pathlib.Path(".clips/c-11/cues.json").write_text(json.dumps(cues,ensure_ascii=False))
PY
"$PY" "$C" lint --lesson c-11 --strict >/dev/null 2>&1; RC=$?
[ "$RC" -ne 0 ] && pass "lint จับคลิปผิดได้ (exit $RC)" || { fail "lint ไม่จับคลิปผิด"; FAILED=1; }

head1 "3/4 ความจำข้อผิดพลาด"
"$PY" "$C" record --lesson c-11 --result fix --kind timing --issue "cue ยาว 9.4 วิ" --fix "ตัดเป็น 2 cue" >/dev/null 2>&1 \
  && grep -q "cue ยาว 9.4" .clips/LESSONS-LEARNED.md && pass "record เขียน LESSONS-LEARNED.md" || { fail "record ไม่ทำงาน"; FAILED=1; }
"$PY" "$C" brief 2>/dev/null | grep -q "ต้องทำตามก่อนสร้างคลิปใหม่" && pass "brief เตือนข้อผิดพลาดเดิมได้" || { fail "brief ไม่เตือน"; FAILED=1; }
"$PY" "$C" record --lesson c-11 --result fail --kind content --issue "x" >/dev/null 2>&1; RC=$?
[ "$RC" -ne 0 ] && pass "record บังคับ --fix (ไม่ปล่อยผ่าน)" || { fail "record ไม่บังคับ --fix"; FAILED=1; }

# pack
"$PY" "$C" pack --lesson c-11 >/dev/null 2>&1 && [ -f .clips/c-11/CLIP-c-11.zip ] \
  && pass "pack สร้าง zip ส่งมอบ" || { fail "pack ไม่ทำงาน"; FAILED=1; }
cd /; rm -rf "$W"

head1 "4/4 รับงานแบบคำสั่งเดียว"
W2="$(mktemp -d)"; mkdir -p "$W2/.agents/skills" && cp -r "$DIR" "$W2/.agents/skills/"
OUT="$( cd "$W2" && bash .agents/skills/lesson-clip/clip.sh --brief --lesson c-11 2>/dev/null )"
[ -f "$W2/.clips/TASK.md" ] && pass "เขียน .clips/TASK.md" || { fail "ไม่เขียน TASK.md"; FAILED=1; }
case "$OUT" in "พร้อมสร้างคลิป"*) pass "clip.sh ตอบ: $OUT" ;; *) fail "clip.sh ตอบผิด: $OUT"; FAILED=1 ;; esac
rm -rf "$W2"

STATUS="ready"; [ "$FAILED" -ne 0 ] && STATUS="failed"
if [ "$JSON" -eq 1 ]; then
  printf '{"status":"%s","project":"%s","skill":"lesson-clip","failed":%d}\n' "$STATUS" "$ROOT" "$FAILED"
else
  printf '\n%s════ %s ════%s\n' "$BOLD" "$([ "$FAILED" -eq 0 ] && echo '✅ พร้อมสร้างคลิป — ทดสอบครบวงจร' || echo '❌ ยังมีข้อไม่ผ่าน')" "$RST"
  printf '\n  เริ่ม: bash .agents/skills/lesson-clip/clip.sh --lesson c-11\n'
fi
[ "$FAILED" -eq 0 ] && exit 0 || exit 1
