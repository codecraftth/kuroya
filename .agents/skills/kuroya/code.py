#!/usr/bin/env python3
"""kuroya code.py — ตัวช่วยเขียนโค้ด (ใช้ได้ทุกโปรเจกต์ ใช้แค่ python3 มาตรฐาน)

    python3 .agents/skills/kuroya/code.py scan          ตรวจโปรเจกต์ + คำสั่งที่ควรใช้
    python3 .agents/skills/kuroya/code.py plan "งาน"     วางแผน + หาไฟล์ที่เกี่ยวข้อง → .agent/PLAN.md
    python3 .agents/skills/kuroya/code.py check         รัน lint/test/typecheck ที่ตรวจพบ
    python3 .agents/skills/kuroya/code.py review        ตรวจ diff ก่อนส่งงาน

ทุกคำสั่งรองรับ --json (ผลลัพธ์แบบเครื่องอ่าน)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build",
             "out", "target", "vendor", "coverage", ".next", ".nuxt", ".cache", "assets",
             "static", "public", "media", "videos", "images", "img", "fonts", "generated"}
LANG_BY_EXT = {
    ".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".jsx": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".vue": "Vue",
    ".svelte": "Svelte", ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin",
    ".php": "PHP", ".rb": "Ruby", ".cs": "C#", ".c": "C", ".h": "C", ".cpp": "C++",
    ".swift": "Swift", ".sh": "Shell", ".sql": "SQL", ".html": "HTML", ".css": "CSS",
}
CODE_EXT = set(LANG_BY_EXT)
# exit code ที่แปลว่า "ไม่มีอะไรให้ตรวจ / เครื่องมือใช้ไม่ได้" ไม่ใช่โค้ดพัง
NOOP_CODES = {
    "test": {3, 4, 5},   # pytest: 3=internal, 4=usage, 5=no tests collected
    "_default": {3},
}
SKIP_NAME = re.compile(r"(offline-manifest|package-lock|yarn\.lock|pnpm-lock|\.min\.|bundle\.min|"
                       r"^MEMORY\.md$|^journal\.md$)")
DEBUG_PATTERNS = [
    (re.compile(r"\bconsole\.log\s*\("), "console.log"),
    (re.compile(r"\bdebugger\b"), "debugger"),
    (re.compile(r"\bbreakpoint\s*\(\s*\)"), "breakpoint()"),
    (re.compile(r"\bpdb\.set_trace\b"), "pdb.set_trace"),
    (re.compile(r"^\s*print\s*\("), "print()"),
    (re.compile(r"\bvar_dump\s*\(|\bdd\s*\("), "var_dump/dd"),
]


# ─────────────────────────── พื้นฐาน ───────────────────────────
def project_root() -> Path:
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / ".git").exists():
            return p
    return here


def walk_files(root: Path, limit: int = 4000):
    n = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for f in filenames:
            yield Path(dirpath) / f
            n += 1
            if n >= limit:
                return


def run(cmd: str, root: Path, timeout: int = 600):
    try:
        p = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True, timeout=timeout)
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode, out.strip()
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as e:  # noqa: BLE001
        return 125, str(e)


def _has_module(name: str) -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec(name) is not None
    except Exception:  # noqa: BLE001
        return False


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


# ─────────────────────────── scan ───────────────────────────
def detect(root: Path):
    langs: dict[str, int] = {}
    total = 0
    for f in walk_files(root):
        lang = LANG_BY_EXT.get(f.suffix.lower())
        if lang:
            langs[lang] = langs.get(lang, 0) + 1
            total += 1
    commands: list[tuple[str, str]] = []  # (ชื่อ, คำสั่ง)
    notes: list[str] = []

    pkg = load_json(root / "package.json")
    if pkg is not None:
        scripts = pkg.get("scripts") or {}
        for key in ("lint", "typecheck", "test", "build"):
            if key in scripts:
                runner = "npm run" if (root / "package-lock.json").exists() else "npm run"
                if (root / "pnpm-lock.yaml").exists():
                    runner = "pnpm"
                elif (root / "yarn.lock").exists():
                    runner = "yarn"
                commands.append((key, f"{runner} {key}" if runner != "pnpm" else f"pnpm {key}"))
        if not commands:
            notes.append("package.json ไม่มีสคริปต์ lint/test — ใช้ node --check กับไฟล์ที่แก้")
    if (root / "pyproject.toml").exists() or (root / "requirements.txt").exists() or langs.get("Python"):
        has_tests = (root / "tests").exists() or (root / "test").exists() or \
            any(root.glob("test_*.py")) or any(root.glob("*_test.py"))
        if has_tests:
            if shutil.which("pytest"):                 # มีคำสั่ง pytest โดยตรง
                commands.append(("test", "pytest -q"))
            elif _has_module("pytest"):                # ใช้ผ่าน python -m
                commands.append(("test", "python3 -m pytest -q"))
        if shutil.which("ruff"):
            commands.append(("lint", "ruff check ."))
        if shutil.which("mypy") and (root / "mypy.ini").exists():
            commands.append(("typecheck", "mypy ."))
    if (root / "Makefile").exists():
        makefile = (root / "Makefile").read_text(encoding="utf-8", errors="ignore")
        for target in ("lint", "test", "check"):
            if re.search(rf"^{target}:", makefile, re.M):
                commands.append((f"make {target}", f"make {target}"))
    if (root / "go.mod").exists():
        commands += [("test", "go test ./..."), ("vet", "go vet ./...")]
    if (root / "Cargo.toml").exists():
        commands += [("test", "cargo test"), ("lint", "cargo clippy --quiet")]
    seen, uniq = set(), []
    for name, cmd in commands:
        if cmd not in seen:
            seen.add(cmd)
            uniq.append((name, cmd))
    return {"root": str(root), "files": total, "languages": langs,
            "commands": uniq, "notes": notes}


def cmd_scan(args) -> int:
    info = detect(project_root())
    if args.json:
        print(json.dumps(info, ensure_ascii=False))
        return 0
    print(f"════ สภาพโปรเจกต์ @ {info['root']} ════")
    langs = sorted(info["languages"].items(), key=lambda kv: -kv[1])[:6]
    print(f"  ไฟล์โค้ด: {info['files']} · ภาษา: " + (", ".join(f"{k} ({v})" for k, v in langs) or "-"))
    if shutil.which("git") and (Path(info["root"]) / ".git").exists():
        rc, branch = run("git rev-parse --abbrev-ref HEAD", Path(info["root"]))
        if rc == 0:
            print(f"  branch: {branch}")
    print("  คำสั่งที่ใช้ตรวจได้:")
    if info["commands"]:
        for name, cmd in info["commands"]:
            print(f"    - {name:<10} {cmd}")
    else:
        print("    (ไม่พบ lint/test — ตรวจด้วยมือ: python3 -m py_compile / bash -n / node --check)")
    for n in info["notes"]:
        print(f"  หมายเหตุ: {n}")
    return 0


# ─────────────────────────── plan ───────────────────────────
STOP = {"the", "and", "for", "with", "this", "that", "ให้", "แล้ว", "และ", "ของ", "กับ", "ที่"}


def keywords(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z_][A-Za-z0-9_.\-]{1,}|[\u0E00-\u0E7F]{4,}", text)
    out = []
    for w in words:
        if w.lower() in STOP or w in out:
            continue
        out.append(w)
    return out[:8]


def find_refs(root: Path, words: list[str], limit: int = 15) -> list[tuple[str, int]]:
    hits: dict[str, int] = {}
    for f in walk_files(root):
        if f.suffix.lower() not in LANG_BY_EXT and f.suffix.lower() not in {".md", ".json", ".yml", ".yaml", ".toml"}:
            continue
        if SKIP_NAME.search(f.name):
            continue
        try:
            if f.stat().st_size > 400_000:
                continue
            text = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:  # noqa: BLE001
            continue
        low = text.lower()
        score = sum(low.count(w.lower()) for w in words)
        if f.name.lower() in [w.lower() for w in words]:   # ชื่อไฟล์ตรงกับงาน
            score += 10
        if score:
            hits[str(f.relative_to(root))] = score
    ranked = sorted(hits.items(), key=lambda kv: -kv[1])
    out, per_dir = [], {}
    for rel, score in ranked:
        d = str(Path(rel).parent)
        if per_dir.get(d, 0) >= 3:   # ไม่ให้โฟลเดอร์เดียวกินทั้งรายการ
            continue
        per_dir[d] = per_dir.get(d, 0) + 1
        out.append((rel, score))
        if len(out) >= limit:
            break
    return out


def cmd_plan(args) -> int:
    root = project_root()
    task = " ".join(args.task or []).strip()
    if not task:
        # ไม่ระบุงาน → อ่านจาก .agent/TASK.md (ที่ demo.sh / go.sh สร้างไว้)
        task_file = root / ".agent" / "TASK.md"
        if task_file.exists():
            body = task_file.read_text(encoding="utf-8", errors="ignore")
            body = re.sub(r"(?s)^#.*?\n", "", body, count=1)
            body = body.split("## วิธีทำงาน")[0]
            task = " ".join(body.split()).strip()
            task = re.sub(r"<!--.*?-->", "", task).strip() or "งานตาม .agent/TASK.md"
        else:
            print('ใช้: code.py plan "งานที่ต้องทำ"  (หรือสร้าง .agent/TASK.md ก่อน)', file=sys.stderr)
            return 2
    info = detect(root)
    words = keywords(task)
    refs = find_refs(root, words) if words else []
    plan = [
        f"# แผนงาน: {task}", "",
        f"โปรเจกต์: `{root}`",
        f"ภาษา: " + (", ".join(f"{k} ({v})" for k, v in sorted(info['languages'].items(), key=lambda kv: -kv[1])[:5]) or "-"),
        "", "## ไฟล์ที่น่าจะเกี่ยว (เรียงตามความเกี่ยวข้อง)",
    ]
    plan += [f"- `{p}` ({n} ครั้ง)" for p, n in refs] or ["- (ไม่พบคำค้นในไฟล์ — เริ่มจากอ่านโครงสร้างด้วย `code.py scan`)"]
    plan += [
        "", "## ขั้นตอน",
        "1. อ่านไฟล์ที่เกี่ยวข้องจริง (อย่าเดา) — ระบุจุดที่ต้องแก้เป็นบรรทัด",
        "2. ระบุ \"นิยามเสร็จ\" ให้ชัด: ต้องเห็นอะไรถึงถือว่าผ่าน",
        "3. แก้ให้น้อยที่สุด — เฉพาะไฟล์ในขอบเขต",
        "4. ทดสอบ: `python3 .agents/skills/kuroya/code.py check` (หรือคำสั่งที่ scan แนะนำ)",
        "5. ตรวจก่อนส่ง: `python3 .agents/skills/kuroya/code.py review`",
        "6. ส่งกลับ: `git diff > /tmp/change.patch` (ห้าม push)",
        "", "## ความเสี่ยง/ข้อควรระวัง",
    ]
    if info["commands"]:
        plan.append("- คำสั่งตรวจที่โปรเจกต์นี้มี: " + ", ".join(c for _, c in info["commands"]))
    else:
        plan.append("- โปรเจกต์ไม่มี lint/test — ต้องมี \"ทดสอบด้วยมือ\" อย่างน้อย 1 อย่าง และบอกไว้ในรายงาน")
    plan.append("- ถ้าต้องแก้ไฟล์นอกขอบเขต → หยุดแล้วถามก่อน")

    (root / ".agent").mkdir(exist_ok=True)
    (root / ".agent" / "PLAN.md").write_text("\n".join(plan) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps({"status": "ok", "plan": ".agent/PLAN.md", "refs": refs, "keywords": words}, ensure_ascii=False))
        return 0
    print("\n".join(plan))
    print("\n📌 เขียนแผนไว้ที่ .agent/PLAN.md")
    return 0


# ─────────────────────────── check ───────────────────────────
def cmd_check(args) -> int:
    root = project_root()
    if args.syntax_only:
        return syntax_check(root, args)
    info = detect(root)
    cmds = info["commands"]
    if args.only:
        cmds = [c for c in cmds if args.only in c[0] or args.only in c[1]]
    if not cmds:
        return syntax_check(root, args)
    if args.json:
        results = []
        for name, cmd in cmds:
            rc, out = run(cmd, root)
            noop = rc in NOOP_CODES.get(name, NOOP_CODES["_default"])
            results.append({"name": name, "cmd": cmd, "code": rc,
                            "noop": noop, "out": out[-2000:]})
        bad = [r for r in results if r["code"] != 0 and not r["noop"]]
        print(json.dumps({"results": results, "failed": len(bad)}, ensure_ascii=False))
        return 0 if not bad else 1
    failed = 0
    for name, cmd in cmds:
        if args.dry_run:
            print(f"  ▸ จะรัน: {cmd}")
            continue
        print(f"▶ {name}: {cmd}")
        rc, out = run(cmd, root)
        if rc in NOOP_CODES.get(name, NOOP_CODES["_default"]):
            print(f"  ⚠️  ไม่มีอะไรให้ตรวจ (exit {rc}) — ไม่นับว่าล้ม")
            continue
        if rc == 0:
            print("  ✅ ผ่าน")
        else:
            failed += 1
            print(f"  ❌ ไม่ผ่าน (exit {rc})")
            tail = "\n".join(out.splitlines()[-25:])
            if tail:
                print("  ── ท้ายผลลัพธ์ ──")
                print("\n".join("  " + ln for ln in tail.splitlines()))
    if args.dry_run:
        return 0
    print("\n" + ("✅ ตรวจผ่านทั้งหมด" if not failed else f"❌ ไม่ผ่าน {failed} คำสั่ง — แก้ก่อนส่งงาน"))
    return 0 if not failed else 1


def changed_files(root: Path) -> list[Path]:
    """ไฟล์ที่แก้: ใช้ git ถ้ามี ไม่งั้นใช้ mtime ล่าสุด (15 นาที)"""
    rc, out = run("git ls-files --others --exclude-standard --modified", root)
    if rc != 0:
        import time
        cut = time.time() - 15 * 60
        return [f for f in walk_files(root)
                if f.is_file() and "/.agents/" not in str(f) and f.stat().st_mtime >= cut]
    seen, files = set(), []
    for rel in out.splitlines():
        rel = rel.strip()
        if rel and rel not in seen:
            seen.add(rel)
            files.append(root / rel)
    return files


def syntax_check(root: Path, args) -> int:
    """ตรวจ syntax ของไฟล์ที่แก้ (py/sh/js/json) — ไม่พึ่ง git ไม่พึ่ง lint/test"""
    targets = getattr(args, "paths", None) or []
    files = [root / t for t in targets] if targets else changed_files(root)
    if not files:
        print("⚠️  ไม่พบ lint/test และไม่พบไฟล์ที่เพิ่งแก้ (15 นาทีล่าสุด / git status ว่าง)")
        print("    รันเองได้: python3 -m py_compile <file.py> · bash -n <file.sh> · node --check <file.js>")
        return 0
    checks = {".py": 'python3 -m py_compile "{f}"', ".sh": 'bash -n "{f}"',
              ".json": 'python3 -m json.tool "{f}" >/dev/null', ".js": 'node --check "{f}"',
              ".mjs": 'node --check "{f}"'}
    failed, ran = 0, 0
    for f in files:
        tpl = checks.get(f.suffix.lower())
        if not tpl:
            continue
        ran += 1
        cmd = tpl.format(f=str(f))
        if args.dry_run:
            print(f"  ▸ จะรัน: {cmd}")
            continue
        rc, out = run(cmd, root)
        if rc == 0:
            print(f"  ✅ {f.relative_to(root)}")
        else:
            failed += 1
            print(f"  ❌ {f.relative_to(root)}")
            print("\n".join("     " + ln for ln in out.splitlines()[:8]))
    if args.dry_run:
        return 0
    if ran == 0:
        print(f"⚠️  ไม่มี lint/test และไฟล์ที่แก้ ({len(files)}) ไม่ใช่ py/sh/js/json — ต้องทดสอบด้วยมือ")
        return 0
    print("\n" + ("✅ syntax ผ่านทุกไฟล์" if not failed else f"❌ syntax ผิด {failed} ไฟล์"))
    return 0 if not failed else 1


# ─────────────────────────── review ───────────────────────────
def diff_text(root: Path) -> str:
    rc, out = run("git diff --no-color HEAD", root)
    if rc != 0:
        rc, out = run("git diff --no-color", root)
    return out if rc == 0 else ""


def cmd_review(args) -> int:
    root = project_root()
    if not (root / ".git").exists():
        print("⚠️  ไม่ใช่ git repo — ตรวจ diff ไม่ได้ (ใช้ `code.py check` แทน)")
        return 0
    stat_rc, stat = run("git diff --stat HEAD", root)
    untracked_rc, untracked = run("git ls-files --others --exclude-standard", root)
    diff = diff_text(root)
    files = []
    for line in (stat or "").splitlines():
        m = re.match(r"\s*(.+?)\s+\|\s+(\d+)\s*(\+*)(-*)", line)
        if m:
            files.append({"file": m.group(1).strip(), "lines": int(m.group(2))})
    untracked_list = [u for u in (untracked or "").splitlines() if u.strip()]
    added = [ln[1:] for ln in diff.splitlines() if ln.startswith("+") and not ln.startswith("+++")]
    new_files = []
    for rel in untracked_list:
        if rel.startswith(".agent/") or "/.agents/" in rel or rel.startswith(".agents/"):
            continue
        fp = root / rel
        if not fp.is_file() or SKIP_NAME.search(fp.name):
            continue
        try:
            body = fp.read_text(encoding="utf-8", errors="ignore")
        except Exception:  # noqa: BLE001
            continue
        new_files.append({"file": rel, "lines": len(body.splitlines())})
        if fp.suffix.lower() in LANG_BY_EXT:      # นับเฉพาะไฟล์โค้ด
            added += [ln for ln in body.splitlines() if ln.strip() and not ln.lstrip().startswith("#!")]
    files += new_files
    warnings: list[str] = []
    for pat, label in DEBUG_PATTERNS:
        pat_name = getattr(pat, "pattern", "")
        hits = [ln for ln in added if pat.search(ln)]
        if hits:
            warnings.append(f"พบ {label} ในบรรทัดที่เพิ่ม ({len(hits)} บรรทัด) — เอาออกก่อนส่ง")
    for f in files:
        if f["lines"] > 400:
            warnings.append(f"{f['file']} เปลี่ยน {f['lines']} บรรทัด — ใหญ่ผิดปกติ ตรวจว่าไม่ได้จัดรูปแบบทั้งไฟล์")
    if args.only:
        outside = [f["file"] for f in files if not any(f["file"].startswith(p) for p in args.only)]
        if outside:
            warnings.append("ไฟล์นอกขอบเขตที่ถูกแก้: " + ", ".join(outside))
    leftovers = [ln for ln in added if re.search(r"\b(TODO|FIXME|XXX)\b", ln)]
    if leftovers:
        warnings.append(f"มี TODO/FIXME ใหม่ {len(leftovers)} จุด — ต้องบอกในรายงาน")

    data = {"files": files, "added": len(added), "warnings": warnings, "untracked": untracked_list}
    if args.json:
        print(json.dumps(data, ensure_ascii=False))
        return 1 if warnings and not args.warn else 0
    print("════ ตรวจ diff ก่อนส่งงาน ════")
    if not files:
        print("  (ยังไม่มีไฟล์ที่แก้ — ถ้าเพิ่งสร้างไฟล์ใหม่ ดูรายการ untracked ด้านล่าง)")
    for f in files:
        print(f"  · {f['file']} ({f['lines']} บรรทัด)")
    others = [u for u in untracked_list if not (u.startswith(".agent/") or u.startswith(".agents/") or "/.agents/" in u)]
    if others:
        print("  ไฟล์ใหม่ที่ยังไม่ track: " + ", ".join(others[:8]))
    print(f"  รวม: {len(files)} ไฟล์ · +{len(added)} บรรทัด")
    if warnings:
        print("\n  ⚠️  ต้องจัดการ:")
        for w in warnings:
            print(f"    - {w}")
    else:
        print("\n  ✅ ไม่พบปัญหา")
    print("\n  ส่งงาน: git diff > /tmp/change.patch  (ห้าม push)")
    return 1 if warnings and not args.warn else 0



# ─────────────────────────── auto ───────────────────────────
def auto_task(root: Path) -> str:
    tf = root / ".agent" / "TASK.md"
    if tf.exists():
        body = tf.read_text(encoding="utf-8", errors="ignore")
        body = body.split("## วิธีทำงาน")[0]
        body = re.sub(r"(?s)^#.*?\n", "", body, count=1)
        body = re.sub(r"<!--.*?-->", "", body, flags=re.S).strip()
        if body:
            return " ".join(body.split())
    return ""


def suggest_focus(root: Path, info: dict) -> list[str]:
    """เดาว่าควรเริ่มตรงไหน โดยดูจากสภาพจริง (ไม่เดาสุ่ม)"""
    out: list[str] = []
    for rel in (".agent/TASK.md",):
        if not (root / rel).exists():
            out.append("ยังไม่มี `.agent/TASK.md` → ใช้ `go.sh \"งาน: ...\"` ตั้งงานก่อน")
    if not info["commands"]:
        out.append("ไม่พบ lint/test → ควรเพิ่มอย่างน้อย 1 อย่าง (หรือใช้ `code.py check --syntax-only`)")
    langs = info["languages"]
    if not langs:
        out.append("แทบไม่พบไฟล์โค้ด → ยืนยันว่าอยู่ถูกโฟลเดอร์")
    if (root / "README.md").exists():
        readme = (root / "README.md").read_text(encoding="utf-8", errors="ignore")
        if len(readme) < 200:
            out.append("`README.md` สั้นมาก — เติมวิธีใช้/คำสั่งให้ครบ")
    for name in ("TODO.md", "NOTES.md"):
        if (root / name).exists():
            out.append(f"มี `{name}` — ตรวจว่างานในนั้นยังค้างอยู่ไหม")
    return out


def cmd_auto(args) -> int:
    root = project_root()
    info = detect(root)
    task = " ".join(args.task or []).strip() or auto_task(root)
    words = keywords(task) if task else []
    refs = find_refs(root, words) if words else []
    focus = suggest_focus(root, info)

    lines = ["# AUTO — สรุปสภาพโปรเจกต์ + แผนลงมือ", ""]
    lines += [f"โปรเจกต์: `{root}`",
              "ภาษา: " + (", ".join(f"{k} ({v})" for k, v in sorted(info['languages'].items(), key=lambda kv: -kv[1])[:5]) or "-"),
              f"ไฟล์โค้ด: {info['files']}",
              "", "## งาน"]
    lines.append(f"- {task}" if task else "- (ยังไม่ได้ตั้งงาน — ใช้ `go.sh \"งาน: ...\"` หรือ `code.py auto \"งาน\"`)")
    lines += ["", "## ไฟล์ที่น่าจะเกี่ยว"]
    lines += [f"- `{p}` ({n} ครั้ง)" for p, n in refs] or ["- (ไม่พบคำค้น — เริ่มจากอ่านโครงสร้าง)"]
    lines += ["", "## สิ่งที่ควรทำต่อ (จากสภาพจริง)"]
    lines += [f"- {f}" for f in focus] or ["- สภาพเรียบร้อย ไม่มีอะไรค้างชัดเจน"]
    lines += ["", "## คำสั่งตรวจ"]
    if info["commands"]:
        lines += [f"- `{c}`" for _, c in info["commands"]]
    lines += ["- `python3 .agents/skills/kuroya/code.py check --syntax-only` (สำรอง)",
              "", "## ขั้นตอน"]
    lines += ["1. อ่านไฟล์ในรายการข้างบนจริง แล้วระบุจุดที่ต้องแก้เป็นบรรทัด",
              "2. แก้ให้น้อยที่สุด เฉพาะไฟล์ในขอบเขต",
              "3. รันคำสั่งตรวจข้างบนให้ผ่าน",
              "4. `python3 .agents/skills/kuroya/code.py review` ต้องไม่มี ⚠️",
              "5. ส่งกลับ `git diff > /tmp/change.patch` (ห้าม push)"]

    (root / ".agent").mkdir(exist_ok=True)
    (root / ".agent" / "PLAN.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps({"status": "ok", "plan": ".agent/PLAN.md", "task": task,
                          "refs": refs, "focus": focus, "commands": [c for _, c in info["commands"]]},
                         ensure_ascii=False))
        return 0
    print("\n".join(lines))
    print("\n📌 แผนอยู่ที่ .agent/PLAN.md")
    return 0


# ─────────────────────────── main ───────────────────────────
def main() -> int:
    argv = sys.argv[1:]
    json_flag = "--json" in argv          # รับ --json ตรงไหนก็ได้
    argv = [a for a in argv if a != "--json"]
    ap = argparse.ArgumentParser(prog="code.py", description="ตัวช่วยเขียนโค้ดของสกิล kuroya")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("scan", help="ตรวจโปรเจกต์ + คำสั่งที่ใช้ตรวจได้")

    p_plan = sub.add_parser("plan", help="วางแผนงาน → .agent/PLAN.md (ไม่ใส่อาร์กิวเมนต์ = อ่าน .agent/TASK.md)")
    p_plan.add_argument("task", nargs="*", help="งานที่ต้องทำ (ไม่ใส่ = อ่าน .agent/TASK.md)")

    p_check = sub.add_parser("check", help="รัน lint/test/typecheck ที่ตรวจพบ")
    p_check.add_argument("--only", default="", help="รันเฉพาะคำสั่งที่มีคำนี้")
    p_check.add_argument("--dry-run", action="store_true", help="แสดงว่าจะรันอะไร")
    p_check.add_argument("--paths", nargs="*", default=[],
                         help="ตรวจเฉพาะไฟล์ที่ระบุ (ใช้กับ --syntax-only)")
    p_check.add_argument("--syntax-only", action="store_true",
                         help="ตรวจ syntax ไฟล์ที่แก้เท่านั้น (ไม่พึ่ง lint/test ของเครื่อง)")

    p_rev = sub.add_parser("review", help="ตรวจ diff ก่อนส่งงาน")
    p_rev.add_argument("--only", nargs="*", default=[], help="จำกัดขอบเขต เช่น src/ docs/")
    p_rev.add_argument("--warn", action="store_true", help="เตือนแต่ไม่ทำให้ exit ไม่เป็น 0")

    ap.add_argument("--json", action="store_true", help="ผลลัพธ์แบบ JSON")
    p_auto = sub.add_parser("auto", help="ทำทุกขั้นเอง: scan + งาน + หาไฟล์ + แผน → .agent/PLAN.md")
    p_auto.add_argument("task", nargs="*", help="งาน (ไม่ใส่ = อ่าน .agent/TASK.md)")

    args = ap.parse_args(argv)
    args.json = json_flag or args.json
    fn = {"scan": cmd_scan, "plan": cmd_plan, "check": cmd_check,
          "review": cmd_review, "auto": cmd_auto}[args.cmd]
    return fn(args)


if __name__ == "__main__":
    sys.exit(main())
