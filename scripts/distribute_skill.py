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
SKILL_DIR = ROOT / ".agents" / "skills" / "kuroya"
FILES = [
    (SKILL_DIR / "SKILL.md", "SKILL.md"),
    (SKILL_DIR / "README.md", "README.md"),
    (SKILL_DIR / "INSTALL.md", "INSTALL.md"),
    (SKILL_DIR / "ONE-LINER.md", "ONE-LINER.md"),
    (SKILL_DIR / "RUNBOOK.md", "RUNBOOK.md"),
    (SKILL_DIR / "memory.py", "memory.py"),
    (SKILL_DIR / "code.py", "code.py"),
    (SKILL_DIR / "install.sh", "install.sh"),
    (SKILL_DIR / "go.sh", "go.sh"),
    (SKILL_DIR / "demo.sh", "demo.sh"),
]
README = """kuroya — portable skill
=========================
แตก zip นี้ที่ root ของ "โปรเจกต์ใดก็ได้" แล้วใช้ได้ทันที (ไม่ต้องมี repo นี้):

  mkdir -p .agents/skills/kuroya
  unzip kuroya-skill.zip -d .agents/skills/kuroya
  bash .agents/skills/kuroya/demo.sh

คำสั่ง:
  bash .agents/skills/kuroya/install.sh              ตรวจความพร้อม
  bash .agents/skills/kuroya/go.sh "งาน: ..."         ตั้งงานให้ agent
  python3 .agents/skills/kuroya/memory.py brief      ดูบริบท + ความจำ
  python3 .agents/skills/kuroya/code.py scan|plan|check|review   เขียนโค้ด
  python3 .agents/skills/kuroya/memory.py learn "..." --tag gotcha
"""
def build(out_dir: Path) -> Path:
    missing = [str(src) for src, _ in FILES if not src.exists()]
    if missing:
        raise SystemExit("ไม่พบไฟล์:\n  " + "\n  ".join(missing))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "kuroya-skill.zip"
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