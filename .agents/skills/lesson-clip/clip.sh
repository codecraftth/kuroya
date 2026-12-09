#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# lesson-clip / clip.sh — "รับงานสร้างคลิป" (ทางเข้าหลัก)
# ทำอะไร: preflight → เขียน .clips/TASK.md → plan ของบท → พิมพ์สรุปว่าต้องทำอะไรต่อ
# ใช้เมื่อ: ต้องการสร้าง/แก้คลิปบทเรียน 1 บท
#   bash .agents/skills/lesson-clip/clip.sh "งาน: สร้างคลิป C บทที่ 11"
#   bash .agents/skills/lesson-clip/clip.sh --lesson c-11
#   bash .agents/skills/lesson-clip/clip.sh --brief --lesson c-11   # บรรทัดเดียว
#   bash .agents/skills/lesson-clip/clip.sh --json  --lesson c-11
# ├─ ไม่ใส่ --lesson → เดาจากข้อความ (เช่น "บทที่ 11" / "c-11" / "python 3")
# └─ ไม่ใส่ข้อความเลย → ใช้บทแรกที่ยังไม่มีใน .clips หรือบทที่ 11
# ─────────────────────────────────────────────────────────────
set -uo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
PY="$(command -v python3 || command -v python || true)"
CLIP="$DIR/clip.py"
BRIEF=0; JSON=0; LESSON=""; ARGS=()
for a in "$@"; do
  case "$a" in
    --brief) BRIEF=1 ;;
    --json)  JSON=1 ;;
    --lesson) LESSON="__NEXT__" ;;
    --lesson=*) LESSON="${a#*=}" ;;
    -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
    *) if [ "$LESSON" = "__NEXT__" ]; then LESSON="$a"; else ARGS+=("$a"); fi ;;
  esac
done
[ "$LESSON" = "__NEXT__" ] && LESSON=""
TASK="${ARGS[*]:-}"
TASK="$(printf '%s' "$TASK" | sed 's/^[[:space:]]*งาน[[:space:]]*:[[:space:]]*//')"
[ -z "$TASK" ] && [ ! -t 0 ] && TASK="$(cat 2>/dev/null | tr '\n' ' ' | sed 's/  */ /g; s/^ *//; s/ *$//')"

cd "$ROOT" || { echo "❌ เข้าโฟลเดอร์โปรเจกต์ไม่ได้: $ROOT"; exit 1; }
[ -n "$PY" ] || { echo "❌ ต้องมี python3 (ตรวจ: python3 -V)"; exit 1; }

# เดาบทจากข้อความ
if [ -z "$LESSON" ] && [ -n "$TASK" ]; then
  LESSON="$("$PY" - "$TASK" <<'PY' 2>/dev/null
import re,sys
t=sys.argv[1].lower()
m=re.search(r'(c|python|java|csharp|c#)\s*[- ]?\s*(?:บทที่|บท|lesson)?\s*(\d{1,2})', t)
if m:
    lang={'c#':'csharp'}.get(m.group(1),m.group(1)); print(f"{lang}-{int(m.group(2))}")
else:
    m=re.search(r'(?:บทที่|บท|lesson)\s*(\d{1,2})', t)
    print(f"c-{int(m.group(1))}" if m else "")
PY
)"
fi
[ -z "$LESSON" ] && LESSON="c-11"
[ -z "$TASK" ] && TASK="สร้างคลิปบทเรียน $LESSON (EN) ตาม STYLE.md ของไดรฟ์ CODECRAFT"

mkdir -p .clips
cat > .clips/TASK.md <<TXT
<!-- งานที่ lesson-clip สร้างให้ — agent อ่านแล้วลงมือทำทันที ไม่ต้องถามกลับ -->
# งาน

$TASK

บท: \`$LESSON\` · ภาษาเอาไว้ดู: EN (เว้นเสียงบรรยายไว้ให้ผู้ใช้อัดเอง)

---

## กติกา (อ่านแล้วทำตาม)
- ทำตาม CLIP.md 9 ขั้น ห้ามข้ามขั้น 2 (ดูของจริง) และขั้น 5 (lint --strict)
- สไตล์/สี/การวาง ยึด STYLE.md — ห้ามเดาสีเอง
- ต้องมีตัวละครขยับ 4 อย่าง (หายใจ/พยักหน้า/กะพริบตา/ปากขยับ)
- ไม่ใส่เสียงบรรยาย · ตัวอักษรบนจอ+ซับเป็นอังกฤษเท่านั้น
- จบงานต้องรัน \`clip.py record\` เสมอ (ok/fix/fail + issue + fix)
- ห้าม push ห้ามอัปโหลดทับไฟล์เดิมในไดรฟ์
TXT

PF="$(bash "$DIR/preflight.sh" --json 2>/dev/null)"
PSTATUS="$(printf '%s' "$PF" | "$PY" -c 'import json,sys;print(json.load(sys.stdin).get("status","?"))' 2>/dev/null || echo "?")"
PLAN="$("$PY" "$CLIP" plan --lesson "$LESSON" --json 2>/dev/null)"

if [ "$JSON" -eq 1 ]; then
  "$PY" - "$ROOT" "$LESSON" "$TASK" "$PSTATUS" "$PLAN" <<'PY'
import json,sys
root,lesson,task,pstatus,plan=sys.argv[1:6]
try: p=json.loads(plan)
except Exception: p={}
print(json.dumps({"status":"ready","project":root,"lesson":lesson,"task":task,
                  "preflight":pstatus,"dir":p.get("dir"),"gaps":p.get("gaps",[]),
                  "gotchas":p.get("gotchas",0),
                  "next":"clip.py lint --lesson %s --strict"%lesson},ensure_ascii=False))
PY
  exit 0
fi

if [ "$BRIEF" -eq 1 ]; then
  printf 'พร้อมสร้างคลิป | บท: %s | preflight: %s | โฟลเดอร์: %s | ขั้นถัดไป: lint --strict\n' \
    "$LESSON" "$PSTATUS" "$(printf '%s' "$PLAN" | "$PY" -c 'import json,sys;print(json.load(sys.stdin).get("dir","?"))' 2>/dev/null)"
  exit 0
fi

cd "$ROOT"
cat <<TXT
$(bash "$DIR/preflight.sh" 2>&1 | sed 's/^/ /')

════ 🎬 รับงานสร้างคลิป ════
  project : $ROOT
  บท      : $LESSON
  งาน     : $TASK
  preflight: $PSTATUS
  โฟลเดอร์ : $(printf '%s' "$PLAN" | "$PY" -c 'import json,sys;print(json.load(sys.stdin).get("dir","?"))' 2>/dev/null)

  ลำดับที่ agent ต้องทำ (ไม่ต้องสั่งซ้ำ):
    1. อ่าน .clips/PLAN.md + ข้อผิดพลาดค้าง (clip.py brief)
    2. ดูวิดีโอ/สคริปต์อ้างอิงในไดรฟ์ แล้วเขียน script.py + build.py ในโฟลเดอร์คลิป
    3. python3 .clips/<บท>/build.py        → srt · cues.json · narration · player.html
    4. python3 .agents/skills/lesson-clip/clip.py lint --lesson $LESSON --strict
    5. ตรวจด้วยตา 3 จุด (0:00 / กลาง / 10 วิสุดท้าย)
    6. clip.py record --lesson $LESSON --result ok|fix|fail --kind ... --issue ... --fix ...
    7. clip.py pack --lesson $LESSON
TXT
