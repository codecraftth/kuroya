#!/usr/bin/env bash
# Anime Notebook — คำสั่งเดียวจบ: ติดตั้ง + เทส + สาธิต + คืนสภาพ
#   bash .agents/skills/anime-notebook/demo.sh [--keep]
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
KEEP=0; [ "${1:-}" = "--keep" ] && KEEP=1
PY="$(command -v python3 || command -v python || true)"
cd "$ROOT" || exit 1

BOLD=$'\033[1m'; GRN=$'\033[32m'; RED=$'\033[31m'; RST=$'\033[0m'
head1() { printf '\n%s════ %s ════%s\n' "$BOLD" "$*" "$RST"; }
pass() { printf '  %s✓%s %s\n' "$GRN" "$RST" "$*"; }
fail() { printf '  %s✗%s %s\n' "$RED" "$RST" "$*"; }
FAILED=0
before() { git status --porcelain | sed 's/^...//' | sort; }
BEFORE="$(before)"
BEFORE_UNTRACKED="$(git ls-files --others --exclude-standard | sort)"

head1 "1/3 ติดตั้ง + ตรวจความพร้อม"
bash "$DIR/install.sh" || exit 1

head1 "2/3 เทส"
if [ -n "$PY" ] && [ -n "" ] && [ -f "" ]; then
  "$PY"  >/dev/null 2>&1 && pass "" || { fail ""; FAILED=1; }
else
  pass "ไม่มีสคริปต์ตรวจเพิ่มเติม — ใช้ผลจาก install"
fi

head1 "3/3 คืนสภาพ"
if [ "$KEEP" -eq 1 ]; then
  echo "  (--keep) เก็บผลไว้ตามคำสั่ง"
else
  git checkout -- . 2>/dev/null || true
  comm -13 <(printf '%s\n' "$BEFORE_UNTRACKED") <(git ls-files --others --exclude-standard | sort) \
    | while IFS= read -r f; do [ -n "$f" ] && [ -f "$f" ] && rm -f "$f"; done
  [ "$(before)" = "$BEFORE" ] && pass "repo เหมือนก่อนสาธิต" || { fail "สถานะไม่ตรง"; FAILED=1; }
fi

printf '\n'
[ "$FAILED" -eq 0 ] && { printf '%s✅ anime-notebook: ผ่านทุกขั้น%s\n' "$GRN" "$RST"; exit 0; }
printf '%s❌ anime-notebook: มีข้อไม่ผ่าน%s\n' "$RED" "$RST"; exit 1
