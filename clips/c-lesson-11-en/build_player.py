#!/usr/bin/env python3
"""สร้าง player.html — ตัวเล่นบทเรียนอนิเมชัน (ตัวละครขยับได้ + ซับอังกฤษ + โค้ดไฮไลต์ตามบทพูด)

ดีไซน์อิงสไตล์คลิปตัวอย่าง CODECRAFT: พื้นหลังไล่สีเข้ม, การ์ดโค้ด, ตัวละครพูด/กะพริบตา/หายใจ,
แถบซับไตเติลล่างจอ, แถบความคืบหน้า และจุดเลื่อนฉาก
"""
import json
from pathlib import Path

BASE = Path("/home/user/kuroya/clips/c-lesson-11-en")
cues = json.loads((BASE / "cues.json").read_text(encoding="utf-8"))

CODE = """#include <stdio.h>

int main(void) {
    int a[4] = {12, 25, 18, 30};   /* array */
    int n = 4;
    int target = 18;               /* what we search for */
    int found = -1;                /* -1 = not found yet */

    for (int i = 0; i < n; i++) {
        if (a[i] == target) {
            found = i;             /* remember the index */
            break;                 /* stop searching */
        }
    }

    if (found != -1)
        printf("Found at %d\\n", found);
    else
        printf("Not found\\n");
    return 0;
}""".splitlines()

# ฉาก: (ชื่อหัวข้อ, บรรทัดโค้ดที่ไฮไลต์ [เริ่ม, จบ], cue เริ่ม, cue จบ)
SCENES = [
    ("Lesson 11 · Searching data in an array", (0, 0), 0, 3),
    ("Linear search in one picture", (0, 0), 4, 7),
    ("The algorithm in 4 steps", (0, 4), 8, 11),
    ("Live example · target = 18", (4, 13), 12, 17),
    ("Three cases that matter", (9, 11), 18, 21),
    ("Target 99 · not in the array", (4, 13), 22, 24),
    ("Common mistakes", (0, 13), 25, 28),
    ("Quick quiz", (0, 0), 29, 31),
    ("Summary", (0, 0), 32, 37),
]

HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CODECRAFT · Lesson 11 — Searching data in an array</title>
<style>
  :root{
    --bg1:#070b18; --bg2:#0d1630; --ink:#eaf0ff; --dim:#8ea0c8;
    --cyan:#38e8ff; --violet:#8b7dff; --green:#3ddc97; --amber:#ffc857; --card:#0b1226;
  }
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;background:radial-gradient(1200px 700px at 20% -10%,#16224a 0%,var(--bg1) 55%),var(--bg1);
    color:var(--ink);font-family:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif;overflow:hidden}
  #stage{position:fixed;inset:0;display:grid;grid-template-rows:auto 1fr auto auto;gap:0}
  header{display:flex;align-items:center;gap:14px;padding:18px 34px 8px}
  .brand{font-weight:800;letter-spacing:.14em;font-size:13px;color:var(--dim)}
  .brand b{color:var(--cyan)}
  .chip{margin-left:auto;font-size:12px;color:var(--dim);border:1px solid #26355f;border-radius:999px;padding:6px 12px}
  .chip b{color:var(--amber);font-weight:600}
  main{display:grid;grid-template-columns:minmax(340px,1fr) 1.15fr;gap:26px;padding:8px 34px 0;align-items:center}
  /* ---------- character ---------- */
  .actor{position:relative;display:flex;align-items:flex-end;justify-content:center;height:100%}
  .glow{position:absolute;bottom:6%;left:50%;transform:translateX(-50%);width:420px;height:420px;
    background:radial-gradient(circle at 50% 50%,rgba(56,232,255,.18),transparent 62%);filter:blur(6px)}
  .actor svg{position:relative;width:min(78%,380px);height:auto;overflow:visible;
    animation:breathe 4.6s ease-in-out infinite}
  .actor .head{animation:nod 5.2s ease-in-out infinite;transform-origin:200px 128px}
  .actor .armL{animation:swingL 4.2s ease-in-out infinite;transform-origin:136px 214px}
  .actor .armR{animation:swingR 4.6s ease-in-out infinite .2s;transform-origin:264px 214px}
  .actor .mouth{animation:talk 0.42s steps(2,end) infinite}
  .actor .eye{animation:blink 5.4s infinite}
  .actor .brow{animation:brow 5.6s ease-in-out infinite}
  .actor.talking .mouth{animation-duration:.26s}
  .actor:not(.talking) .mouth{animation:none;transform:scaleY(.25)}
  @keyframes breathe{0%,100%{transform:translateY(0) scale(1)}50%{transform:translateY(-7px) scale(1.012)}}
  @keyframes nod{0%,100%{transform:rotate(-1.2deg) translateY(0)}50%{transform:rotate(1.6deg) translateY(-3px)}}
  @keyframes swingL{0%,100%{transform:rotate(4deg)}50%{transform:rotate(13deg)}}
  @keyframes swingR{0%,100%{transform:rotate(-10deg)}50%{transform:rotate(-2deg)}}
  @keyframes talk{0%{transform:scaleY(1)}100%{transform:scaleY(.42)}}
  @keyframes blink{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.08)}}
  @keyframes brow{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.5px)}}
  /* ---------- code card ---------- */
  .code{background:linear-gradient(180deg,#0d1730,#0a1022);border:1px solid #223154;border-radius:18px;
    box-shadow:0 30px 90px rgba(0,0,0,.55),0 0 0 1px rgba(56,232,255,.06) inset;overflow:hidden}
  .code .bar{display:flex;align-items:center;gap:8px;padding:11px 16px;border-bottom:1px solid #1c2a49;background:#0a1225}
  .dot{width:10px;height:10px;border-radius:50%}
  .code .name{margin-left:8px;font:600 12px/1 ui-monospace,Menlo,monospace;color:var(--dim)}
  .code .tag{margin-left:auto;font-size:11px;color:var(--cyan);border:1px solid rgba(56,232,255,.35);
    border-radius:999px;padding:3px 9px;background:rgba(56,232,255,.07)}
  pre{margin:0;padding:16px 18px 20px;font:13.5px/1.62 ui-monospace,SFMono-Regular,Menlo,monospace;overflow:hidden}
  .ln{display:flex;gap:14px;border-radius:6px;padding:1px 8px;color:#b9c8ea;transition:background .3s,color .3s}
  .ln .no{width:26px;text-align:right;color:#43537a;user-select:none}
  .ln.on{background:linear-gradient(90deg,rgba(56,232,255,.16),rgba(139,125,255,.08));color:#fff;
    box-shadow:0 0 0 1px rgba(56,232,255,.35) inset}
  .ln.on .no{color:var(--cyan)}
  .k{color:#8b7dff}.t{color:#38e8ff}.s{color:#3ddc97}.c{color:#5c6f99;font-style:italic}.n{color:#ffc857}
  /* ---------- captions ---------- */
  .subwrap{padding:6px 34px 0}
  .sub{min-height:76px;display:flex;align-items:center;justify-content:center;text-align:center;
    font-size:clamp(17px,2.1vw,26px);font-weight:600;letter-spacing:.2px;line-height:1.45;
    text-shadow:0 2px 24px rgba(0,0,0,.7);transition:opacity .18s}
  .sub span{background:rgba(6,10,22,.55);padding:6px 16px;border-radius:12px}
  footer{padding:10px 34px 22px}
  .row{display:flex;align-items:center;gap:12px}
  button{background:#111c36;color:var(--ink);border:1px solid #2a3c66;border-radius:10px;
    padding:8px 14px;font:600 13px/1 inherit;cursor:pointer}
  button:hover{border-color:var(--cyan);color:#fff}
  .bar-outer{flex:1;height:6px;background:#14203c;border-radius:999px;overflow:hidden;cursor:pointer}
  .bar-in{height:100%;width:0;background:linear-gradient(90deg,var(--cyan),var(--violet))}
  .time{font:600 12px/1 ui-monospace,monospace;color:var(--dim);min-width:96px;text-align:right}
  .dots{display:flex;gap:6px;margin-top:10px}
  .dots i{height:4px;flex:1;border-radius:999px;background:#16223d}
  .dots i.on{background:linear-gradient(90deg,var(--cyan),var(--violet))}
  .badge{position:absolute;left:34px;top:64px;font-size:12px;color:var(--dim)}
  .badge b{color:var(--cyan)}
  @media (max-width:900px){main{grid-template-columns:1fr;gap:10px}.actor svg{width:200px}}
</style>
</head>
<body>
<div id="stage">
  <header>
    <div class="brand">CODECRAFT <b>/ C</b> · LESSON 11</div>
    <div class="chip">Linear search · <b id="chap">Intro</b></div>
  </header>
  <main>
    <div class="actor talking" id="actor">
      <div class="glow"></div>
      <svg viewBox="0 0 400 420" aria-label="instructor">
        <defs>
          <linearGradient id="body" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#2a3f76"/><stop offset="1" stop-color="#16233f"/>
          </linearGradient>
          <linearGradient id="face" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#eaf2ff"/><stop offset="1" stop-color="#c8d8f5"/>
          </linearGradient>
        </defs>
        <ellipse cx="200" cy="404" rx="96" ry="12" fill="#050a16" opacity=".65"/>
        <g class="head">
          <rect x="152" y="196" width="96" height="26" rx="10" fill="#1b2a4d"/>
          <rect x="120" y="70" width="160" height="140" rx="46" fill="url(#face)"/>
          <rect x="132" y="40" width="136" height="44" rx="20" fill="#22335c"/>
          <rect x="146" y="24" width="108" height="26" rx="13" fill="#2d4477"/>
          <circle cx="200" cy="20" r="8" fill="#38e8ff"/>
          <g class="brow">
            <rect x="150" y="104" width="34" height="7" rx="3.5" fill="#1b2a4d"/>
            <rect x="216" y="104" width="34" height="7" rx="3.5" fill="#1b2a4d"/>
          </g>
          <g class="eye">
            <rect x="156" y="124" width="22" height="26" rx="11" fill="#12203c"/>
            <rect x="222" y="124" width="22" height="26" rx="11" fill="#12203c"/>
            <circle cx="167" cy="132" r="4" fill="#38e8ff"/>
            <circle cx="233" cy="132" r="4" fill="#38e8ff"/>
          </g>
          <ellipse cx="150" cy="168" rx="13" ry="8" fill="#f7a6b8" opacity=".55"/>
          <ellipse cx="250" cy="168" rx="13" ry="8" fill="#f7a6b8" opacity=".55"/>
          <g class="mouth">
            <rect x="180" y="170" width="40" height="16" rx="8" fill="#12203c"/>
          </g>
        </g>
        <g class="armL"><rect x="112" y="208" width="30" height="96" rx="15" fill="#22335c"/></g>
        <g class="armR"><rect x="258" y="208" width="30" height="96" rx="15" fill="#22335c"/></g>
        <rect x="140" y="214" width="120" height="150" rx="34" fill="url(#body)"/>
        <rect x="176" y="240" width="48" height="30" rx="10" fill="#0d1730" stroke="#38e8ff" stroke-width="2"/>
        <text x="200" y="262" font-family="ui-monospace,monospace" font-size="16" fill="#38e8ff"
              text-anchor="middle">&lt;/&gt;</text>
      </svg>
    </div>
    <div class="code">
      <div class="bar">
        <span class="dot" style="background:#ff5f57"></span>
        <span class="dot" style="background:#febc2e"></span>
        <span class="dot" style="background:#28c840"></span>
        <span class="name">main.c · C</span>
        <span class="tag" id="tag">code sample</span>
      </div>
      <pre id="code"></pre>
    </div>
  </main>
  <div class="subwrap"><div class="sub"><span id="cap"></span></div></div>
  <footer>
    <div class="row">
      <button id="play">❚❚ Pause</button>
      <div class="bar-outer" id="track"><div class="bar-in" id="fill"></div></div>
      <div class="time" id="time">0:00 / 4:30</div>
      <button id="restart">↺ Restart</button>
    </div>
    <div class="dots" id="dots"></div>
  </footer>
</div>
<script>
const CUES = __CUES__;
const SCENES = __SCENES__;
const CODE = __CODE__;

// ---- syntax colouring (เล็ก ๆ พอสำหรับตัวอย่างนี้) ----
function paint(line){
  let s = line
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  s = s.replace(/(\\/\\*.*?\\*\\/)/g,'<span class="c">$1</span>');
  s = s.replace(/(&quot;.*?&quot;|"[^"]*")/g,'<span class="s">$1</span>');
  s = s.replace(/\\b(int|for|if|else|return|break|void|char|while)\\b/g,'<span class="k">$1</span>');
  s = s.replace(/\\b(printf|main)\\b/g,'<span class="t">$1</span>');
  s = s.replace(/\\b(\\d+)\\b/g,'<span class="n">$1</span>');
  return s;
}
const codeEl = document.getElementById('code');
function drawCode(lines){
  codeEl.innerHTML = lines.map((l,i)=>{
    const on = i>=lines._from && i<=lines._to ? ' on' : '';
    return `<div class="ln${on}"><span class="no">${String(i+1).padStart(2,'0')}</span><span>${paint(l)||'&nbsp;'}</span></div>`;
  }).join('');
}

const actor = document.getElementById('actor');
const cap = document.getElementById('cap');
const fill = document.getElementById('fill');
const timeEl = document.getElementById('time');
const chap = document.getElementById('chap');
const dotsEl = document.getElementById('dots');
const TOTAL = CUES[CUES.length-1].end;
SCENES.forEach(()=>{ const i=document.createElement('i'); dotsEl.appendChild(i); });

let t = 0, playing = true, last = performance.now(), curScene = -1, curCue = -1;

function fmt(x){ const m=Math.floor(x/60), s=Math.floor(x%60); return m+':'+String(s).padStart(2,'0'); }

function tick(now){
  const dt = (now-last)/1000; last = now;
  if(playing){ t = Math.min(TOTAL, t+dt); if(t>=TOTAL) playing=false; }
  // cue
  let ci = CUES.findIndex(c=>t>=c.start && t<c.end);
  if(ci!==curCue){ curCue=ci; cap.textContent = ci>=0?CUES[ci].text:''; }
  // scene
  let si = SCENES.findIndex(s=>{ const a=CUES[s.c0].start, b=CUES[s.c1].end; return t>=a && t<b; });
  if(si<0) si = t>=TOTAL ? SCENES.length-1 : 0;
  if(si!==curScene){
    curScene=si;
    const sc=SCENES[si];
    chap.textContent = sc.title;
    const arr = CODE.slice();
    arr._from = sc.hl[0]; arr._to = sc.hl[1];
    drawCode(arr);
    [...dotsEl.children].forEach((d,i)=>d.className = i<=si?'on':'');
  }
  // talking state follows narration
  actor.classList.toggle('talking', ci>=0 && playing);
  fill.style.width = (t/TOTAL*100).toFixed(2)+'%';
  timeEl.textContent = fmt(t)+' / '+fmt(TOTAL);
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);

document.getElementById('play').onclick = e=>{
  playing=!playing; last=performance.now();
  e.target.textContent = playing?'❚❚ Pause':'▶ Play';
};
document.getElementById('restart').onclick = ()=>{ t=0; playing=true; last=performance.now();
  document.getElementById('play').textContent='❚❚ Pause'; };
document.getElementById('track').onclick = e=>{
  const r=e.currentTarget.getBoundingClientRect();
  t = Math.min(TOTAL, Math.max(0, (e.clientX-r.left)/r.width*TOTAL));
};
document.addEventListener('keydown', e=>{
  if(e.code==='Space'){ e.preventDefault(); document.getElementById('play').click(); }
  if(e.code==='ArrowRight') t=Math.min(TOTAL,t+5);
  if(e.code==='ArrowLeft') t=Math.max(0,t-5);
});
</script>
</body>
</html>"""

scenes_js = [{"title": s[0], "hl": list(s[1]), "c0": s[2], "c1": s[3]} for s in SCENES]
html = (HTML
        .replace("__CUES__", json.dumps(cues, ensure_ascii=False))
        .replace("__SCENES__", json.dumps(scenes_js, ensure_ascii=False))
        .replace("__CODE__", json.dumps(CODE, ensure_ascii=False)))
out = BASE / "player.html"
(BASE / "index.html").write_text(html, encoding="utf-8")
out.write_text(html, encoding="utf-8")
print("wrote", out, f"{out.stat().st_size/1024:.1f} KB")
