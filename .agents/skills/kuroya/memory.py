#!/usr/bin/env python3
"""ความจำของ agent — ใช้ได้กับโปรเจกต์ใดก็ได้ ไม่ต้องพึ่งไฟล์อื่น

    python3 .agents/skills/kuroya/memory.py brief
    python3 .agents/skills/kuroya/memory.py learn "ข้อความ" --tag gotcha --key menu
    python3 .agents/skills/kuroya/memory.py recall menu
    python3 .agents/skills/kuroya/memory.py forget 3
    python3 .agents/skills/kuroya/memory.py stats

เก็บไว้ที่ <project>/.agent/{memory.json,MEMORY.md,journal.md}
project = โฟลเดอร์แม่ที่ใกล้ที่สุดที่มี .git ไม่งั้นใช้โฟลเดอร์ปัจจุบัน
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

TAGS = ("fact", "convention", "gotcha", "decision", "command", "todo")


def project_root(start: Path) -> Path:
    """<project> = โฟลเดอร์ที่มี .git ใกล้สุด; ถ้าไม่มี ใช้ parent ของ .agents"""
    p = start.resolve()
    for cur in [p, *p.parents]:
        if (cur / ".git").exists():
            return cur
    for cur in [p, *p.parents]:
        if cur.name == ".agents":
            return cur.parent
    return p


ROOT = project_root(Path(__file__).resolve().parent)
STORE = ROOT / ".agent"
INDEX = STORE / "memory.json"
MD = STORE / "MEMORY.md"
JOURNAL = STORE / "journal.md"


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M UTC")


def load() -> dict:
    if not INDEX.exists():
        return {"version": 1, "next_id": 1, "facts": []}
    try:
        return json.loads(INDEX.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"version": 1, "next_id": 1, "facts": []}


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def render(data: dict) -> None:
    STORE.mkdir(parents=True, exist_ok=True)
    lines = [
        "# MEMORY",
        "",
        "> สร้างอัตโนมัติด้วย `memory.py` — ห้ามแก้มือ",
        f"> อัปเดต: {now()} · จำนวน: {len(data['facts'])}",
        "",
        f"- project: `{ROOT}`",
        f"- branch: `{git('rev-parse', '--abbrev-ref', 'HEAD') or '-'}`",
        "",
    ]
    for tag in TAGS:
        facts = [f for f in data["facts"] if f["tag"] == tag]
        if not facts:
            continue
        lines += [f"## {tag}", ""]
        lines += [f"- **#{f['id']}** {f['text']}" + (f" `[{', '.join(f['keys'])}]`" if f.get("keys") else "") for f in facts]
        lines.append("")
    MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def save(data: dict) -> None:
    STORE.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    render(data)


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip().lower()


def cmd_learn(a) -> int:
    data = load()
    for f in data["facts"]:
        if norm(f["text"]) == norm(a.text):
            f["hits"] = f.get("hits", 1) + 1
            f["updated"] = now()
            save(data)
            print(f"มีอยู่แล้ว #{f['id']} (อัปเดตเวลา)")
            return 0
    fact = {
        "id": data["next_id"], "tag": a.tag, "text": a.text.strip(),
        "keys": a.key or [], "created": now(), "updated": now(), "hits": 1,
    }
    data["next_id"] += 1
    data["facts"].append(fact)
    save(data)
    with JOURNAL.open("a", encoding="utf-8") as fh:
        fh.write(f"- {now()} — learn [{a.tag}] {a.text} (#{fact['id']})\n")
    print(f"บันทึก #{fact['id']} [{a.tag}] {a.text}")
    return 0


def cmd_recall(a) -> int:
    facts = load()["facts"]
    if a.tag:
        facts = [f for f in facts if f["tag"] == a.tag]
    if a.query:
        q = norm(a.query)
        facts = [f for f in facts if q in norm(f["text"]) or any(q in norm(k) for k in f["keys"])]
    if not facts:
        print("ไม่พบ")
        return 1
    for f in sorted(facts, key=lambda x: -x.get("hits", 1)):
        print(f"#{f['id']} [{f['tag']}] {f['text']}")
    return 0


def cmd_forget(a) -> int:
    data = load()
    n = len(data["facts"])
    data["facts"] = [f for f in data["facts"] if f["id"] != a.id]
    if len(data["facts"]) == n:
        print(f"ไม่พบ #{a.id}")
        return 1
    save(data)
    print(f"ลบ #{a.id} แล้ว")
    return 0


def cmd_stats(a) -> int:
    data = load()
    print(f"project: {ROOT}")
    print(f"facts: {len(data['facts'])}")
    for tag in TAGS:
        c = sum(1 for f in data["facts"] if f["tag"] == tag)
        if c:
            print(f"  {tag:12s} {c}")
    return 0


def cmd_brief(a) -> int:
    data = load()
    print(f"## project: {ROOT}")
    print(f"branch: {git('rev-parse','--abbrev-ref','HEAD') or '-'} · commit: {git('log','--oneline','-1') or '-'}")
    dirty = git("status", "--porcelain")
    print(f"สถานะ: {'มีไฟล์ค้าง ' + str(len(dirty.splitlines())) + ' รายการ' if dirty else 'สะอาด'}")
    print(f"\n## ความจำ ({len(data['facts'])})")
    for tag in TAGS:
        facts = [f for f in data["facts"] if f["tag"] == tag]
        if facts:
            print(f"\n### {tag}")
            for f in facts:
                print(f"- #{f['id']} {f['text']}")
    task = ROOT / ".agent" / "TASK.md"
    if task.exists():
        body = [l for l in task.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
        if body:
            print(f"\n## งานปัจจุบัน (.agent/TASK.md)\n- {body[0]}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="ความจำของ agent (ใช้ได้ทุกโปรเจกต์)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("brief").set_defaults(f=cmd_brief)
    p = sub.add_parser("learn"); p.add_argument("text"); p.add_argument("--tag", default="fact", choices=TAGS)
    p.add_argument("--key", action="append", default=[]); p.set_defaults(f=cmd_learn)
    p = sub.add_parser("recall"); p.add_argument("query", nargs="?"); p.add_argument("--tag", choices=TAGS); p.set_defaults(f=cmd_recall)
    p = sub.add_parser("forget"); p.add_argument("id", type=int); p.set_defaults(f=cmd_forget)
    sub.add_parser("stats").set_defaults(f=cmd_stats)
    a = ap.parse_args()
    return a.f(a)


if __name__ == "__main__":
    raise SystemExit(main())
