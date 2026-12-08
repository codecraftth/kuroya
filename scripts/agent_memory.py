#!/usr/bin/env python3
"""'ความจำ' ของ agent สำหรับ repo นี้ — เก็บสิ่งที่เรียนรู้แล้วใช้ซ้ำได้

ทำไมต้องมี: agent เริ่มทุก session แบบ "ความจำว่าง" สิ่งที่ช่วยให้จำได้จริงคือ
ไฟล์ใน repo (context) + สคริปต์ที่รันซ้ำได้ (procedure) ไม่ใช่ state ในหัว agent

คำสั่ง
    python3 scripts/agent_memory.py brief          # สรุปสถานะ repo ไว้เริ่มงาน (รอบเดียว อ่านน้อย)
    python3 scripts/agent_memory.py learn "ข้อความ" --tag gotcha
    python3 scripts/agent_memory.py recall [คำค้น]
    python3 scripts/agent_memory.py stats
    python3 scripts/agent_memory.py verify         # รันตรวจทั้งหมด + บันทึกผล

หน่วยความจำอยู่ที่ .agents/memory/
    index.json     ← ข้อมูลจริง (แหล่งความจริงเดียว)
    MEMORY.md      ← สรุปที่คนอ่านได้ (สร้างใหม่ทุกครั้ง ไม่แก้มือ)
    journal.md     ← บันทึกทีละเหตุการณ์ (append)
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# ถ้าอยู่ใน scripts/ ให้ root คือ repo; ถ้าวางไฟล์เดี่ยว ๆ ให้ root คือโฟลเดอร์ที่ไฟล์อยู่
ROOT = _HERE.parent if _HERE.name == "scripts" else _HERE
MEM = ROOT / ".agents" / "memory"
INDEX = MEM / "index.json"
MEMORY_MD = MEM / "MEMORY.md"
JOURNAL = MEM / "journal.md"

SITE = ROOT / "codecraft"

TAGS = ("gotcha", "decision", "convention", "command", "todo", "fact")


# ---------------------------------------------------------------- helpers
def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M UTC")


def load() -> dict:
    if not INDEX.exists():
        return {"version": 1, "facts": [], "next_id": 1, "sessions": []}
    try:
        return json.loads(INDEX.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"index.json เสียหาย: {exc}") from exc


def save(data: dict) -> None:
    MEM.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_memory_md(data)


def read(p: Path, default: str = "") -> str:
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return default


# ---------------------------------------------------------------- facts
def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def add_fact(text: str, tag: str, source: str = "manual", *keys: str) -> dict:
    data = load()
    if tag not in TAGS:
        raise SystemExit(f"tag ต้องเป็นหนึ่งใน: {', '.join(TAGS)}")
    for fact in data["facts"]:
        if normalize(fact["text"]) == normalize(text):
            fact["hits"] = fact.get("hits", 1) + 1
            fact["updated"] = now()
            save(data)
            return fact
    fact = {
        "id": data["next_id"],
        "tag": tag,
        "text": text.strip(),
        "keys": [k for k in keys if k],
        "source": source,
        "created": now(),
        "updated": now(),
        "hits": 1,
    }
    data["next_id"] += 1
    data["facts"].append(fact)
    save(data)
    return fact


def recall(query: str | None = None, tag: str | None = None) -> list[dict]:
    data = load()
    facts = data["facts"]
    if tag:
        facts = [f for f in facts if f["tag"] == tag]
    if query:
        q = normalize(query)
        facts = [
            f for f in facts
            if q in normalize(f["text"]) or any(q in normalize(k) for k in f.get("keys", []))
        ]
    return sorted(facts, key=lambda f: (-f.get("hits", 1), f["id"]))


# ---------------------------------------------------------------- repo probe
def probe() -> dict:
    """ตรวจสถานะจริงของ repo (ไม่พึ่งความจำ)"""
    info: dict = {}
    info["has_site"] = (SITE / "index.html").exists()
    if not info["has_site"]:
        # โหมด portable: ใช้กับโปรเจกต์ที่ไม่มี codecraft/ — ข้ามการตรวจเฉพาะเว็บ
        info.update({
            "cache": "-", "slug": "-", "manifest": "-", "manifest_ok": True,
            "index_assets": 0, "scripts": 0, "css": 0, "motion": "-",
            "videos": 0, "manifests": 0, "lessons_note": "-", "workflow": "",
            "branch": git_branch(),
            "commit": git("log", "--oneline", "-1") or "-",
            "dirty": bool(git("status", "--porcelain")),
        })
        return info
    sw = read(SITE / "sw.js")
    m = re.search(r"const CURRENT='([^']+)'", sw)
    info["cache"] = m.group(1) if m else "?"
    info["slug"] = info["cache"].removeprefix("codecraft-offline-")
    info["manifest"] = f"offline-manifest-{info['slug']}.json"
    info["manifest_ok"] = (SITE / info["manifest"]).exists()
    info["index_assets"] = len(re.findall(r'(?:src|href)="assets/', read(SITE / "index.html")))
    info["scripts"] = len(list((SITE / "assets" / "packed-main-v1").glob("*.js")))
    info["css"] = len(list((SITE / "assets" / "css").glob("*.css")))
    motions = (SITE / "assets" / "packed-main-v1").glob("cc-motion-offline-v*.js")
    ranked = []
    for f in motions:
        m = re.search(r"-v(\d+)\.js$", f.name)
        if m:
            ranked.append((int(m.group(1)), f.name))
    info["motion"] = max(ranked)[1] if ranked else "?"
    info["videos"] = len(list((SITE / "assets" / "videos").glob("*")))
    info["manifests"] = len(list(SITE.glob("offline-manifest-*.json")))
    info["lessons_note"] = "43 บท (7 core + push จาก v41-*/v56-*)"
    info["workflow"] = read(ROOT / ".github" / "workflows" / "pages.yml")
    info["branch"] = git_branch()
    info["commit"] = git("log", "--oneline", "-1") or "-"
    info["dirty"] = bool(git("status", "--porcelain"))
    return info


def git_branch() -> str:
    name = git("rev-parse", "--abbrev-ref", "HEAD")
    if not name or name == "HEAD":  # repo ที่ยังไม่มี commit
        name = git("symbolic-ref", "--short", "-q", "HEAD") or "no-commit"
    return name


def git(*args: str) -> str:
    try:
        return subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=10
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def drift_notes(info: dict) -> list[str]:
    """เทียบสิ่งที่ความจำเป็นกับความจริงใน repo → เตือนเมื่อความจำล้าสมัย"""
    notes: list[str] = []
    if not info.get("has_site", True):
        return notes
    cached = next((f for f in load()["facts"] if f["tag"] == "fact" and "cache" in f.get("keys", [])), None)
    if cached:
        old = re.search(r"codecraft-offline-[\w.\-]+", cached["text"])
        if old and old.group(0) != info["cache"]:
            notes.append(
                f"ความจำล้าสมัย: จำ cache '{old.group(0)}' แต่จริงคือ '{info['cache']}' → อัปเดตด้วย learn"
            )
    if info.get("cache") in ("?", None):
        notes.append("อ่าน CURRENT จาก codecraft/sw.js ไม่ได้ (โฟลเดอร์เว็บไม่ครบ)")
    elif not info["manifest_ok"]:
        notes.append(f"manifest ของ CURRENT ไม่มีอยู่: {info['manifest']}")
    if info.get("workflow") and "[main]" not in info["workflow"]:
        notes.append("pages.yml อาจไม่ได้ trigger จาก main")
    return notes


# ---------------------------------------------------------------- render
def write_memory_md(data: dict) -> None:
    info = probe()
    lines = [
        "# MEMORY — CODECRAFT (repo kuroya)",
        "",
        "> ไฟล์นี้สร้างอัตโนมัติจาก `scripts/agent_memory.py` — **ห้ามแก้มือ**",
        "> แก้ที่ `scripts/agent_memory.py learn \"...\"` หรือแก้ `index.json`",
        "",
        f"อัปเดต: {now()} · facts: {len(data['facts'])} · branch: `{info['branch']}`",
        "",
        "## สถานะปัจจุบันของ repo (ตรวจสดทุกครั้งที่สร้าง)",
        "",
        f"- cache/manifest: `{info['slug']}` (manifest {'ครบ' if info['manifest_ok'] else 'ขาด'})",
        f"- index.html อ้าง asset {info['index_assets']} จุด · JS {info['scripts']} ไฟล์ · CSS {info['css']} ไฟล์",
        f"- สคริปต์ออฟไลน์ล่าสุด: `{info['motion']}` · manifest สะสม {info['manifests']} ไฟล์",
        f"- บทเรียน: {info['lessons_note']}",
        f"- commit ล่าสุด: `{info['commit']}`",
        "",
    ]
    notes = drift_notes(info)
    if notes:
        lines += ["## ⚠ ต้องสนใจ", ""] + [f"- {n}" for n in notes] + [""]

    groups = {}
    for fact in data["facts"]:
        groups.setdefault(fact["tag"], []).append(fact)
    titles = {
        "fact": "ข้อเท็จจริงของ repo",
        "convention": "ข้อตกลง/กติกา",
        "gotcha": "กับดัก (เจอมาแล้ว)",
        "decision": "การตัดสินใจที่ล็อกไว้",
        "command": "คำสั่งที่ใช้บ่อย",
        "todo": "งานค้าง",
    }
    for tag in TAGS:
        facts = sorted(groups.get(tag, []), key=lambda f: f["id"])
        if not facts:
            continue
        lines += [f"## {titles[tag]}", ""]
        for f in facts:
            key = f" `[{', '.join(f['keys'])}]`" if f.get("keys") else ""
            lines.append(f"- **#{f['id']}** {f['text']}{key} _(อัปเดต {f['updated'][:10]})_")
        lines.append("")
    MEMORY_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def journal(event: str) -> None:
    MEM.mkdir(parents=True, exist_ok=True)
    with JOURNAL.open("a", encoding="utf-8") as fh:
        fh.write(f"- {now()} — {event}\n")


# ---------------------------------------------------------------- commands
def cmd_brief(args) -> int:
    data = load()
    info = probe()
    print(f"## สถานะ repo ({info['branch'] or '?'} @ {info['commit'] or '?'})")
    if info.get("has_site"):
        print(f"cache: {info['slug']} · manifest {'ok' if info['manifest_ok'] else 'MISSING'} · "
              f"asset {info['index_assets']} · js {info['scripts']} · css {info['css']}")
    else:
        print("โหมด portable: ไม่พบ codecraft/ — ข้ามการตรวจเฉพาะเว็บ")
    notes = drift_notes(info)
    for n in notes:
        print(f"⚠ {n}")
    print(f"\n## ความจำ ({len(data['facts'])} ข้อ)")
    for tag in TAGS:
        facts = [f for f in data["facts"] if f["tag"] == tag]
        if not facts:
            continue
        print(f"\n### {tag}")
        for f in sorted(facts, key=lambda x: -x.get("hits", 1)):
            print(f"- [#{f['id']}] {f['text']}")
    last = data["sessions"][-1] if data["sessions"] else None
    if last:
        print(f"\n(session ก่อน: {last['at']} — {last['summary']})")
    return 0


def cmd_learn(args) -> int:
    fact = add_fact(args.text, args.tag, "manual", *args.key)
    journal(f"learn [{fact['tag']}] {fact['text']} (id #{fact['id']})")
    print(f"บันทึกแล้ว #{fact['id']} [{fact['tag']}] {fact['text']}")
    return 0


def cmd_recall(args) -> int:
    facts = recall(args.query, args.tag)
    if not facts:
        print("ไม่พบความจำที่ตรงกัน")
        return 1
    for f in facts:
        print(f"#{f['id']} [{f['tag']}] {f['text']}  ({f['source']}, {f['updated'][:10]}, hits {f.get('hits', 1)})")
    return 0


def cmd_forget(args) -> int:
    data = load()
    before = len(data["facts"])
    data["facts"] = [f for f in data["facts"] if f["id"] != args.id]
    if len(data["facts"]) == before:
        print(f"ไม่พบ #{args.id}")
        return 1
    save(data)
    journal(f"forget #{args.id}")
    print(f"ลบ #{args.id} แล้ว")
    return 0


def run(cmd: list[str]) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def cmd_verify(args) -> int:
    """รันการตรวจทั้งหมด แล้วเก็บผลลงความจำ (จำได้ว่าเคยผ่าน/ไม่ผ่านเมื่อไร)"""
    candidates = [
        ("assets", [sys.executable, "scripts/check_links.py", "--quiet"]),
        ("version", [sys.executable, "scripts/bump_version.py", "--check"]),
    ]
    info = probe()
    checks = [c for c in candidates if info.get("has_site") and (ROOT / c[1][1]).exists()]
    if not checks:
        if not info.get("has_site"):
            print("โหมด portable: ไม่มี codecraft/ → ข้ามการตรวจเฉพาะเว็บ")
            return 0
        print("ไม่มีสคริปต์ตรวจในโปรเจกต์นี้ (ข้าม verify)")
        return 0
    results = []
    for name, cmd in checks:
        code, out = run(cmd)
        results.append((name, code == 0, out.splitlines()[-1] if out else ""))
    ok = all(r[1] for r in results)
    for name, passed, tail in results:
        print(f"{'✓' if passed else '✗'} {name}: {tail}")
    add_fact(
        f"ตรวจ {len(results)} ชุด ({', '.join(n for n, _, _ in results)}) → "
        f"{'ผ่านทั้งหมด' if ok else 'มีปัญหา'} เมื่อ {now()}",
        "fact",
        "verify",
        "verify",
    )
    journal(f"verify {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def cmd_stats(args) -> int:
    data = load()
    info = probe()
    print(f"facts: {len(data['facts'])} · sessions: {len(data['sessions'])}")
    for tag in TAGS:
        n = sum(1 for f in data["facts"] if f["tag"] == tag)
        if n:
            print(f"  {tag:12s} {n}")
    print(f"memory dir: {MEM.relative_to(ROOT)} · cache: {info['slug']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="ความจำของ agent สำหรับ repo นี้")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("brief", help="สรุปสถานะ + ความจำทั้งหมด")
    p.set_defaults(func=cmd_brief)

    p = sub.add_parser("learn", help="จำข้อเท็จจริงใหม่")
    p.add_argument("text")
    p.add_argument("--tag", default="fact", choices=TAGS)
    p.add_argument("--key", action="append", default=[], help="คำค้นช่วยจำ (ใส่ได้หลายครั้ง)")
    p.set_defaults(func=cmd_learn)

    p = sub.add_parser("recall", help="ค้นความจำ")
    p.add_argument("query", nargs="?")
    p.add_argument("--tag", choices=TAGS)
    p.set_defaults(func=cmd_recall)

    p = sub.add_parser("forget", help="ลบความจำตาม id")
    p.add_argument("id", type=int)
    p.set_defaults(func=cmd_forget)

    p = sub.add_parser("verify", help="รันตรวจทั้งหมดและบันทึกผล")
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("stats", help="สถิติความจำ")
    p.set_defaults(func=cmd_stats)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
