#!/usr/bin/env python3
"""lesson-clip / clip.py — สมองของสกิลสร้างคลิปบทเรียน CODECRAFT

อ่าน/เขียนเฉพาะ .clips/ ในโปรเจกต์ที่เรียกใช้ ไม่แตะ repo อื่น ไม่ push
คำสั่ง:  lesson · plan · lint · record · brief · memory · pack · report
    python3 .agents/skills/lesson-clip/clip.py lesson --list
    python3 .agents/skills/lesson-clip/clip.py plan --lesson c-11
    python3 .agents/skills/lesson-clip/clip.py lint --lesson c-11 --strict
    python3 .agents/skills/lesson-clip/clip.py record --lesson c-11 --result fix --kind timing --issue "..." --fix "..."
    python3 .agents/skills/lesson-clip/clip.py brief
    python3 .agents/skills/lesson-clip/clip.py pack --lesson c-11
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent
DATA = SKILL / "data" / "lessons.json"
STATE = Path(os.environ.get("CLIP_DIR", ".clips"))
SITE = "https://bisque-garden-tau.vercel.app/#learn"

SCENES = ["intro", "concept", "compare", "algorithm", "example", "cases",
          "failcase", "mistakes", "quiz", "summary"]
KINDS = ["style", "timing", "content", "lang", "tech"]
THAI = re.compile(r"[\u0E00-\u0E7F]")


# ───────────────────── พื้นฐาน ─────────────────────
def root() -> Path:
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / ".git").exists():
            return p
    return here


def lessons() -> list[dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))["lessons"]


def find_lesson(key: str) -> dict | None:
    """รับ c-11 / c11 / 11 / id ก็ได้"""
    key = key.strip().lower()
    for L in lessons():
        cands = {f"{L['lang'].lower()}-{L['num']}", f"{L['lang'].lower()}{L['num']}",
                 str(L["num"]), L["id"].lower()}
        if key in cands:
            return L
    return None


def clip_dir(r: Path, L: dict) -> Path:
    d = r / STATE / f"{L['lang'].lower()}-{L['num']:02d}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def mem_path(r: Path) -> Path:
    return r / STATE / "memory.json"


def load_mem(r: Path) -> dict:
    try:
        return json.loads(mem_path(r).read_text(encoding="utf-8"))
    except Exception:
        return {"items": [], "next": 1}


def save_mem(r: Path, m: dict) -> None:
    STATE.mkdir(exist_ok=True) if not (r / STATE).exists() else None
    (r / STATE).mkdir(parents=True, exist_ok=True)
    mem_path(r).write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = ["# LESSONS-LEARNED — ข้อผิดพลาดที่เคยเจอ (ห้ามทำซ้ำ)", ""]
    for kind in KINDS:
        grp = [i for i in m["items"] if i["kind"] == kind]
        if not grp:
            continue
        rows.append(f"## {kind} ({len(grp)})")
        for i in grp[-30:]:
            mark = "closed" if i.get("closed") else "open"
            rows.append(f"- **#{i['id']}** [{mark}] {i['lesson']} · {i['issue']}"
                        + (f" → แก้: {i['fix']}" if i.get("fix") else ""))
        rows.append("")
    (r / STATE / "LESSONS-LEARNED.md").write_text("\n".join(rows), encoding="utf-8")


def open_gotchas(r: Path, lesson_key: str) -> list[dict]:
    return [i for i in load_mem(r)["items"]
            if not i.get("closed") and (i["lesson"] == lesson_key or i["lesson"] == "*")]


def say(s: str = "") -> None:
    print(s)


# ───────────────────── lesson ─────────────────────
def cmd_lesson(a) -> int:
    L = lessons()
    if a.json:
        say(json.dumps(L, ensure_ascii=False))
        return 0
    say(f"════ บทเรียน CODECRAFT ({len(L)} บท · เว็บรวม 30) ════")
    say(f"  อ้างอิง: {SITE}")
    say("")
    say("  #   id                     ภาษา     ชื่อ (EN)                     ไดรฟ์  วิดีโอ  สคริปต์")
    for x in L:
        flag = "?" if x.get("unverified") else ("y" if x.get("drive_folder") else "-")
        say(f"  {x['num']:>2}  {x['id']:<22} {x['lang']:<8} {x['title_en'][:28]:<29}"
            f" {flag:<6} {'y' if x.get('video') else '-':<6} {'y' if x.get('script_srt') or x.get('script_txt') else '-'}")
    say("")
    say("  ใช้: clip.py plan --lesson c-11   (หรือ 11 / c-11 / c-more-search)")
    say("  หมายเหตุ: ?=id ยังไม่ยืนยันจากโค้ดเว็บ · -=ไม่มีในไดรฟ์ตอนนี้")
    return 0


# ───────────────────── plan ─────────────────────
def cmd_plan(a) -> int:
    r = root()
    L = find_lesson(a.lesson)
    if not L:
        say(f"❌ ไม่พบบท '{a.lesson}' — ดูรายการด้วย: clip.py lesson --list")
        return 2
    d = clip_dir(r, L)
    gaps = []
    if not L.get("drive_folder"):
        gaps.append("ไม่พบโฟลเดอร์ไดรฟ์ของบทนี้ → ต้องให้ผู้ใช้ชี้โฟลเดอร์ก่อน")
    if not L.get("video"):
        gaps.append("ยังไม่มีวิดีโออ้างอิง → ต้องใช้วิดีโอบทข้างเคียงเป็นแม่แบบจังหวะ")
    if not (L.get("script_txt") or L.get("script_srt")):
        gaps.append("ไม่มีสคริปต์/SRT ของบทนี้ → เขียนสคริปต์ใหม่จากเนื้อหาเว็บ + วิดีโออ้างอิง")
    if L.get("unverified"):
        gaps.append("id บทนี้ยังไม่ยืนยันจากโค้ดเว็บ → ตรวจก่อนใช้")
    gotchas = open_gotchas(r, f"{L['lang'].lower()}-{L['num']:02d}")
    plan = [
        "# แผนสร้างคลิป", "",
        f"- บท: **{L['num']}. {L['title_en']}** (`{L['id']}` · {L['lang']})",
        f"- เว็บ: {SITE}", f"- โฟลเดอร์ไดรฟ์: `{L.get('drive_folder') or '-'}`",
        f"- วิดีโออ้างอิง: `{L.get('video') or '-'}`",
        f"- สคริปต์: `{L.get('script_txt') or '-'}` · SRT: `{L.get('script_srt') or '-'}`",
        "", "## ลำดับงาน (ตาม CLIP.md 9 ขั้น)",
        "1. preflight ✅/⚠️", "2. ดูวิดีโอ + สคริปต์อ้างอิง (STYLE.md §1–§4)",
        "3. เขียน script.py → build.py → srt/cues/narration/player",
        "4. render_frames.py (ถ้าต้องตัดต่อ)", "5. lint --strict",
        "6. ตรวจด้วยตา 3 จุด", "7. record (บังคับ)", "8. pack", "9. brief ก่อนบทถัดไป",
        "", "## ข้อจำกัดของบทนี้",
    ]
    plan += [f"- ⚠️ {g}" for g in gaps] or ["- ✅ วัตถุดิบครบ"]
    plan += ["", "## ข้อผิดพลาดที่เคยเจอ (ห้ามทำซ้ำ)"]
    plan += [f"- #{g['id']} [{g['kind']}] {g['issue']}" for g in gotchas] or ["- (ยังไม่มี)"]
    p = d / "PLAN.md"
    p.write_text("\n".join(plan) + "\n", encoding="utf-8")
    if a.json:
        say(json.dumps({"status": "ok", "lesson": L["id"], "dir": str(d.relative_to(r)),
                        "gaps": gaps, "gotchas": len(gotchas)}, ensure_ascii=False))
        return 0
    say(f"📋 แผน: {p.relative_to(r)}")
    say(f"   บท {L['num']} · {L['title_en']} · วัตถุดิบขาด {len(gaps)} อย่าง · gotcha {len(gotchas)}")
    for g in gaps:
        say(f"   ⚠️ {g}")
    return 0 if not gaps else 0


# ───────────────────── lint ─────────────────────
def load_cues(d: Path) -> tuple[list[dict], str]:
    p = d / "cues.json"
    if not p.exists():
        cands = sorted(d.glob("*.srt"))
        return [], (cands[0].stem if cands else "")
    cues = json.loads(p.read_text(encoding="utf-8"))
    return cues, p.stem


def cmd_lint(a) -> int:
    r = root()
    L = find_lesson(a.lesson)
    if not L:
        say(f"❌ ไม่พบบท '{a.lesson}'")
        return 2
    d = clip_dir(r, L)
    cues, _ = load_cues(d)
    rows: list[tuple[str, str, str]] = []       # (ชื่อด่าน, ok|warn|fail, ข้อความ)
    if not cues:
        rows.append(("1 cue/time", "fail", f"ไม่พบ cues.json ใน {d.relative_to(r)} — รัน build.py ก่อน"))
        return finish_lint(r, d, L, rows, a)

    cues = sorted(cues, key=lambda c: c["start"])
    bad_time = [i + 1 for i, c in enumerate(cues) if not (0 <= c["start"] < c["end"])]
    over = [i + 1 for i in range(1, len(cues)) if cues[i]["start"] < cues[i - 1]["end"] - 0.001]
    rows.append(("1 cue/time", "fail" if (bad_time or over) else "ok",
                 f"{len(cues)} cue · {cues[0]['start']:.1f}–{cues[-1]['end']:.1f} วิ"
                 + (f" · ผิด: {bad_time + over}" if bad_time or over else "")))

    total = cues[-1]["end"] - cues[0]["start"]
    rows.append(("2 total length", "ok" if 240 <= total <= 300 else "warn",
                 f"{total:.1f} วิ (เป้า 240–300)"))

    lens = [c["end"] - c["start"] for c in cues]
    long_c = [i + 1 for i, x in enumerate(lens) if not 3.0 <= x <= 9.0]
    avg = sum(lens) / len(lens)
    rows.append(("3 cue length", "warn" if long_c or not 5.5 <= avg <= 8.0 else "ok",
                 f"เฉลี่ย {avg:.1f} วิ · สูงสุด {max(lens):.1f} · นอกช่วง 3–9: {long_c or '-'}"))

    gaps = [round(cues[i]["start"] - cues[i - 1]["end"], 2) for i in range(1, len(cues))]
    big = [i + 1 for i, g in enumerate(gaps) if g > 1.0]
    rows.append(("4 gaps", "warn" if big else "ok",
                 f"สูงสุด {max(gaps):.2f} วิ" + (f" · ใหญ่เกินที่ cue {big}" if big else "")))

    words = [len(c["text"].split()) for c in cues]
    wavg = sum(words) / len(words)
    rows.append(("5 words/cue", "ok" if 8 <= wavg <= 24 and max(words) <= 30 else "warn",
                 f"เฉลี่ย {wavg:.1f} คำ · สูงสุด {max(words)}"))

    thai = [i + 1 for i, c in enumerate(cues) if THAI.search(c["text"])]
    rows.append(("6 language", "fail" if thai else "ok",
                 "ไม่มีอักษรไทย" if not thai else f"พบอักษรไทยใน cue {thai}"))

    have = {c.get("scene") for c in cues if c.get("scene")}
    missing = [s for s in SCENES if s not in have]
    rows.append(("7 scenes", "warn" if missing else "ok",
                 f"ครบ {len(SCENES)}/10" if not missing else f"ขาด: {missing}"))

    g = open_gotchas(r, f"{L['lang'].lower()}-{L['num']:02d}")
    rows.append(("8 error memory", "warn" if g else "ok",
                 f"gotcha ค้าง {len(g)}: " + ", ".join(f"#{x['id']} {x['kind']}" for x in g) if g else "ไม่มี"))
    return finish_lint(r, d, L, rows, a)


def finish_lint(r: Path, d: Path, L: dict, rows, a) -> int:
    n_ok = sum(1 for _, s, _ in rows if s == "ok")
    n_warn = sum(1 for _, s, _ in rows if s == "warn")
    n_fail = sum(1 for _, s, _ in rows if s == "fail")
    ok = n_fail == 0 and (n_warn == 0 or not a.strict)
    icon = {"ok": "✅", "warn": "⚠️", "fail": "❌"}
    lines = [f"════ lint {L['lang'].lower()}-{L['num']:02d} ════"]
    lines += [f"  {name:<16} {icon[s]} {msg}" for name, s, msg in rows]
    verdict = ("✅ ผ่าน" if ok else "❌ ไม่ผ่าน") + f" — {n_ok} ผ่าน · {n_warn} เตือน · {n_fail} ผิด"
    lines += ["", "  " + verdict]
    txt = "\n".join(lines)
    (d / "LINT.md").write_text(txt + "\n", encoding="utf-8")
    if a.json:
        say(json.dumps({"ok": ok, "pass": n_ok, "warn": n_warn, "fail": n_fail,
                        "rows": [{"check": n, "state": s, "msg": m} for n, s, m in rows]},
                       ensure_ascii=False))
    else:
        say(txt)
    return 0 if ok else 1


# ───────────────────── record / brief / memory ─────────────────────
def cmd_record(a) -> int:
    r = root()
    L = find_lesson(a.lesson)
    if not L:
        say(f"❌ ไม่พบบท '{a.lesson}'")
        return 2
    if a.result != "ok" and not a.issue:
        say("❌ ต้องระบุ --issue \"อาการที่เจอ\" เมื่อผลไม่ใช่ ok")
        return 2
    if a.result != "ok" and not a.fix:
        say("❌ ต้องระบุ --fix \"แก้อะไรไป\" (สกิลนี้บังคับเรียนรู้ ไม่ปล่อยผ่าน)")
        return 2
    m = load_mem(r)
    item = {"id": m.get("next", len(m["items"]) + 1), "lesson": f"{L['lang'].lower()}-{L['num']:02d}",
            "lesson_title": L["title_en"], "result": a.result, "kind": a.kind or "style",
            "issue": (a.issue or "").strip(), "fix": (a.fix or "").strip(),
            "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "closed": False}
    m["items"].append(item)
    m["next"] = item["id"] + 1
    save_mem(r, m)
    if a.json:
        say(json.dumps(item, ensure_ascii=False))
    else:
        say(f"📝 บันทึก #{item['id']} [{item['kind']}] {item['result']} · {item['lesson']}")
        say(f"   ครั้งถัดไปจะเตือนก่อนสร้าง: {item['issue'][:80]}")
    return 0


def cmd_brief(a) -> int:
    r = root()
    m = load_mem(r)
    g = [i for i in m["items"] if not i.get("closed")]
    done = {i["lesson"] for i in m["items"] if i["result"] == "ok"}
    if a.json:
        say(json.dumps({"open": g, "done_lessons": sorted(done), "total": len(m["items"])},
                       ensure_ascii=False))
        return 0
    say("════ lesson-clip · brief ════")
    say(f"  บันทึกทั้งหมด: {len(m['items'])} · ค้าง {len(g)} · บทที่เคยทำเสร็จ: {len(done)}")
    if done:
        say("  ทำเสร็จแล้ว: " + ", ".join(sorted(done)))
    say("")
    if g:
        say("  ⚠️ ต้องทำตามก่อนสร้างคลิปใหม่ (ห้ามทำผิดซ้ำ):")
        for i in g[-12:]:
            say(f"    #{i['id']} [{i['kind']}] {i['lesson']}: {i['issue'][:70]}")
            if i.get("fix"):
                say(f"        → {i['fix'][:70]}")
    else:
        say("  ✅ ยังไม่มีข้อผิดพลาดค้าง — สร้างได้เต็มที่")
    (r / STATE).mkdir(parents=True, exist_ok=True)
    say("")
    say("  เริ่ม: clip.py plan --lesson c-11 → build → lint --strict → record → pack")
    return 0


def cmd_memory(a) -> int:
    r = root()
    m = load_mem(r)
    cnt: dict[str, int] = {}
    for i in m["items"]:
        cnt[i["kind"]] = cnt.get(i["kind"], 0) + 1
    if a.json:
        say(json.dumps({"total": len(m["items"]), "by_kind": cnt}, ensure_ascii=False))
        return 0
    say(f"ความจำ: {len(m['items'])} รายการ @ {(r / STATE).relative_to(r)}")
    say("  " + (", ".join(f"{k} {v}" for k, v in sorted(cnt.items())) or "-"))
    f = r / STATE / "LESSONS-LEARNED.md"
    say(f"  ไฟล์อ่านง่าย: {f.relative_to(r) if f.exists() else '(ยังไม่มี — จะเกิดหลัง record ครั้งแรก)'}")
    return 0


def cmd_pack(a) -> int:
    r = root()
    L = find_lesson(a.lesson)
    if not L:
        say(f"❌ ไม่พบบท '{a.lesson}'")
        return 2
    d = clip_dir(r, L)
    want = [p for p in d.iterdir() if p.is_file() and p.suffix in
            {".html", ".srt", ".md", ".json", ".py"} and p.name != "PLAN.md"]
    if not want:
        say("❌ ยังไม่มีไฟล์ให้แพ็ก — รัน build.py + lint ก่อน")
        return 1
    out = d / f"CLIP-{L['lang'].lower()}-{L['num']:02d}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in want:
            z.write(p, p.name)
    kb = out.stat().st_size / 1024
    if a.json:
        say(json.dumps({"status": "ok", "zip": str(out.relative_to(r)), "files": len(want),
                        "kb": round(kb, 1), "upload": "ต้องอัปโหลดเอง (ไม่ทับของเดิม)"},
                       ensure_ascii=False))
        return 0
    say(f"📦 {out.relative_to(r)} ({kb:.1f} KB · {len(want)} ไฟล์)")
    say("   อัปโหลดขึ้นไดรฟ์: โฟลเดอร์บทของบทนี้ → สร้างไฟล์ใหม่ (ห้ามทับวิดีโอเดิม)")
    say(f"   โฟลเดอร์ไดรฟ์: {L.get('drive_folder') or '(ยังไม่ระบุ)'}")
    return 0


def cmd_report(a) -> int:
    r = root()
    m = load_mem(r)
    d = r / STATE
    d.mkdir(parents=True, exist_ok=True)
    open_ = [i for i in m["items"] if not i.get("closed")]
    rows = ["# LESSON-CLIP REPORT", "", f"เวลา: {time.strftime('%Y-%m-%d %H:%M')}",
            f"เว็บอ้างอิง: {SITE}", f"บทเรียนใน data: {len(lessons())}",
            f"บันทึกความผิดพลาด: {len(m['items'])} (ค้าง {len(open_)})", "", "## ค้างอยู่"]
    rows += [f"- #{i['id']} [{i['kind']}] {i['lesson']}: {i['issue']}" for i in open_] or ["- ไม่มี"]
    (d / "REPORT.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    if a.json:
        say(json.dumps({"ok": True, "report": str((d / "REPORT.md").relative_to(r))}, ensure_ascii=False))
    else:
        say(f"🧾 {(d / 'REPORT.md').relative_to(r)}")
    return 0


# ───────────────────── main ─────────────────────
def main() -> int:
    argv = sys.argv[1:]
    jf, sf = "--json" in argv, "--strict" in argv
    argv = [x for x in argv if x not in ("--json", "--strict")]
    ap = argparse.ArgumentParser(prog="clip.py", description="lesson-clip — สร้างคลิปบทเรียน CODECRAFT")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("lesson", help="รายการ 30 บท + วัตถุดิบในไดรฟ์")
    p.add_argument("--list", action="store_true")
    for name, helptext in (("plan", "แผนสร้างคลิปของบทนั้น"), ("lint", "ตรวจ 8 ด่าน"),
                           ("pack", "แพ็กไฟล์ส่งมอบ"), ("record", "บันทึกผล/ข้อผิดพลาด")):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("--lesson", required=True, help="เช่น c-11 / 11 / c-more-search")
        if name == "record":
            p.add_argument("--result", required=True, choices=["ok", "fix", "fail"])
            p.add_argument("--kind", default="style", choices=KINDS)
            p.add_argument("--issue", default="")
            p.add_argument("--fix", default="")
    sub.add_parser("brief", help="สรุปข้อผิดพลาดค้าง + บทที่ทำแล้ว (รันก่อนเริ่มทุกครั้ง)")
    sub.add_parser("memory", help="สรุปความจำตามชนิด")
    sub.add_parser("report", help="เขียน .clips/REPORT.md")
    a = ap.parse_args(argv)
    a.json = jf
    a.strict = sf
    fn = {"lesson": cmd_lesson, "plan": cmd_plan, "lint": cmd_lint, "record": cmd_record,
          "brief": cmd_brief, "memory": cmd_memory, "pack": cmd_pack, "report": cmd_report}[a.cmd]
    return fn(a)


if __name__ == "__main__":
    sys.exit(main())
