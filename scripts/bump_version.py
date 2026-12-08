#!/usr/bin/env python3
"""ออกเวอร์ชันใหม่ของ CODECRAFT (site ใน codecraft/) ทีละคำสั่ง

แทนขั้นตอนที่ต้องทำมือ 5-6 อย่าง (ซึ่งพลาดง่ายมากใน repo นี้):

1. เปลี่ยน cache name `CURRENT` ใน sw.js + ดัน cache เก่าเข้า `OLD`
2. อัปเดตเลขเวอร์ชันที่ service worker ตอบกลับ (`postMessage('...')`)
3. คัดลอกสคริปต์ออฟไลน์เป็นไฟล์เวอร์ชันใหม่ แล้วชี้ `OFFLINE_CACHE`
   และชื่อ manifest ให้ตรง
4. สร้าง `offline-manifest-<slug>.json` ใหม่ (เพิ่ม asset ที่ index.html
   อ้างถึงแต่ยังไม่อยู่ใน manifest ให้อัตโนมัติ)
5. สลับ `<script>` ใน index.html ไปยังไฟล์ออฟไลน์เวอร์ชันใหม่

ตัวอย่าง
    python3 scripts/bump_version.py                 # dry-run: บอกว่าจะทำอะไร
    python3 scripts/bump_version.py --slug main-nav-v124 --apply
    python3 scripts/bump_version.py --check         # ตรวจว่าไฟล์อ้างกันครบ

ไม่มีการลบ manifest เก่า — ต้องเก็บไว้เพราะ sw.js/tests อ้างถึง
(ดู codecraft/docs/FILE-INVENTORY.md)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def gather_assets(site: Path) -> set[str]:
    """asset ทั้งหมดที่ index.html อ้างถึง (ตัด ?query ออก)"""
    html = read(site / "index.html")
    refs = set()
    for m in re.finditer(r'(?:src|href)="(assets/[^"?#]+)', html):
        refs.add(m.group(1))
    return refs


def current_version(site: Path) -> tuple[str, int]:
    sw = read(site / "sw.js")
    m = re.search(r"const CURRENT='([^']+)'", sw)
    if not m:
        raise SystemExit("อ่าน CURRENT จาก sw.js ไม่ได้")
    current = m.group(1)
    n = re.search(r"v(\d+)$", current)
    return current, int(n.group(1)) if n else 0


def motion_script(site: Path) -> tuple[Path, int]:
    """ไฟล์ cc-motion-offline-vNNN.js ที่เวอร์ชันสูงสุด"""
    best, num = None, -1
    for p in (site / "assets" / "packed-main-v1").glob("cc-motion-offline-v*.js"):
        m = re.search(r"-v(\d+)\.js$", p.name)
        if m and int(m.group(1)) > num:
            best, num = p, int(m.group(1))
    if not best:
        raise SystemExit("ไม่พบ cc-motion-offline-v*.js")
    return best, num


def plan(root: Path, slug: str | None) -> dict:
    site = root / "codecraft"
    current, ver = current_version(site)
    new_ver = ver + 1
    if not slug:
        slug = f"main-v{new_ver}"
    if not re.search(r"v\d+$", slug):
        slug = f"{slug}-v{new_ver}"
        print(f"• slug ไม่ลงท้ายด้วย vN → ใช้ '{slug}'")
    if slug == current.removeprefix("codecraft-offline-"):
        raise SystemExit(f"slug ซ้ำกับเวอร์ชันปัจจุบัน ({slug})")

    old_manifest = site / f"offline-manifest-{current.removeprefix('codecraft-offline-')}.json"
    new_manifest = site / f"offline-manifest-{slug}.json"
    if new_manifest.exists():
        raise SystemExit(f"มีไฟล์อยู่แล้ว: {new_manifest.name}")

    motion, _ = motion_script(site)
    new_motion = motion.parent / f"cc-motion-offline-v{new_ver}.js"

    return {
        "site": site,
        "current": current,
        "new_cache": "codecraft-offline-" + slug,
        "slug": slug,
        "old_manifest": old_manifest,
        "new_manifest": new_manifest,
        "motion": motion,
        "new_motion": new_motion,
        "new_ver": new_ver,
    }


def apply(p: dict, do_write: bool) -> bool:
    site: Path = p["site"]
    current, new_cache, slug = p["current"], p["new_cache"], p["slug"]
    problems = []

    # --- 1-2. sw.js
    sw_text = read(site / "sw.js")
    sw_new = sw_text.replace(f"const CURRENT='{current}'", f"const CURRENT='{new_cache}'", 1)
    sw_new = sw_new.replace("OLD=[", f"OLD=['{current}',", 1)
    sw_new = re.sub(r"postMessage\('[^']*'\)", f"postMessage('{slug}')", sw_new)
    if sw_new == sw_text:
        problems.append("sw.js ไม่ถูกแก้ (ตรวจรูปแบบ CURRENT/OLD)")
    if (sw_new.count(f"'{current}'")) != 1:
        problems.append("sw.js มี cache เก่าซ้ำ/ผิดจำนวน")

    # --- 3. สคริปต์ออฟไลน์เวอร์ชันใหม่
    motion_text = read(p["motion"])
    m_new = motion_text.replace(f'OFFLINE_CACHE="{current}"', f'OFFLINE_CACHE="{new_cache}"')
    m_new = re.sub(
        r"offline-manifest-[\w.\-]*\.json", p["new_manifest"].name, m_new
    )
    if "offline-manifest-" not in m_new:
        problems.append("สคริปต์ออฟไลน์ไม่มีการอ้าง manifest")

    # --- 4. manifest ใหม่ (คัดลอกของเดิม + เติม asset ที่ขาด)
    try:
        data = json.loads(read(p["old_manifest"]))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"อ่าน manifest เดิมไม่ได้ ({p['old_manifest'].name}): {exc}")
    core = list(dict.fromkeys(data.get("core", [])))
    present = set(core)
    added = sorted(a for a in gather_assets(site) if a not in present)
    core.extend(added)

    # --- 5. index.html สลับสคริปต์
    html_old = read(site / "index.html")
    rel_old = f"assets/packed-main-v1/{p['motion'].name}"
    rel_new = f"assets/packed-main-v1/{p['new_motion'].name}"
    html_new = html_old.replace(rel_old, rel_new)
    if rel_old in html_old and html_new == html_old:
        problems.append("index.html ไม่ถูกแก้")
    # สคริปต์ออฟไลน์ตัวใหม่เองก็ต้องอยู่ใน manifest ด้วย
    if rel_new not in core:
        core.insert(0, rel_new)
    data["core"] = core

    print(f"• cache  : {current} → {new_cache}")
    print(f"• sw.js  : OLD += {current}; เวอร์ชันตอบกลับ = {slug}")
    print(f"• สคริปต์ : {p['new_motion'].name} (จาก {p['motion'].name})")
    print(f"• manifest: {p['new_manifest'].name} (core {len(core)} ไฟล์, +{len(added)} ใหม่)")
    for a in added[:15]:
        print(f"    + {a}")
    if len(added) > 15:
        print(f"    ... และอีก {len(added) - 15}")
    print(f"• index   : {rel_old} → {rel_new}")

    if problems:
        print("\n⚠ ตรวจพบปัญหา:")
        for x in problems:
            print(f"  - {x}")
        return False

    if not do_write:
        print("\n(dry-run) ใส่ --apply เพื่อเขียนไฟล์จริง")
        return True

    (site / "sw.js").write_text(sw_new, encoding="utf-8")
    p["new_motion"].write_text(m_new, encoding="utf-8")
    (site / "index.html").write_text(html_new, encoding="utf-8")
    p["new_manifest"].write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"\n✅ เขียนไฟล์แล้ว — อย่าลบ {p['old_manifest'].name} หรือ "
          f"{p['motion'].name} (ยังถูกอ้างถึงอยู่)")
    return True


def check(root: Path) -> int:
    site = root / "codecraft"
    bad = 0
    current, _ = current_version(site)
    manifest = site / f"offline-manifest-{current.removeprefix('codecraft-offline-')}.json"
    if not manifest.exists():
        print(f"✗ manifest ของ CURRENT ไม่มีอยู่: {manifest.name}")
        bad += 1
    else:
        data = json.loads(read(manifest))
        refs = gather_assets(site)
        missing = sorted(refs - set(data.get("core", [])))
        if missing:
            print(f"✗ manifest ขาด asset ที่ index.html อ้างถึง {len(missing)} ไฟล์")
            for m in missing[:20]:
                print(f"    {m}")
            bad += 1
        else:
            print(f"✓ manifest {manifest.name} ครอบ asset ของ index.html ครบ")

    motion, _ = motion_script(site)
    text = read(motion)
    m = re.search(r'OFFLINE_CACHE="([^"]+)"', text)
    if not m or m.group(1) != current:
        print(f"✗ {motion.name} OFFLINE_CACHE ไม่ตรงกับ sw.js CURRENT ({current})")
        bad += 1
    else:
        print(f"✓ {motion.name} ใช้ cache เดียวกับ sw.js")
    if motion.name not in read(site / "index.html"):
        print(f"✗ index.html ไม่ได้โหลด {motion.name}")
        bad += 1
    else:
        print(f"✓ index.html โหลด {motion.name}")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="ออกเวอร์ชันใหม่ของ CODECRAFT")
    ap.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    ap.add_argument("--slug", help="เช่น main-nav-v124 (ถ้าไม่ใส่จะใช้ main-vN)")
    ap.add_argument("--apply", action="store_true", help="เขียนไฟล์จริง")
    ap.add_argument("--check", action="store_true", help="ตรวจความสอดคล้องของเวอร์ชันปัจจุบัน")
    args = ap.parse_args()

    if args.check:
        return check(args.root)
    return 0 if apply(plan(args.root, args.slug), args.apply) else 1


if __name__ == "__main__":
    raise SystemExit(main())
