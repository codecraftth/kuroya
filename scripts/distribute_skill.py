#!/usr/bin/env python3
"""สร้างไฟล์แจกจ่ายชุดสกิล CODECRAFT เป็น zip

    python3 scripts/distribute_skill.py             # เขียน distribute/codecraft-skill.zip
    python3 scripts/distribute_skill.py --out /tmp # เลือกที่เก็บ

ภายใน zip มี:
    SKILL.md, README.md, AGENTS.md
    scripts/{agent_memory,check_links,bump_version,serve_codecraft}.py
    memory/{index.json,MEMORY.md,journal.md}

เมื่อแตกที่ root ของ repo จะได้:
    <root>/SKILL.md
    <root>/AGENTS.md
    <root>/scripts/*.py
    <root>/.agents/memory/*
"""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / ".agents" / "skills" / "codecraft"
MEM_DIR = ROOT / ".agents" / "memory"
SCRIPTS = ["agent_memory.py", "check_links.py", "bump_version.py", "serve_codecraft.py", "distribute_skill.py"]
FILES = [
    (SKILL_DIR / "SKILL.md", "SKILL.md"),
    (SKILL_DIR / "README.md", "README.md"),
    (SKILL_DIR / "TRY-IT.md", "TRY-IT.md"),
    (SKILL_DIR / "COMMAND.md", "COMMAND.md"),
    (SKILL_DIR / "INSTALL.md", "INSTALL.md"),
    (SKILL_DIR / "RUNBOOK.md", "RUNBOOK.md"),
    (SKILL_DIR / "ONE-LINER.md", "ONE-LINER.md"),
    (ROOT / "AGENTS.md", "AGENTS.md"),
    (MEM_DIR / "index.json", ".agents/memory/index.json"),
    (MEM_DIR / "MEMORY.md", ".agents/memory/MEMORY.md"),
    (MEM_DIR / "journal.md", ".agents/memory/journal.md"),
] + [(ROOT / "scripts" / s, f"scripts/{s}") for s in SCRIPTS] + [
    (SKILL_DIR / "install.sh", "bootstrap/install.sh"),
    (SKILL_DIR / "go.sh", "bootstrap/go.sh"),
    (SKILL_DIR / "demo.sh", "bootstrap/demo.sh"),
]

README = """CODECRAFT Skill (for AI agents)
================================

1) แตก zip นี้ที่ root ของ repo kuroya:

   unzip codecraft-skill.zip -d /path/to/kuroya

2) สั่ง agent:

   "อ่าน AGENTS.md และ .agents/skills/codecraft/SKILL.md
    แล้วรัน python3 scripts/agent_memory.py brief ก่อนเริ่มงาน"

3) ก่อน commit:

   python3 scripts/check_links.py
   python3 scripts/bump_version.py --check

รายละเอียดทั้งหมดอยู่ใน README.md
วิธีลองทีละขั้น (พร้อมเกณฑ์ผ่าน): TRY-IT.md
คำสั่งสำเร็จรูปสำหรับวางในแชทอื่น: COMMAND.md
"""


def build(out_dir: Path) -> Path:
    missing = [str(src) for src, _ in FILES if not src.exists()]
    if missing:
        raise SystemExit("ไม่พบไฟล์:\n  " + "\n  ".join(missing))

    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "codecraft-skill.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("HOWTO.txt", README)
        for src, arc in FILES:
            zf.write(src, arc)
    return target


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "distribute")
    args = ap.parse_args()
    target = build(args.out)
    size = target.stat().st_size
    print(f"สร้างแล้ว: {target.relative_to(ROOT) if target.is_relative_to(ROOT) else target}")
    print(f"ขนาด: {size / 1024:.1f} KB · ไฟล์ในกล่อง: {len(FILES) + 1}")
    with zipfile.ZipFile(target) as zf:
        for name in zf.namelist():
            print(f"  {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
