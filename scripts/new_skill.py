#!/usr/bin/env python3
"""สร้าง "ชุดสกิล" ใหม่ตามมาตรฐานเดียวกับ codecraft skill

รูปแบบที่ได้ (ทุกสกิลใช้เหมือนกัน):
    .agents/skills/<slug>/
    ├── SKILL.md          ← องค์ความรู้/สูตรงาน
    ├── README.md         ← วิธีใช้สั้น ๆ
    ├── install.sh        ← ติดตั้ง+ตรวจ (ใช้ในคำสั่งบรรทัดเดียว)
    ├── go.sh             ← ติดตั้ง+ตั้งงาน (.agents/TASK.md)
    ├── demo.sh           ← ติดตั้ง+เทส+สาธิต+คืนสภาพ
    └── <slug>.zip        ← แพ็กแจกจ่าย (สร้างด้วย --pack)

คำสั่งบรรทัดเดียวที่ทุกสกิลต้องรองรับ:
    git clone --depth 1 -b <branch> <repo>.git ./<dir> && cd <dir> && bash .agents/skills/<slug>/demo.sh

ใช้:
    python3 scripts/new_skill.py anime-notebook --title "Anime Notebook" \
        --desc "Streamlit app สำหรับรายการอนิเมะ" --paths "app.py,data/,watchlist.json" --pack
"""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".agents" / "skills"


INSTALL = """#!/usr/bin/env bash
# {title} — ติดตั้ง/ตรวจความพร้อม (ใช้ในคำสั่งเดียว)
set -uo pipefail
DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"   # .agents/skills/<slug> → repo root
cd "$ROOT" || {{ echo "✗ cd $ROOT ไม่ได้"; exit 1; }}
PY="$(command -v python3 || command -v python || true)"

echo "════ {title} · bootstrap ════"
echo "repo   : $ROOT"
echo "branch : $(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '-')"

FAILED=0
# ---- ไฟล์ที่ต้องมี ({slug})
for f in {required}; do
  if [ -e "$f" ]; then printf '  \\033[32m✓\\033[0m %s\\n' "$f"
  else printf '  \\033[31m✗\\033[0m ขาดไฟล์: %s\\n' "$f"; FAILED=1; fi
done

# ---- ตรวจเฉพาะของสกิลนี้ (แก้ได้ตามโปรเจกต์)
if [ -n "$PY" ] && [ -n "{check_script}" ] && [ -f "{check_script}" ]; then
  if "$PY" {check_script}; then printf '  \\033[32m✓\\033[0m %s ผ่าน\\n' "{check_script}"
  else printf '  \\033[31m✗\\033[0m %s ไม่ผ่าน\\n' "{check_script}"; FAILED=1; fi
else
  echo "  (ไม่มีสคริปต์ตรวจเฉพาะ หรือไม่มี python — ใช้ผลการตรวจไฟล์ด้านบน)"
fi

if [ "$FAILED" -eq 0 ]; then
  printf '\\n\\033[32m✅ พร้อมใช้งาน: {slug}\\033[0m\\n'
  exit 0
fi
printf '\\n\\033[31m❌ ยังไม่พร้อม — ดูข้อ ✗ ด้านบน\\033[0m\\n'
exit 1
"""

GO = """#!/usr/bin/env bash
# {title} — ติดตั้ง + ตั้งงานไว้ให้ agent อ่าน (.agents/TASK.md)
#   bash .agents/skills/{slug}/go.sh "งาน: ..."
set -uo pipefail
DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
ROOT="$(cd "$DIR/../.." && pwd)"
TASK="${{*:-}}"
cd "$ROOT" || exit 1
bash "$DIR/install.sh" || exit 1

if [ -n "$TASK" ]; then
  mkdir -p .agents
  {{
    echo "# งานที่ต้องทำ ({slug})"
    echo
    echo "$TASK"
    echo
    echo "## กติกา/ไฟล์อ้างอิง"
    echo "- อ่าน .agents/skills/{slug}/SKILL.md ก่อนลงมือ"
    echo "- ต้องผ่าน: bash .agents/skills/{slug}/install.sh"
    echo "- ห้าม push — ส่งกลับเป็น: git diff > /tmp/{slug}-change.patch"
  }} > .agents/TASK.md
  echo
  echo "📌 ตั้งงานไว้ที่ .agents/TASK.md → $TASK"
fi
echo
echo "════ พร้อมทำงาน: {slug} ════"
echo "สั่ง agent: อ่าน .agents/TASK.md และ .agents/skills/{slug}/SKILL.md แล้วลงมือ, ส่งกลับเป็น git diff (ห้าม push)"
"""

DEMO = """#!/usr/bin/env bash
# {title} — คำสั่งเดียวจบ: ติดตั้ง + เทส + สาธิต + คืนสภาพ
#   bash .agents/skills/{slug}/demo.sh [--keep]
set -uo pipefail
DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
ROOT="$(cd "$DIR/../../.." && pwd)"
KEEP=0; [ "${{1:-}}" = "--keep" ] && KEEP=1
PY="$(command -v python3 || command -v python || true)"
cd "$ROOT" || exit 1

BOLD=$'\\033[1m'; GRN=$'\\033[32m'; RED=$'\\033[31m'; RST=$'\\033[0m'
head1() {{ printf '\\n%s════ %s ════%s\\n' "$BOLD" "$*" "$RST"; }}
pass() {{ printf '  %s✓%s %s\\n' "$GRN" "$RST" "$*"; }}
fail() {{ printf '  %s✗%s %s\\n' "$RED" "$RST" "$*"; }}
FAILED=0
before() {{ git status --porcelain | sed 's/^...//' | sort; }}
BEFORE="$(before)"
BEFORE_UNTRACKED="$(git ls-files --others --exclude-standard | sort)"

head1 "1/3 ติดตั้ง + ตรวจความพร้อม"
bash "$DIR/install.sh" || exit 1

head1 "2/3 เทส"
if [ -n "$PY" ] && [ -n "{check_script}" ] && [ -f "{check_script}" ]; then
  "$PY" {check_script} >/dev/null 2>&1 && pass "{check_script}" || {{ fail "{check_script}"; FAILED=1; }}
else
  pass "ไม่มีสคริปต์ตรวจเพิ่มเติม — ใช้ผลจาก install"
fi

head1 "3/3 คืนสภาพ"
if [ "$KEEP" -eq 1 ]; then
  echo "  (--keep) เก็บผลไว้ตามคำสั่ง"
else
  git checkout -- . 2>/dev/null || true
  comm -13 <(printf '%s\\n' "$BEFORE_UNTRACKED") <(git ls-files --others --exclude-standard | sort) \\
    | while IFS= read -r f; do [ -n "$f" ] && [ -f "$f" ] && rm -f "$f"; done
  [ "$(before)" = "$BEFORE" ] && pass "repo เหมือนก่อนสาธิต" || {{ fail "สถานะไม่ตรง"; FAILED=1; }}
fi

printf '\\n'
[ "$FAILED" -eq 0 ] && {{ printf '%s✅ {slug}: ผ่านทุกขั้น%s\\n' "$GRN" "$RST"; exit 0; }}
printf '%s❌ {slug}: มีข้อไม่ผ่าน%s\\n' "$RED" "$RST"; exit 1
"""

SKILL_MD = """---
name: {slug}
description: >
  สกิลสำหรับ {title} — {desc}
  ใช้เมื่อต้องแก้/ตรวจ {paths}
---

# SKILL: {title}

## บริบท
{desc}

## ไฟล์ที่เกี่ยวข้อง
{paths_bullets}

## คำสั่งบรรทัดเดียว (มาตรฐานกลาง)
```bash
git clone --depth 1 -b <branch> <repo>.git ./<dir> && cd <dir> && bash .agents/skills/{slug}/demo.sh
```

## สูตรงาน (เติมเองให้ครบ)
1. TODO: ขั้นตอนที่ 1
2. TODO: ขั้นตอนที่ 2
3. ตรวจ: `bash .agents/skills/{slug}/install.sh`
4. ปิดงาน: `git diff > /tmp/{slug}-change.patch` (ห้าม push)

## กับดัก
- TODO: บันทึกกับดักที่เจอจริง ที่นี่

## นิยามงานเสร็จ
- [ ] `bash .agents/skills/{slug}/install.sh` ผ่าน
- [ ] `bash .agents/skills/{slug}/demo.sh` ผ่าน
- [ ] ส่ง patch/รายงานครบ
"""

README_MD = """# {title} skill

ติดตั้ง/ตรวจ:
```bash
bash .agents/skills/{slug}/install.sh
```

ตั้งงานให้ agent:
```bash
bash .agents/skills/{slug}/go.sh "งาน: ..."
```

ทดสอบ + สาธิต + คืนสภาพ:
```bash
bash .agents/skills/{slug}/demo.sh
```

คำสั่งบรรทัดเดียวจากภายนอก:
```bash
git clone --depth 1 -b <branch> <repo>.git ./<dir> && cd <dir> && bash .agents/skills/{slug}/demo.sh
```
"""



REPO_URL = "https://github.com/codecraftth/kuroya.git"
REGISTRY = SKILLS / "REGISTRY.md"
REQUIRED_FILES = ("SKILL.md", "README.md", "install.sh", "go.sh", "demo.sh")


def current_branch() -> str:
    """branch ที่มีสกิลอยู่จริง (ใช้ในคำสั่ง clone)"""
    import subprocess

    try:
        name = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=10
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        name = ""
    if not name or name == "HEAD":
        name = "main"
    return name


def command_lines(slug: str) -> list[str]:
    """คำสั่งมาตรฐานของสกิล — รูปแบบเดียวทุกสกิล (ต่างกันแค่ slug/script)"""
    branch = current_branch()
    base = f"git clone --depth 1 -b {branch} {REPO_URL} ./kuroya && cd kuroya && bash .agents/skills/{slug}"
    return [
        f"{base}/demo.sh",
        f"{base}/install.sh",
        f'{base}/go.sh "งาน: <ระบุงาน>"',
    ]


def write_registry() -> None:
    """สร้างตารางสกิลทั้งหมด + คำสั่ง ให้รูปแบบคงที่เสมอ"""
    rows = []
    for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        scripts = [f for f in REQUIRED_FILES[2:] if (folder / f).exists()]
        if not (folder / "SKILL.md").exists():
            continue
        status = "ครบ" if all((folder / f).exists() for f in REQUIRED_FILES) else "ไม่ครบ: " + ", ".join(
            f for f in REQUIRED_FILES if not (folder / f).exists()
        )
        rows.append((folder.name, status, ", ".join(scripts) or "-"))

    lines = [
        "# REGISTRY — สกิลทั้งหมดใน repo นี้",
        "",
        "> สร้างอัตโนมัติด้วย `python3 scripts/new_skill.py --refresh` (หรือทุกครั้งที่สร้างสกิลใหม่)",
        "> **ห้ามแก้มือ** — รูปแบบคำสั่งคงที่: clone → cd → bash .agents/skills/<slug>/<script>.sh",
        "",
        f"- branch ที่ใช้: `{current_branch()}`",
        f"- จำนวนสกิล: {len(rows)}",
        "",
        "| สกิล | สถานะ | สคริปต์ |",
        "|---|---|---|",
    ]
    lines += [f"| `{name}` | {status} | {scripts} |" for name, status, scripts in rows]
    lines += ["", "## คำสั่งของแต่ละสกิล", ""]
    for name, _, _ in rows:
        demo, install, go = command_lines(name)
        lines += [
            f"### {name}",
            "```bash",
            "# ทดสอบ + สาธิต + คืนสภาพ",
            demo,
            "",
            "# ติดตั้ง + ตรวจ",
            install,
            "",
            "# ตั้งงานให้ agent",
            go,
            "```",
            "",
        ]
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY.write_text("\n".join(lines), encoding="utf-8")

def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "skill"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("name", nargs="?", help="ชื่อสกิล (a-z0-9-), เช่น anime-notebook")
    ap.add_argument("--refresh", action="store_true", help="สร้าง REGISTRY.md ใหม่จากสกิลที่มีอยู่")
    ap.add_argument("--title", default="")
    ap.add_argument("--desc", default="TODO: อธิบายสกิลนี้")
    ap.add_argument("--paths", default="TODO", help="ไฟล์ที่สกิลนี้ดูแล คั่นด้วย ,")
    ap.add_argument("--required", default="", help="ไฟล์ที่ต้องมีตอนติดตั้ง คั่นด้วย ,")
    ap.add_argument("--check-script", default="", help="สคริปต์ตรวจ เช่น scripts/check_links.py")
    ap.add_argument("--pack", action="store_true", help="สร้าง <slug>.zip ด้วย")
    args = ap.parse_args()

    if args.refresh:
        write_registry()
        print(f"อัปเดต {REGISTRY.relative_to(ROOT)} แล้ว")
        return 0
    if not args.name:
        ap.error("ต้องระบุชื่อสกิล หรือใช้ --refresh")

    slug = slugify(args.name)
    title = args.title or slug.replace("-", " ").title()
    paths = [p.strip() for p in args.paths.split(",") if p.strip()]
    required = [r.strip() for r in args.required.split(",") if r.strip()] or paths
    check_script = args.check_script.strip()

    target = SKILLS / slug
    if target.exists():
        raise SystemExit(f"มีสกิลนี้อยู่แล้ว: {target}")

    (target).mkdir(parents=True)
    tmpl = dict(
        slug=slug,
        title=title,
        desc=args.desc,
        paths=", ".join(paths),
        paths_bullets="\n".join(f"- `{p}`" for p in paths),
        required=" ".join(f'"{r}"' for r in required),
        check_script=check_script,
    )

    files = {
        "SKILL.md": SKILL_MD,
        "README.md": README_MD,
        "install.sh": INSTALL,
        "go.sh": GO,
        "demo.sh": DEMO,
    }
    for name, text in files.items():
        path = target / name
        path.write_text(text.format(**tmpl), encoding="utf-8")
        if name.endswith(".sh"):
            path.chmod(0o755)

    print(f"สร้างสกิล: {target.relative_to(ROOT)}")
    for name in files:
        print(f"  {name}")

    if args.pack:
        zip_path = target / f"{slug}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for name in files:
                zf.write(target / name, name)
        print(f"แพ็กแล้ว: {zip_path.relative_to(ROOT)}")

    write_registry()
    print(f"\nอัปเดต {REGISTRY.relative_to(ROOT)} แล้ว")
    print("\nคำสั่งบรรทัดเดียว (คัดลอกได้เลย):")
    for line in command_lines(slug):
        print(f"  {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
