#!/usr/bin/env bash
# กู้ asset หนักที่ถอดออกในเครื่องนี้ (vendor/videos) กลับมาจาก git — ต้องมีเน็ต/ประวัติใน .git
#   bash scripts/fetch_heavy_assets.sh
set -euo pipefail
cd "$(dirname "$0")/.."
FILES="$(git ls-files -v codecraft/assets/vendor codecraft/assets/videos 2>/dev/null | awk '/^S/ {print $2}')"
[ -z "$FILES" ] && { echo "ไม่มีไฟล์ที่ถูกถอด (skip-worktree) — ไม่ต้องทำอะไร"; exit 0; }
N=$(printf '%s\n' "$FILES" | wc -l | tr -d ' ')
echo "กู้คืน $N ไฟล์ (~149 MB)…"
printf '%s\n' "$FILES" | xargs git update-index --no-skip-worktree --
printf '%s\n' "$FILES" | xargs -r git checkout -- 2>/dev/null || git checkout -- codecraft/assets/vendor codecraft/assets/videos
echo "✅ คืนสภาพแล้ว — ตรวจด้วย: python3 scripts/check_links.py"
