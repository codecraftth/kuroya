#!/usr/bin/env python3
"""render_frames.py — วาดเฟรมของคลิป (PNG/SVG) แบบไม่ต้องพึ่ง ffmpeg

ใช้เมื่อต้องการไฟล์ภาพจริงทีละเฟรม (เช่นเอาไปประกอบใน CapCut/Premiere)
    python3 render_frames.py --fps 2 --out frames      # 2 เฟรม/วินาที → 540 เฟรม
    python3 render_frames.py --fps 2 --out frames --svg # ได้ .svg (เบามาก)

หมายเหตุ: ตัวเล่นจริงคือ player.html (อนิเมชันลื่น 60fps ดูได้ทันที)
ไฟล์นี้ไว้ทำ "สตอรีบอร์ด/เฟรมนิ่ง" สำหรับตัดต่อ
"""
import argparse
import json
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent
CUES = json.loads((BASE / "cues.json").read_text(encoding="utf-8"))
TOTAL = CUES[-1]["end"]

CODE = """#include <stdio.h>

int main(void) {
    int a[4] = {12, 25, 18, 30};
    int n = 4;
    int target = 18;
    int found = -1;

    for (int i = 0; i < n; i++) {
        if (a[i] == target) {
            found = i;
            break;
        }
    }

    if (found != -1)
        printf("Found at %d\\n", found);
    else
        printf("Not found\\n");
    return 0;
}""".splitlines()

SCENES = [
    ("Lesson 11 - Searching data in an array", (0, 0), 0, 3),
    ("Linear search in one picture", (0, 0), 4, 7),
    ("The algorithm in 4 steps", (0, 4), 8, 11),
    ("Live example - target = 18", (4, 13), 12, 17),
    ("Three cases that matter", (9, 11), 18, 21),
    ("Target 99 - not in the array", (4, 13), 22, 24),
    ("Common mistakes", (0, 13), 25, 28),
    ("Quick quiz", (0, 0), 29, 31),
    ("Summary", (0, 0), 32, 37),
]


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def scene_at(t: float):
    for i, (title, hl, c0, c1) in enumerate(SCENES):
        if CUES[c0]["start"] <= t < CUES[c1]["end"]:
            return i, title, hl
    return len(SCENES) - 1, SCENES[-1][0], SCENES[-1][1]


def cue_at(t: float) -> str:
    for c in CUES:
        if c["start"] <= t < c["end"]:
            return c["text"]
    return ""


def wrap(text: str, width: int = 62) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def frame_svg(t: float) -> str:
    si, title, (hf, ht) = scene_at(t)
    t_phase = t % 4.6 / 4.6
    bob = -7 * math.sin(t_phase * math.pi)          # หายใจขึ้นลง
    arm = 8 * math.sin(t * 1.9)
    blink = (t % 5.4) > 5.2
    mouth_open = 0.35 + 0.65 * abs(math.sin(t * 11))
    cues = wrap(cue_at(t))
    lines = []
    for i, src in enumerate(CODE):
        on = hf <= i <= ht
        colour = "#ffffff" if on else "#b9c8ea"
        bg = ('<rect x="560" y="%d" width="560" height="21" rx="6" fill="url(#hl)"/>' % (150 + i * 21)) if on else ""
        lines.append(f'{bg}<text x="596" y="{166 + i*21}" font-family="monospace" font-size="13" fill="#43537a">{i+1:02d}</text>'
                     f'<text x="628" y="{166 + i*21}" font-family="monospace" font-size="13" fill="{colour}">{esc(src) or " "}</text>')
    caps = "".join(
        f'<text x="640" y="{690 + k*30}" text-anchor="middle" font-family="Inter,sans-serif" '
        f'font-size="24" font-weight="600" fill="#eaf0ff">{esc(c)}</text>' for k, c in enumerate(cues))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#16224a"/><stop offset="55%" stop-color="#070b18"/></linearGradient>
  <linearGradient id="hl" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#38e8ff" stop-opacity=".22"/><stop offset="1" stop-color="#8b7dff" stop-opacity=".10"/></linearGradient>
  <linearGradient id="body" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2a3f76"/><stop offset="1" stop-color="#16233f"/></linearGradient>
</defs>
<rect width="1280" height="720" fill="url(#bg)"/>
<text x="42" y="46" font-family="Inter,sans-serif" font-size="13" font-weight="800" letter-spacing="3" fill="#8ea0c8">CODECRAFT <tspan fill="#38e8ff">/ C</tspan> · LESSON 11</text>
<text x="1238" y="46" text-anchor="end" font-family="Inter,sans-serif" font-size="12" fill="#ffc857">{esc(title)}</text>
<!-- character -->
<circle cx="300" cy="380" r="200" fill="#38e8ff" opacity=".06"/>
<g transform="translate(0,{bob:.1f})">
  <ellipse cx="300" cy="600" rx="96" ry="12" fill="#050a16" opacity=".6"/>
  <rect x="262" y="360" width="30" height="96" rx="15" fill="#22335c" transform="rotate({arm:.1f} 277 366)"/>
  <rect x="408" y="360" width="30" height="96" rx="15" fill="#22335c" transform="rotate({-arm:.1f} 423 366)"/>
  <rect x="240" y="366" width="120" height="150" rx="34" fill="url(#body)"/>
  <rect x="276" y="392" width="48" height="30" rx="10" fill="#0d1730" stroke="#38e8ff" stroke-width="2"/>
  <text x="300" y="414" font-family="monospace" font-size="16" fill="#38e8ff" text-anchor="middle">&lt;/&gt;</text>
  <rect x="220" y="222" width="160" height="140" rx="46" fill="#eaf2ff"/>
  <rect x="232" y="192" width="136" height="44" rx="20" fill="#22335c"/>
  <rect x="246" y="176" width="108" height="26" rx="13" fill="#2d4477"/>
  <circle cx="300" cy="172" r="8" fill="#38e8ff"/>
  <rect x="250" y="256" width="34" height="7" rx="3.5" fill="#1b2a4d"/>
  <rect x="316" y="256" width="34" height="7" rx="3.5" fill="#1b2a4d"/>
  <rect x="256" y="276" width="22" height="{4 if blink else 26}" rx="11" fill="#12203c"/>
  <rect x="322" y="276" width="22" height="{4 if blink else 26}" rx="11" fill="#12203c"/>
  <ellipse cx="250" cy="322" rx="13" ry="8" fill="#f7a6b8" opacity=".5"/>
  <ellipse cx="350" cy="322" rx="13" ry="8" fill="#f7a6b8" opacity=".5"/>
  <rect x="281" y="322" width="38" height="{4 + 12*mouth_open:.0f}" rx="6" fill="#12203c"/>
</g>
<!-- code card -->
<rect x="548" y="96" width="588" height="470" rx="18" fill="#0b1226" stroke="#223154"/>
<rect x="548" y="96" width="588" height="42" rx="18" fill="#0a1225"/>
<circle cx="572" cy="117" r="5" fill="#ff5f57"/><circle cx="592" cy="117" r="5" fill="#febc2e"/><circle cx="612" cy="117" r="5" fill="#28c840"/>
<text x="636" y="122" font-family="monospace" font-size="12" fill="#8ea0c8">main.c · C</text>
{''.join(lines)}
<!-- captions -->
{caps}
<rect x="42" y="672" width="{min(1196, 1196*t/TOTAL):.0f}" height="6" rx="3" fill="#38e8ff"/>
<rect x="42" y="672" width="1196" height="6" rx="3" fill="#14203c" opacity=".5"/>
</svg>"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=float, default=2.0)
    ap.add_argument("--out", default="frames")
    ap.add_argument("--svg", action="store_true", help="บันทึกเป็น .svg (เบา)")
    a = ap.parse_args()
    out = BASE / a.out
    out.mkdir(exist_ok=True)
    n = int(TOTAL * a.fps) + 1
    ext = "svg" if a.svg or True else "png"
    for i in range(n):
        t = i / a.fps
        (out / f"frame_{i:04d}.{ext}").write_text(frame_svg(t), encoding="utf-8")
    print(f"{n} เฟรม → {out} ({ext}) · {TOTAL:.0f}s @ {a.fps}fps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
