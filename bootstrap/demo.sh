#!/usr/bin/env bash
# CODECRAFT — คำสั่งเดียวจบ: ติดตั้งเอง + เทสเอง + สาธิตตัวอย่างเอง + คืน repo ให้สะอาด
#
#   bash .agents/skills/codecraft/demo.sh            # สาธิตแล้วย้อนกลับ (repo สะอาด)
#   bash .agents/skills/codecraft/demo.sh --keep     # เก็บตัวอย่างไว้ดู/ใช้ต่อ
#
# สิ่งที่ทำให้อัตโนมัติ
#   1) ติดตั้งชุดสกิล + ตรวจความพร้อม (install.sh)
#   2) เทส: ไฟล์ครบ / check_links / bump_version --check / memory verify
#   3) ตัวอย่างจริง: เพิ่มเมนู "การ์ดความก้าวหน้า" + คำแปล EN แล้ว bump เป็น v<ถัดไป>
#      → รัน check 3 ตัวซ้ำ → แสดง git diff ที่เกิดขึ้น
#   4) ย้อนกลับ (git checkout) ให้ repo กลับสู่สภาพเดิม แล้วเทสซ้ำว่ายังผ่าน

set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
KEEP=0; [ "${1:-}" = "--keep" ] && KEEP=1
PY="$(command -v python3 || command -v python || true)"
cd "$ROOT" || { echo "✗ cd $ROOT ไม่ได้"; exit 1; }

BOLD=$'\033[1m'; GRN=$'\033[32m'; RED=$'\033[31m'; DIM=$'\033[2m'; RST=$'\033[0m'
head1() { printf '\n%s════ %s ════%s\n' "$BOLD" "$*" "$RST"; }
pass() { printf '  %s✓%s %s\n' "$GRN" "$RST" "$*"; }
fail() { printf '  %s✗%s %s\n' "$RED" "$RST" "$*"; }
FAILED=0

snapshot() { git status --porcelain | sed 's/^...//' | sort; }
# เก็บรายการไฟล์ที่ untracked "ก่อน" สาธิต เพื่อลบเฉพาะของที่สาธิตสร้าง
before_untracked() { git ls-files --others --exclude-standard | sort; }

head1 "0/4 พื้นที่ทำงาน"
echo "  repo   : $ROOT"
echo "  branch : $(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '-')"
echo "  python : ${PY:-ไม่มี}"
BEFORE="$(snapshot)"
BEFORE_UNTRACKED="$(before_untracked)"

head1 "1/4 ติดตั้ง + ตรวจความพร้อม"
bash "$DIR/install.sh" --quiet || { fail "install.sh ไม่ผ่าน"; exit 1; }
pass "ติดตั้งและตรวจพื้นฐานผ่าน"

head1 "2/4 เทสระบบ"
if [ -n "$PY" ]; then
  "$PY" scripts/check_links.py --quiet >/dev/null 2>&1 && pass "check_links (asset/manifest/sw)" || { fail "check_links"; FAILED=1; }
  "$PY" scripts/bump_version.py --check >/dev/null 2>&1 && pass "bump_version --check (cache ตรงกัน)" || { fail "bump_version"; FAILED=1; }
  "$PY" scripts/agent_memory.py verify >/dev/null 2>&1 && pass "agent_memory verify (บันทึกผล)" || { fail "memory verify"; FAILED=1; }
  "$PY" -c "import json;d=json.load(open('.agents/memory/index.json'));assert d['facts'];print('  %s✓%s ความจำ: %d ข้อ' % ('\033[32m','\033[0m',len(d['facts'])))"
else
  fail "ไม่มี python — ข้ามการเทส"; FAILED=1
fi

head1 "3/4 สาธิตตัวอย่างจริง (เพิ่มเมนู + คำแปล EN + bump)"
NAV="codecraft/assets/packed-main-v1/cc-compact-app-v90.js"
GRP="codecraft/assets/packed-main-v1/cc-nav-groups-v1.js"
if [ -n "$PY" ]; then
  "$PY" - "$NAV" "$GRP" <<'PYEOF'
import sys
nav, grp = sys.argv[1], sys.argv[2]
s = open(nav, encoding='utf-8').read()
old = '${navItem("assesshub","แบบทดสอบและประเมิน")}</div>'
new = '${navItem("assesshub","แบบทดสอบและประเมิน")}${navItem("portfolio","การ์ดความก้าวหน้า")}</div>'
assert old in s, "ไม่พบจุดแทรกเมนู"
open(nav, 'w', encoding='utf-8').write(s.replace(old, new, 1))

g = open(grp, encoding='utf-8').read()
old2 = "    'แบบทดสอบและประเมิน': 'Tests & assessments',"
new2 = old2 + "\n    'การ์ดความก้าวหน้า': 'Progress card',"
assert old2 in g, "ไม่พบ LABELS"
open(grp, 'w', encoding='utf-8').write(g.replace(old2, new2, 1))
print("  เพิ่มเมนู 'การ์ดความก้าวหน้า' + แปล EN แล้ว")
PYEOF
  [ $? -eq 0 ] || { fail "แก้ไฟล์ตัวอย่างไม่สำเร็จ"; FAILED=1; }

  SLUG="demo-progress-card-v$("$PY" - <<'X'
import re
s=open('codecraft/sw.js',encoding='utf-8').read()
m=re.search(r"CURRENT='codecraft-offline-.*?-v(\d+)'",s)
print((int(m.group(1))+1) if m else 125)
X
)"
  echo "  ${DIM}bump → $SLUG${RST}"
  "$PY" scripts/bump_version.py --slug "$SLUG" --apply >/dev/null 2>&1 && pass "bump_version --apply เขียน 5 จุด" || { fail "bump ล้มเหลว"; FAILED=1; }
  "$PY" scripts/bump_version.py --check >/dev/null 2>&1 && pass "bump_version --check ผ่านหลัง bump" || { fail "check หลัง bump"; FAILED=1; }
  "$PY" scripts/check_links.py --quiet >/dev/null 2>&1 && pass "check_links ผ่านหลัง bump" || { fail "check_links หลัง bump"; FAILED=1; }

  echo
  echo "  ${BOLD}git diff --stat${RST}"
  git diff --stat | sed 's/^/    /'
  echo
  echo "  ${BOLD}ตัวอย่าง diff (บรรทัดสำคัญ)${RST}"
  git diff -- "$NAV" "$GRP" | grep -E '^[-+][^-+]' | sed 's/^/    /' | cut -c1-160
else
  fail "ไม่มี python — สาธิตไม่ได้"; FAILED=1
fi

head1 "4/4 คืน repo ให้สะอาด"
if [ "$KEEP" -eq 1 ]; then
  echo "  (--keep) เก็บการเปลี่ยนแปลงไว้ตามคำสั่ง"
else
  # 1) คืนทุกไฟล์ที่ติดตามอยู่ (คืน deleted/modified ปลอดภัยที่สุด)
  git checkout -- . 2>/dev/null || true
  # 2) ลบไฟล์ใหม่ที่โผล่ขึ้นหลังสาธิต (คำนวณจากของเดิม ไม่ใช่จาก diff หลัง checkout)
  NOW_UNTRACKED="$(before_untracked)"
  comm -13 <(printf '%s\n' "$BEFORE_UNTRACKED") <(printf '%s\n' "$NOW_UNTRACKED") \
    | while IFS= read -r f; do
        [ -n "$f" ] && [ -f "$f" ] && rm -f "$f" && echo "    ลบไฟล์ที่สาธิตสร้าง: $f"
      done
  # 3) ล้างโฟลเดอร์ว่างที่อาจเหลือ
  find codecraft -type d -empty -delete 2>/dev/null || true
  if [ "$(snapshot)" = "$BEFORE" ]; then
    pass "ย้อนกลับเรียบร้อย — repo เหมือนก่อนสาธิต"
  else
    fail "สถานะไม่ตรงกับก่อนสาธิต"; git status --short | sed 's/^/    /'; FAILED=1
  fi
  if [ -n "$PY" ]; then
    "$PY" scripts/check_links.py --quiet >/dev/null 2>&1 && pass "เทสซ้ำหลังย้อนกลับ: ผ่าน" || { fail "เทสซ้ำหลังย้อนกลับ"; FAILED=1; }
  fi
fi

printf '\n'
if [ "$FAILED" -eq 0 ]; then
  printf '%s✅ ทุกอย่างผ่าน: ติดตั้งเอง · เทสเอง · สาธิตเอง · คืนสภาพเอง%s\n' "$GRN" "$RST"
  cat <<'TXT'

ต่อไป: ระบุงานจริงแล้วให้ agent ทำ
  bash .agents/skills/codecraft/go.sh "งาน: เพิ่มเมนู ผลการเรียน ต่อจาก แบบทดสอบและประเมิน"
TXT
  exit 0
fi
printf '%s❌ มีข้อที่ไม่ผ่าน — ดู ✗ ด้านบน%s\n' "$RED" "$RST"
exit 1
