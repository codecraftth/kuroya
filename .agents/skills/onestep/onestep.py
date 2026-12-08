#!/usr/bin/env python3
"""onestep — สกิลทำงานเองจนจบ: รับงาน → วางแผน → ตรวจ → รายงาน (คำสั่งเดียว)

    python3 .agents/skills/onestep/onestep.py <คำสั่ง>

คำสั่ง:
    task "งาน"        ตั้งงาน → .onestep/TASK.md
    plan             วิเคราะห์โปรเจกต์ + หาไฟล์ที่เกี่ยว → .onestep/PLAN.md
    check            รัน lint/test/typecheck ที่ตรวจพบ (หรือตรวจ syntax ให้)
    review           ตรวจ diff ก่อนส่งงาน
    done             check + review + เขียน .onestep/REPORT.md แล้วสรุปผล
    brief            สรุปสถานะสั้น ๆ (ใช้ในแชท)
    remember "..."   จำข้อความลง .onestep/memory.json
    recall <คำ>      ค้นความจำ

ทุกคำสั่งรับ --json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

STATE_DIR = os.environ.get("ONESTEP_DIR", ".onestep")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build",
             "out", "target", "vendor", "coverage", ".next", ".nuxt", ".cache",
             "assets", "static", "public", "media", "videos", "images", "img", "fonts",
             "generated", ".onestep"}
LANG = {".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".ts": "TypeScript",
        ".tsx": "TypeScript", ".jsx": "JavaScript", ".vue": "Vue", ".svelte": "Svelte",
        ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".php": "PHP",
        ".rb": "Ruby", ".cs": "C#", ".c": "C", ".cpp": "C++", ".swift": "Swift",
        ".sh": "Shell", ".html": "HTML", ".css": "CSS", ".sql": "SQL"}
DEBUG = [(r"\bconsole\.log\s*\(", "console.log"), (r"\bdebugger\b", "debugger"),
         (r"\bbreakpoint\s*\(", "breakpoint()"), (r"\bpdb\.set_trace\b", "pdb.set_trace"),
         (r"^\s*print\s*\(", "print()")]
# exit code ที่แปลว่า "ไม่มีอะไรให้ตรวจ/ใช้ผิดวิธี" ไม่ใช่โค้ดพัง
NOOP = {"test": {3, 4, 5}, "_": {3, 4}}


# ───────────────────── พื้นฐาน ─────────────────────
def root() -> Path:
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / ".git").exists():
            return p
    return here


def sdir(r: Path) -> Path:
    d = r / STATE_DIR
    d.mkdir(exist_ok=True)
    return d


def walk(r: Path, limit: int = 4000):
    n = 0
    for dp, dn, fn in os.walk(r):
        dn[:] = [d for d in dn if d not in SKIP_DIRS and not d.startswith(".")]
        for f in fn:
            yield Path(dp) / f
            n += 1
            if n >= limit:
                return


def sh(cmd: str, r: Path, timeout: int = 900):
    try:
        p = subprocess.run(cmd, shell=True, cwd=r, capture_output=True, text=True, timeout=timeout)
        return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as e:  # noqa: BLE001
        return 125, str(e)


def has_module(name: str) -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec(name) is not None
    except Exception:  # noqa: BLE001
        return False


def load_json(p: Path, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return default


def save_json(p: Path, data) -> None:
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


# ───────────────────── ตรวจสภาพโปรเจกต์ ─────────────────────
def detect(r: Path):
    langs: dict[str, int] = {}
    total = 0
    for f in walk(r):
        lang = LANG.get(f.suffix.lower())
        if lang:
            langs[lang] = langs.get(lang, 0) + 1
            total += 1
    cmds: list[tuple[str, str]] = []
    notes: list[str] = []

    pkg = load_json(r / "package.json", None)
    if isinstance(pkg, dict):
        runner = "pnpm" if (r / "pnpm-lock.yaml").exists() else "yarn" if (r / "yarn.lock").exists() else "npm run"
        for key in ("lint", "typecheck", "test", "build"):
            if key in (pkg.get("scripts") or {}):
                cmds.append((key, f"{runner} {key}"))
    if (r / "Makefile").exists():
        mk = (r / "Makefile").read_text(encoding="utf-8", errors="ignore")
        for t in ("lint", "test", "check"):
            if re.search(rf"^{t}:", mk, re.M):
                cmds.append((t, f"make {t}"))
    has_tests = (r / "tests").exists() or (r / "test").exists() or bool(list(r.glob("test_*.py")))
    if has_tests and (shutil.which("pytest") or has_module("pytest")):
        cmds.append(("test", "pytest -q" if shutil.which("pytest") else "python3 -m pytest -q"))
    if (r / "pyproject.toml").exists() or (r / "requirements.txt").exists():
        if shutil.which("ruff"):
            cmds.append(("lint", "ruff check ."))
        if shutil.which("mypy") and (r / "mypy.ini").exists():
            cmds.append(("typecheck", "mypy ."))
    if (r / "go.mod").exists():
        cmds += [("test", "go test ./..."), ("vet", "go vet ./...")]
    if (r / "Cargo.toml").exists():
        cmds += [("test", "cargo test"), ("lint", "cargo clippy --quiet")]
    seen, uniq = set(), []
    for n, c in cmds:
        if c not in seen:
            seen.add(c)
            uniq.append((n, c))
    if not uniq:
        notes.append("ไม่พบ lint/test — จะตรวจ syntax ของไฟล์ที่แก้ให้")
    return {"root": str(r), "files": total, "languages": langs, "commands": uniq, "notes": notes}


# ───────────────────── งาน / แผน ─────────────────────
def read_task(r: Path) -> str:
    p = sdir(r) / "TASK.md"
    if not p.exists():
        return ""
    body = p.read_text(encoding="utf-8", errors="ignore").split("---")[0]
    body = re.sub(r"(?s)^#.*?\n", "", body, count=1)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    return " ".join(body.split())


def kw(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z_][A-Za-z0-9_.\-]{1,}|[\u0E00-\u0E7F]{4,}", text)
    skip = {"the", "and", "for", "with", "this", "that", "ให้", "แล้ว", "และ", "ของ", "กับ", "ที่", "การ", "อย่าง"}
    out = []
    for w in words:
        if w.lower() in skip or w in out:
            continue
        out.append(w)
    return out[:8]


def find_refs(r: Path, words: list[str], limit: int = 12):
    hits: dict[str, int] = {}
    for f in walk(r):
        if f.suffix.lower() not in LANG and f.suffix.lower() not in {".md", ".json", ".yml", ".yaml", ".toml"}:
            continue
        if re.search(r"(offline-manifest|package-lock|yarn\.lock|pnpm-lock|\.min\.)", f.name):
            continue
        try:
            if f.stat().st_size > 400_000:
                continue
            low = f.read_text(encoding="utf-8", errors="ignore").lower()
        except Exception:  # noqa: BLE001
            continue
        score = sum(low.count(w.lower()) for w in words)
        if f.name.lower() in [w.lower() for w in words]:
            score += 10
        if score:
            hits[str(f.relative_to(r))] = score
    ranked = sorted(hits.items(), key=lambda kv: -kv[1])
    out, per_dir = [], {}
    for rel, sc in ranked:
        d = str(Path(rel).parent)
        if per_dir.get(d, 0) >= 3:
            continue
        per_dir[d] = per_dir.get(d, 0) + 1
        out.append((rel, sc))
        if len(out) >= limit:
            break
    return out


def cmd_task(a) -> int:
    r = root()
    text = " ".join(a.text or []).strip() or read_task(r)
    if not text:
        print("ใช้: onestep.py task \"งานที่ต้องทำ\"", file=sys.stderr)
        return 2
    d = sdir(r)
    (d / "TASK.md").write_text(
        f"# งาน\n\n{text}\n\n---\n\n"
        "## กติกา\n"
        "- อ่านไฟล์จริงก่อนแก้ เปลี่ยนให้น้อยที่สุด\n"
        "- ห้ามแตะไฟล์นอกขอบเขต\n"
        "- ทำจนจบ แล้วรายงาน: แก้อะไร/ไฟล์ไหน · ทดสอบอะไรผ่าน · patch อยู่ไหน · อะไรยังไม่ได้ทำ\n",
        encoding="utf-8")
    st = load_json(d / "state.json", {})
    st.update({"task": text, "started": time.strftime("%Y-%m-%dT%H:%M:%S")})
    save_json(d / "state.json", st)
    mem = load_json(d / "memory.json", {"items": []})
    mem["items"].append({"id": len(mem["items"]) + 1, "tag": "todo", "text": text,
                         "at": st["started"]})
    save_json(d / "memory.json", mem)
    if a.json:
        print(json.dumps({"status": "ok", "task": text}, ensure_ascii=False))
    else:
        print(f"📌 ตั้งงาน: {text}")
    return 0


def build_plan(r: Path, task: str) -> tuple[str, list, dict]:
    info = detect(r)
    words = kw(task) if task else []
    refs = find_refs(r, words) if words else []
    lines = ["# แผนงาน", "", f"โปรเจกต์: `{r}`",
             "ภาษา: " + (", ".join(f"{k} ({v})" for k, v in sorted(info['languages'].items(), key=lambda kv: -kv[1])[:5]) or "-"),
             f"ไฟล์โค้ด: {info['files']}", "", "## งาน", f"- {task or '(ยังไม่ได้ตั้งงาน)'}",
             "", "## ไฟล์ที่น่าจะเกี่ยว"]
    lines += [f"- `{p}` ({n})" for p, n in refs] or ["- (ไม่พบคำค้น — เริ่มจากอ่านโครงสร้าง)"]
    lines += ["", "## ขั้นตอน",
              "1. อ่านไฟล์ข้างบนจริง ระบุจุดที่ต้องแก้เป็นบรรทัด",
              "2. แก้ให้น้อยที่สุด เฉพาะในขอบเขต",
              "3. ตรวจ: `python3 .agents/skills/onestep/onestep.py check`",
              "4. ตรวจ diff: `python3 .agents/skills/onestep/onestep.py review`",
              "5. ปิดงาน: `python3 .agents/skills/onestep/onestep.py done`"]
    lines += ["", "## คำสั่งตรวจ"]
    lines += [f"- `{c}`" for _, c in info["commands"]] or ["- (ไม่มี — ใช้ syntax check อัตโนมัติ)"]
    return "\n".join(lines) + "\n", refs, info


def cmd_plan(a) -> int:
    r = root()
    task = " ".join(a.text or []).strip() or read_task(r)
    plan, refs, info = build_plan(r, task)
    p = sdir(r) / "PLAN.md"
    p.write_text(plan, encoding="utf-8")
    if a.json:
        print(json.dumps({"status": "ok", "plan": str(p.relative_to(r)), "task": task,
                          "refs": [x for x, _ in refs], "commands": [c for _, c in info["commands"]]},
                         ensure_ascii=False))
    else:
        print(plan)
        print(f"📌 {p.relative_to(r)}")
    return 0


# ───────────────────── check / review ─────────────────────
def in_state_dir(rel: str) -> bool:
    return (rel.startswith((".onestep/", ".agent/", ".agents/")) or "/.agents/" in rel
            or "/.onestep/" in rel)


def changed(r: Path) -> list[Path]:
    rc, out = sh("git ls-files --others --exclude-standard --modified", r)
    if rc == 0:
        return [r / x.strip() for x in out.splitlines() if x.strip() and not in_state_dir(x.strip())]
    cut = time.time() - 15 * 60
    return [f for f in walk(r) if "/.onestep/" not in str(f) and f.stat().st_mtime >= cut]


def syntax(r: Path, files: list[Path], dry=False) -> tuple[int, list[str]]:
    tpl = {".py": 'python3 -m py_compile "{f}"', ".sh": 'bash -n "{f}"',
           ".json": 'python3 -m json.tool "{f}" >/dev/null', ".js": 'node --check "{f}"',
           ".mjs": 'node --check "{f}"'}
    fails, log = 0, []
    ran = 0
    for f in files:
        t = tpl.get(f.suffix.lower())
        if not t or not f.is_file():
            continue
        ran += 1
        cmd = t.format(f=f)
        if dry:
            log.append("▸ " + cmd)
            continue
        rc, out = sh(cmd, r)
        if rc == 0:
            log.append(f"✅ {f.relative_to(r)}")
        else:
            fails += 1
            log.append(f"❌ {f.relative_to(r)}")
            log += ["   " + ln for ln in out.splitlines()[:6]]
    if ran == 0:
        log.append("(ไม่มีไฟล์ py/sh/js/json ที่แก้ — ต้องทดสอบด้วยมือ)")
    return fails, log


def cmd_check(a) -> int:
    r = root()
    info = detect(r)
    files = changed(r)
    if a.syntax_only or not info["commands"]:
        fails, log = syntax(r, files, a.dry_run)
        print("\n".join(log))
        ok = fails == 0
        print("\n" + ("✅ ผ่าน" if ok else f"❌ syntax ผิด {fails} ไฟล์"))
        if a.json:
            print(json.dumps({"ok": ok, "failed": fails}, ensure_ascii=False))
        return 0 if ok else 1
    fails, results = 0, []
    for name, cmd in info["commands"]:
        if a.only and a.only not in name and a.only not in cmd:
            continue
        if a.dry_run:
            print("▸ " + cmd)
            continue
        print(f"▶ {name}: {cmd}")
        rc, out = sh(cmd, r)
        noop = rc in NOOP.get(name, NOOP["_"])
        results.append({"name": name, "code": rc, "noop": noop})
        if noop:
            print(f"  ⚠️  ไม่มีอะไรให้ตรวจ (exit {rc})")
        elif rc == 0:
            print("  ✅ ผ่าน")
        else:
            fails += 1
            print(f"  ❌ ไม่ผ่าน (exit {rc})")
            tail = "\n".join(out.splitlines()[-15:])
            if tail:
                print("  " + tail.replace("\n", "\n  "))
        if a.json:
            continue
    if a.dry_run:
        return 0
    print("\n" + ("✅ ตรวจผ่านทั้งหมด" if not fails else f"❌ ไม่ผ่าน {fails} คำสั่ง"))
    if a.json:
        print(json.dumps({"failed": fails, "results": results}, ensure_ascii=False))
    return 0 if not fails else 1


def cmd_review(a) -> int:
    r = root()
    if not (r / ".git").exists():
        print("⚠️  ไม่ใช่ git repo — ใช้ check แทน")
        return 0
    _, stat = sh("git diff --stat HEAD", r)
    _, untracked = sh("git ls-files --others --exclude-standard", r)
    _, diff = sh("git diff --no-color HEAD", r)
    files, added = [], []
    for line in stat.splitlines():
        m = re.match(r"\s*(.+?)\s+\|\s+(\d+)", line)
        if m:
            files.append({"file": m.group(1).strip(), "lines": int(m.group(2))})
    added += [ln[1:] for ln in diff.splitlines() if ln.startswith("+") and not ln.startswith("+++")]
    others = [u for u in untracked.splitlines()
              if u.strip() and not u.startswith((".onestep/", ".agents/")) and "/.agents/" not in u]
    for rel in others:
        fp = r / rel
        try:
            body = fp.read_text(encoding="utf-8", errors="ignore")
        except Exception:  # noqa: BLE001
            continue
        if fp.suffix.lower() in LANG:
            added += [ln for ln in body.splitlines() if ln.strip()]
            files.append({"file": rel, "lines": len(body.splitlines())})
    warn = []
    for pat, label in DEBUG:
        n = len([ln for ln in added if re.search(pat, ln)])
        if n:
            warn.append(f"พบ {label} {n} บรรทัด — เอาออกก่อนส่ง")
    for f in files:
        if f["lines"] > 400:
            warn.append(f"{f['file']} เปลี่ยน {f['lines']} บรรทัด — ใหญ่ผิดปกติ")
    if a.only:
        out_scope = [f["file"] for f in files if not any(f["file"].startswith(p) for p in a.only)]
        if out_scope:
            warn.append("นอกขอบเขต: " + ", ".join(out_scope))
    if len(files) > 12:
        warn.append(f"แตะ {len(files)} ไฟล์ — ตรวจว่าไม่ได้เกินขอบเขต")
    ok = not warn
    if a.json:
        print(json.dumps({"ok": ok, "files": files, "warnings": warn}, ensure_ascii=False))
    else:
        print("════ ตรวจก่อนส่ง ════")
        for f in files:
            print(f"  · {f['file']} ({f['lines']})")
        print(f"  รวม {len(files)} ไฟล์ · +{len(added)} บรรทัด")
        print("\n" + ("  ✅ ไม่พบปัญหา" if ok else "\n".join("  ⚠️  " + w for w in warn)))
    return 0 if ok else 1


# ───────────────────── done ─────────────────────
def _quiet(fn, *a, **k):
    """รันคำสั่งภายในโดยไม่ให้ผลลัพธ์หลุดออกมา"""
    old = sys.stdout
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
    try:
        return fn(*a, **k)
    finally:
        sys.stdout.close()
        sys.stdout = old


def cmd_done(a) -> int:
    r = root()
    chk = _quiet(cmd_check, argparse.Namespace(syntax_only=False, only="", dry_run=False, json=True))
    rev = _quiet(cmd_review, argparse.Namespace(only=[], json=True))
    _, patch = sh("git diff > /tmp/onestep.patch && wc -l < /tmp/onestep.patch", r)
    st = load_json(sdir(r) / "state.json", {})
    task = st.get("task") or read_task(r)
    rep = ["# รายงาน (onestep)", "", f"งาน: {task or '-'}", f"เวลา: {time.strftime('%Y-%m-%d %H:%M')}",
           "", f"- ตรวจ (check): {'ผ่าน' if chk == 0 else 'ไม่ผ่าน'}",
           f"- ตรวจ diff (review): {'ผ่าน' if rev == 0 else 'มีข้อควรแก้'}",
           f"- patch: /tmp/onestep.patch ({patch.strip() or '0'} บรรทัด)",
           "", "## อะไรยังไม่ได้ทำ", "- (agent เติมเอง)", ""]
    (sdir(r) / "REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    ok = chk == 0 and rev == 0
    if a.json:
        print(json.dumps({"ok": ok, "check": chk, "review": rev,
                          "report": f"{STATE_DIR}/REPORT.md", "patch": "/tmp/onestep.patch"},
                         ensure_ascii=False))
    else:
        print("\n════ สรุปงาน ════")
        print(f"  ตรวจ     : {'✅ ผ่าน' if chk == 0 else '❌ ไม่ผ่าน'}")
        print(f"  ตรวจ diff: {'✅ ผ่าน' if rev == 0 else '⚠️  มีข้อควรแก้'}")
        print(f"  patch    : /tmp/onestep.patch")
        print(f"  รายงาน   : {STATE_DIR}/REPORT.md")
        print("\n  ส่งงาน: แนบ /tmp/onestep.patch (ห้าม push)")
    return 0 if ok else 1


# ───────────────────── brief / memory ─────────────────────
def cmd_brief(a) -> int:
    r = root()
    info = detect(r)
    mem = load_json(sdir(r) / "memory.json", {"items": []})
    task = read_task(r)
    plan = (sdir(r) / "PLAN.md").exists()
    if a.json:
        print(json.dumps({"project": str(r), "task": task, "plan": plan,
                          "languages": info["languages"], "commands": [c for _, c in info["commands"]],
                          "memory": len(mem["items"])}, ensure_ascii=False))
        return 0
    print(f"## project: {r}")
    print(f"ภาษา: " + (", ".join(f"{k} ({v})" for k, v in sorted(info['languages'].items(), key=lambda kv: -kv[1])[:5]) or "-"))
    print(f"งาน: {task or '(ยังไม่มี)'}")
    print(f"แผน: {'มี' if plan else 'ยังไม่มี'} · คำสั่งตรวจ: {', '.join(c for _, c in info['commands']) or 'ไม่มี (ใช้ syntax check)'}")
    print(f"ความจำ: {len(mem['items'])} รายการ")
    return 0


def cmd_remember(a) -> int:
    r = root()
    text = " ".join(a.text or []).strip()
    if not text:
        return 2
    mem = load_json(sdir(r) / "memory.json", {"items": []})
    mem["items"].append({"id": len(mem["items"]) + 1, "tag": a.tag, "text": text,
                         "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    save_json(sdir(r) / "memory.json", mem)
    print(f"📝 จำแล้ว (#{len(mem['items'])})")
    return 0


def cmd_recall(a) -> int:
    r = root()
    mem = load_json(sdir(r) / "memory.json", {"items": []})
    q = " ".join(a.query or []).lower()
    hits = [i for i in mem["items"] if q in i["text"].lower() or q == i["tag"]]
    if a.json:
        print(json.dumps(hits, ensure_ascii=False))
    else:
        print("\n".join(f"#{i['id']} [{i['tag']}] {i['text']}" for i in hits) or "(ไม่พบ)")
    return 0


# ───────────────────── main ─────────────────────
def main() -> int:
    argv = sys.argv[1:]
    jf = "--json" in argv
    argv = [x for x in argv if x != "--json"]
    ap = argparse.ArgumentParser(prog="onestep.py")
    ap.add_argument("--json", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("task"); p.add_argument("text", nargs="*")
    p = sub.add_parser("plan"); p.add_argument("text", nargs="*")
    p = sub.add_parser("check")
    p.add_argument("--only", default="")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--syntax-only", action="store_true")
    p = sub.add_parser("review"); p.add_argument("--only", nargs="*", default=[])
    sub.add_parser("done")
    sub.add_parser("brief")
    p = sub.add_parser("remember"); p.add_argument("text", nargs="*")
    p.add_argument("--tag", default="fact")
    p = sub.add_parser("recall"); p.add_argument("query", nargs="*")

    a = ap.parse_args(argv)
    a.json = jf or a.json
    fn = {"task": cmd_task, "plan": cmd_plan, "check": cmd_check, "review": cmd_review,
          "done": cmd_done, "brief": cmd_brief, "remember": cmd_remember, "recall": cmd_recall}[a.cmd]
    return fn(a)


if __name__ == "__main__":
    sys.exit(main())
