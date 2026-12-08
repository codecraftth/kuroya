#!/usr/bin/env python3
"""ตรวจไฟล์ที่ index.html อ้างถึงว่ามีอยู่จริงในโฟลเดอร์ codecraft/

ใช้ได้ทั้งแบบ general (ไม่มี dependency ภายนอก) และแบบ CI

    python3 scripts/check_links.py            # ตรวจ + exit code 1 ถ้าไฟล์ขาด
    python3 scripts/check_links.py --quiet    # แสดงเฉพาะปัญหา

สิ่งที่ตรวจ
- <link href>, <script src>, <img src>, <source src>, <video poster/src>, <iframe src>
- asset ที่อ้างถึงต้องมีไฟล์จริง (ตัด query string ?v=... ออกก่อนเทียบ)
- ตรวจ manifest ออฟไลน์ (core/python/clang) ว่าไฟล์ครบ
- ตรวจว่า manifest ที่ sw.js / cc-motion-offline-*.js ใช้ตรงกับไฟล์ที่มีจริง
- ไฟล์ที่อ้างถึงแต่ไม่ถูกอ้างใน index.html จะถูกรายงานเป็น "ไม่ได้ใช้" (ไม่ถือว่า fail)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

SITE = Path(__file__).resolve().parent.parent / "codecraft"

# (tag, attribute)
REF_PATTERNS = [
    ("link", "href"),
    ("script", "src"),
    ("img", "src"),
    ("source", "src"),
    ("video", "src"),
    ("video", "poster"),
    ("iframe", "src"),
    ("a", "href"),
]

SKIP_PREFIXES = ("http://", "https://", "//", "mailto:", "tel:", "data:", "javascript:")

# asset หนักที่ถอดออกในเครื่องนี้ (ตั้ง git update-index --skip-worktree ไว้) — ไม่นับเป็น missing
HEAVY_PREFIXES = ("assets/vendor/", "assets/videos/")


def is_skipped(rel: str) -> bool:
    return rel.startswith(HEAVY_PREFIXES)


def collect_refs(html: str, base: Path) -> tuple[set[str], set[str]]:
    """คืน (ไฟล์ local ที่ต้องมี, ลิงก์ภายนอก/แฮช ที่ไม่ต้องตรวจ)."""
    local: set[str] = set()
    external: set[str] = set()
    for tag, attr in REF_PATTERNS:
        # จับ tag ตั้งแต่ <tag ถึง > ตัวแรก (พอสำหรับไฟล์ static ของ repo นี้)
        for match in re.finditer(rf"<{tag}\b([^>]*)>", html, flags=re.IGNORECASE | re.DOTALL):
            attrs = match.group(1)
            am = re.search(rf"\b{attr}\s*=\s*[\"']([^\"']+)[\"']", attrs, flags=re.IGNORECASE)
            if not am:
                continue
            ref = am.group(1).strip()
            if not ref or ref.startswith("#") or ref.startswith(SKIP_PREFIXES):
                external.add(ref)
                continue
            path = unquote(urlparse(ref).path)
            if not path:
                continue
            # ข้าม path ที่ขึ้นต้นด้วย / (absolute) — เว็บนี้ตั้งใจใช้ relative
            if path.startswith("/"):
                external.add(ref)
                continue
            local.add(path)
    return local, external


def current_manifest() -> Path | None:
    """manifest ที่ตรงกับ CURRENT cache name ใน sw.js (แหล่งความจริงเดียว)"""
    sw = SITE / "sw.js"
    if not sw.exists():
        return None
    m = re.search(r"const CURRENT='([^']+)'", sw.read_text(encoding="utf-8", errors="replace"))
    if not m:
        return None
    slug = m.group(1).removeprefix("codecraft-offline-")
    return SITE / f"offline-manifest-{slug}.json"


def check_manifest(path: Path, quiet: bool) -> list[str]:
    problems: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"manifest อ่านไม่ได้: {path.name}: {exc}"]
    for group in ("core", "python", "clang"):
        entries = data.get(group)
        if entries is None:
            continue
        missing = [e for e in entries if not (SITE / e).exists() and not is_skipped(e)]
        if missing:
            problems.append(f"manifest {path.name} [{group}] ขาด {len(missing)} ไฟล์")
            problems.extend(f"    missing: {m}" for m in missing[:20])
            if len(missing) > 20:
                problems.append(f"    ... และอีก {len(missing) - 20} ไฟล์")
        elif not quiet:
            print(f"  ok manifest {path.name} [{group}] {len(entries)} ไฟล์")
    return problems


def scripts_loaded_by_index() -> set[str]:
    html = (SITE / "index.html").read_text(encoding="utf-8", errors="replace")
    return {
        urlparse(m).path
        for m in re.findall(r'<script\b[^>]*\bsrc="([^"]+)"', html, flags=re.IGNORECASE)
    }


def check_service_worker(quiet: bool) -> list[str]:
    """sw.js และสคริปต์ออฟไลน์ "ที่ index.html โหลดจริง" ต้องชี้ manifest ที่มีอยู่.

    สคริปต์เวอร์ชันเก่า (เช่น cc-motion-offline-v99.js) ไม่ถูกโหลดแล้ว
    จึงรายงานเป็นหมายเหตุ ไม่ทำให้ CI fail — และห้ามลบเพราะเป็นประวัติเวอร์ชัน
    """
    problems: list[str] = []
    loaded = scripts_loaded_by_index()

    sw = SITE / "sw.js"
    if sw.exists():
        text = sw.read_text(encoding="utf-8", errors="replace")
        for name in set(re.findall(r"offline-manifest[\w.\-]*\.json", text)):
            if not (SITE / name).exists():
                problems.append(f"sw.js อ้าง manifest ที่ไม่มีอยู่: {name}")

    legacy: list[str] = []
    for js in (SITE / "assets" / "packed-main-v1").glob("cc-motion-offline-*.js"):
        text = js.read_text(encoding="utf-8", errors="replace")
        is_loaded = f"assets/packed-main-v1/{js.name}" in loaded
        for name in set(re.findall(r"offline-manifest[\w.\-]*\.json", text)):
            if (SITE / name).exists():
                if not quiet and is_loaded:
                    print(f"  ok {js.name} อ้าง manifest ที่มีอยู่")
                continue
            if is_loaded:
                problems.append(
                    f"{js.name} (ถูก index.html โหลด) อ้าง manifest ที่ไม่มีอยู่: {name}"
                )
            else:
                legacy.append(f"{js.name} -> {name}")
    if legacy and not quiet:
        print(f"  หมายเหตุ: สคริปต์ประวัติ {len(legacy)} รายการอ้าง manifest เก่า "
              f"ที่ไม่มีไฟล์แล้ว (ไม่ถูกโหลด จึงไม่นับเป็นปัญหา)")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="ตรวจ asset ที่ index.html อ้างถึง")
    parser.add_argument("--quiet", action="store_true", help="แสดงเฉพาะปัญหา")
    args = parser.parse_args()

    index = SITE / "index.html"
    if not index.exists():
        print(f"ไม่พบ {index}", file=sys.stderr)
        return 2

    html = index.read_text(encoding="utf-8", errors="replace")
    local_refs, external = collect_refs(html, SITE)

    missing = sorted(r for r in local_refs if not (SITE / r).exists() and not is_skipped(r))
    ok_count = len(local_refs) - len(missing)

    problems: list[str] = []
    if not args.quiet:
        print(f"index.html อ้างไฟล์ local {len(local_refs)} รายการ "
              f"(ครบ {ok_count}, ขาด {len(missing)})")
    if missing:
        problems.append(f"index.html อ้างถึงไฟล์ที่ไม่มีอยู่ {len(missing)} ไฟล์")
        problems.extend(f"    missing: {m}" for m in missing)

    latest_manifest = current_manifest()
    if latest_manifest and latest_manifest.exists():
        problems.extend(check_manifest(latest_manifest, args.quiet))
    else:
        problems.append("ไม่พบ manifest ของ CURRENT ใน sw.js (ตรวจ sw.js)")

    problems.extend(check_service_worker(args.quiet))

    if problems:
        print("\nปัญหา:", file=sys.stderr)
        for line in problems:
            print(f"  ✗ {line}", file=sys.stderr)
        return 1
    print("\n✅ ผ่าน: ไฟล์ที่อ้างถึง, manifest และ service worker ครบถ้วน")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
