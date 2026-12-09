#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# scripts/check_budget.sh — "ด่านกัน workspace บวม" (เพดาน 25 MB ต่อ session)
#
# ทำอะไร: วัดขนาดไฟล์ที่ session นี้จะ "บันทึกขึ้น snapshot" แล้วเทียบเพดาน
#   วัดเฉพาะไฟล์ใน repo ที่ไม่ถูก ignore (และไม่นับ .git — อยู่บน GitHub อยู่แล้ว)
#   ไฟล์หนัก (codecraft/ assets/ vendor/ *.mp4 *.zip) ต้องไม่อยู่ใน snapshot
# ใช้เมื่อ: ก่อนจบงานทุกครั้ง หรือเมื่อสงสัยว่ามีไฟล์หนักหลุดเข้ามา
#   bash scripts/check_budget.sh              # รายงาน (exit 1 ถ้าเกิน)
#   bash scripts/check_budget.sh --json
#   BUDGET_MB=25 bash scripts/check_budget.sh # เปลี่ยนเพดานชั่วคราว
# exit 0 = อยู่ในงบ · exit 1 = เกินงบ (ต้องลดก่อนส่งงาน)
# ─────────────────────────────────────────────────────────────
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUDGET_MB="${BUDGET_MB:-25}"
JSON=0; [ "${1:-}" = "--json" ] && JSON=1
cd "$ROOT" || exit 1

# นับเฉพาะไฟล์ที่จะถูก snapshot: ติดตามใน git + untracked ที่ไม่ถูก ignore
LIST="$(mktemp)"; trap 'rm -f "$LIST"' EXIT
{ git ls-files 2>/dev/null; git ls-files --others --exclude-standard 2>/dev/null; } | sort -u > "$LIST"

TOTAL_KB=0; BIG=""; N=0
while IFS= read -r f; do
  [ -f "$f" ] || continue
  KB=$(( ( $(wc -c < "$f") + 1023 ) / 1024 ))
  TOTAL_KB=$((TOTAL_KB + KB)); N=$((N+1))
  [ "$KB" -ge 1024 ] && BIG="$BIG$(printf '%6d KB  %s\n' "$KB" "$f")"$'\n'
done < "$LIST"

TOTAL_MB=$(( (TOTAL_KB + 1023) / 1024 ))
TOTAL_FILES=$N
BY_DIR="$(while IFS= read -r f; do
    [ -f "$f" ] || continue
    printf '%s\n' "$(dirname "$f")"
  done < "$LIST" | awk -F/ '{print $1"/"$2}' | sort | uniq -c | sort -rn | head -8)"

FAIL=0
{ [ "$TOTAL_MB" -gt "$BUDGET_MB" ] || [ "$TOTAL_FILES" -gt 9000 ]; } && FAIL=1
[ -n "$BIG" ] && FAIL=1

if [ "$JSON" -eq 1 ]; then
  printf '{"budget_mb":%d,"total_mb":%d,"files":%d,"ok":%s}\n' \
    "$BUDGET_MB" "$TOTAL_MB" "$TOTAL_FILES" "$([ "$FAIL" -eq 0 ] && echo true || echo false)"
  exit "$FAIL"
fi

printf '════ งบ workspace (เพดาน %d MB) ════\n' "$BUDGET_MB"
printf '  ไฟล์ที่จะบันทึก : %d ไฟล์\n' "$TOTAL_FILES"
printf '  ขนาดรวม        : %d MB / %d MB\n' "$TOTAL_MB" "$BUDGET_MB"
if [ -n "$BY_DIR" ]; then printf '  แยกตามโฟลเดอร์:\n%s\n' "$(printf '%s\n' "$BY_DIR" | sed 's/^/    /')"; fi
if [ -n "$BIG" ]; then
  printf '\n  ❌ ไฟล์หนัก ≥1 MB ที่ไม่ควรอยู่ใน snapshot:\n%s' "$(printf '%s' "$BIG" | sed 's/^/    /')"
  printf '     → ย้ายออก/ลบ หรือเพิ่มใน .gitignore (ของหนักอยู่บน Drive/GitHub)\n'
fi
printf '\n'
if [ "$FAIL" -eq 0 ]; then
  printf '  ✅ อยู่ในงบ — ส่งงานได้\n'; exit 0
fi
printf '  ❌ เกินงบ — ลดไฟล์ก่อนส่งงาน\n'; exit 1
