/* ============================================================
 * Ball Fight Arena v3 — Sukuna (3 Forms) vs DIO (3 Forms)
 * Standalone playable arena: 3-phase evolution (ร่าง 1 ➔ 2 ➔ 3),
 * 16 lore-accurate skills with 60fps Canvas VFX.
 * Audio: ONLY the 16 real sliced .mp3 SFX files. Skills without a
 * matching voice clip use a generic impact SFX only — no fake voice.
 * Mobile + touch friendly.
 * ============================================================ */
(() => {
  'use strict';

  /* ---------------- Utilities ---------------- */
  const TAU = Math.PI * 2;
  const rand = (a, b) => a + Math.random() * (b - a);
  const randi = (a, b) => Math.floor(rand(a, b + 1));
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  const lerp = (a, b, t) => a + (b - a) * t;
  const dist = (x1, y1, x2, y2) => Math.hypot(x2 - x1, y2 - y1);
  const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];

  /* ---------------- Canvas (responsive + DPR) ---------------- */
  const LOGICAL_W = 512, LOGICAL_H = 512;
  const canvas = document.getElementById('bfCanvas');
  const ctx = canvas.getContext('2d');
  const GY = 404;                 // ground line (feet)
  const ARENA = { x: 24, y: 84, w: 464, h: 322 };

  function setupCanvas() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = LOGICAL_W * dpr;
    canvas.height = LOGICAL_H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  setupCanvas();
  window.addEventListener('resize', setupCanvas);

  /* ---------------- Audio (real .mp3 only) ---------------- */
  const SFX = {
    cleave: 'assets/ball-fight/sfx/sukuna-cleave.mp3',
    mudaShort: 'assets/ball-fight/sfx/dio-muda-short.mp3',
    fight: 'assets/ball-fight/sfx/sfx-fight.mp3',
    ballHit: 'assets/ball-fight/sfx/ball-hit.mp3',
    zawarudo: 'assets/ball-fight/sfx/dio-zawarudo.mp3',
    mudaRush: 'assets/ball-fight/sfx/dio-muda-rush.mp3',
    timeResume: 'assets/ball-fight/sfx/dio-time-resume.mp3',
    fugaChant: 'assets/ball-fight/sfx/sukuna-fuga-chant.mp3',
    fugaBoom: 'assets/ball-fight/sfx/sukuna-fuga-boom.mp3',
    knives: 'assets/ball-fight/sfx/dio-knives.mp3',
    rct: 'assets/ball-fight/sfx/sukuna-rct.mp3',
    domainChant: 'assets/ball-fight/sfx/sukuna-domain-chant.mp3',
    shrineOpen: 'assets/ball-fight/sfx/sukuna-shrine-open.mp3',
    slashes: 'assets/ball-fight/sfx/sukuna-slashes.mp3',
    rollerVoice: 'assets/ball-fight/sfx/dio-roadroller-voice.mp3',
    rollerSmash: 'assets/ball-fight/sfx/dio-roadroller-smash.mp3',
  };
  let audioCtx = null, masterGain = null, audioReady = false;
  const buffers = {};

  function initAudio() {
    if (audioCtx) { if (audioCtx.state === 'suspended') audioCtx.resume(); return Promise.resolve(); }
    try { audioCtx = new (window.AudioContext || window.webkitAudioContext)(); }
    catch (e) { return Promise.resolve(); }
    masterGain = audioCtx.createGain();
    masterGain.gain.value = 0.85;
    masterGain.connect(audioCtx.destination);
    return Promise.all(Object.keys(SFX).map((k) =>
      fetch(SFX[k]).then((r) => r.arrayBuffer())
        .then((ab) => audioCtx.decodeAudioData(ab))
        .then((buf) => { buffers[k] = buf; })
        .catch(() => {})
    )).then(() => { audioReady = true; });
  }
  function sfx(name, opts) {
    if (!audioReady || !audioCtx || !buffers[name]) return;
    opts = opts || {};
    const buf = buffers[name];
    const t = audioCtx.currentTime + (opts.delay || 0);
    const src = audioCtx.createBufferSource();
    src.buffer = buf;
    if (opts.rate) src.playbackRate.value = opts.rate;
    const g = audioCtx.createGain();
    const peak = opts.vol == null ? 0.9 : opts.vol;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t + buf.duration * (opts.dur || 1));
    src.connect(g); g.connect(masterGain);
    src.start(t);
  }

  /* ---------------- Images ---------------- */
  const IMG = {
    sukunaFace: 'assets/ball-fight/img/sukuna-face.png',
    sukunaForm2: 'assets/ball-fight/img/sukuna-form2.png',
    sukunaForm3: 'assets/ball-fight/img/sukuna-form3.png',
    dioFace: 'assets/ball-fight/img/dio-face.png',
    dioForm2: 'assets/ball-fight/img/dio-form2.png',
    dioForm3: 'assets/ball-fight/img/dio-form3.png',
    cutinDio1: 'assets/ball-fight/img/cutin-dio-1.jpg',
    cutinDio2: 'assets/ball-fight/img/cutin-dio-2.jpg',
    cutinDio3: 'assets/ball-fight/img/cutin-dio-3.jpg',
    cutinRoadRoller: 'assets/ball-fight/img/cutin-roadroller.jpg',
    cutinOverheaven: 'assets/ball-fight/img/cutin-overheaven.jpg',
    cutinDomain1: 'assets/ball-fight/img/cutin-domain-1.jpg',
    cutinDomain2: 'assets/ball-fight/img/cutin-domain-2.jpg',
    cutinHeian: 'assets/ball-fight/img/cutin-heian.jpg',
    cutinFuga1: 'assets/ball-fight/img/cutin-fuga-1.jpg',
    cutinFuga2: 'assets/ball-fight/img/cutin-fuga-2.jpg',
    bgShrine: 'assets/ball-fight/img/bg-shrine.jpg',
    roadRoller: 'assets/ball-fight/img/road-roller.png',
    roadRollerSil: 'assets/ball-fight/img/road-roller-sil.png',
    dogushaa: 'assets/ball-fight/img/dogushaa.png',
  };
  const IMGS = {};
  for (const [k, rel] of Object.entries(IMG)) {
    const im = new Image();
    im.src = rel;
    IMGS[k] = im;
  }
  function imgReady(im) { return im && (im instanceof HTMLCanvasElement || (im.complete && im.naturalWidth)); }

  /* ---------------- Form definitions ---------------- */
  const FORMS = {
    sukuna: [
      { name: 'สุคุนะ · ร่าง 1 (ชิบูย่า ยูจิ ร่างกาย)', short: 'ร่าง 1 · ชิบูย่า', key: 'sukunaFace', aura: '#e5484d', aura2: '#ff9d5c', kanji: '赦', hpMul: 1.0 },
      { name: 'สุคุนะ · ร่าง 2 (เมกูนะ ร่างกาย · สิบเงา)', short: 'ร่าง 2 · สิบเงา', key: 'sukunaForm2', aura: '#a026ff', aura2: '#ff5ce0', kanji: '魔', hpMul: 1.15 },
      { name: 'สุคุนะ · ร่าง 3 (ยุคเฮอัน ร่างแท้)', short: 'ร่าง 3 · ยุคเฮอัน', key: 'sukunaForm3', aura: '#ff2d2d', aura2: '#ffd23c', kanji: '竜', hpMul: 1.35 },
    ],
    dio: [
      { name: 'ดิโอ · ร่าง 1 (แวมไพร์ + เดอะเวิลด์)', short: 'ร่าง 1 · แวมไพร์', key: 'dioFace', aura: '#7a5cff', aura2: '#b9a6ff', kanji: '時', hpMul: 1.0 },
      { name: 'ดิโอ · ร่าง 2 (ไฮ-ดิโอ ตื่นสมบูรณ์)', short: 'ร่าง 2 · ไฮ-ดิโอ', key: 'dioForm2', aura: '#2fd47a', aura2: '#a6ff8f', kanji: '空', hpMul: 1.18 },
      { name: 'ดิโอ · ร่าง 3 (ดิโอ เหนือสวรรค์ The World Over Heaven)', short: 'ร่าง 3 · เหนือสวรรค์', key: 'dioForm3', aura: '#ffd23c', aura2: '#fff3c4', kanji: '神', hpMul: 1.4 },
    ],
  };

  /* ---------------- Game state ---------------- */
  let SUKUNA_BASE_HP = 100, DIO_BASE_HP = 300;
  const state = {
    running: false, paused: false, over: false, mode: 'free',
    sandbox: false, time: 0, shake: 0, shakeMag: 14,
    flash: { a: 0, color: '#fff' },
    invert: 0,
    introShown: false,
    winner: null,
    timeStop: null,
    worldCut: null,
  };

  /* Manual play input (keyboard + touch) — player controls Sukuna */
  const keysDown = {};
  const touchDown = { left: false, right: false, atk: false, fire: false };
  let playerAtkCd = 0, playerFireCd = 0;

  function makeFighter(side, x) {
    return {
      side, form: 0,
      forms: FORMS[side].map((d) => ({ def: d, hp: 0, maxHp: 0 })),
      x, y: GY, tx: x, ty: GY, vx: 0, vy: 0,
      face: side === 'sukuna' ? 1 : -1,
      r: 46, rangeR: 74,
      cd: {}, aiTimer: rand(0.6, 1.6), ballTimer: rand(0.5, 1.2),
      stun: 0, wheelBuff: 0, transform: 0, bob: rand(0, TAU),
      flash: 0, hitCooldown: 0, armThrust: 0,
    };
  }
  let S = makeFighter('sukuna', 168);
  let D = makeFighter('dio', 344);

  function baseHp(side) { return side === 'sukuna' ? SUKUNA_BASE_HP : DIO_BASE_HP; }
  function setFormMaxHp(f) {
    const b = baseHp(f.side);
    for (let i = 0; i < f.forms.length; i++) {
      const mx = Math.round(b * FORMS[f.side][i].hpMul);
      f.forms[i].maxHp = mx;
      if (f.forms[i].hp === 0 && i !== f.form) f.forms[i].hp = mx;
    }
    if (f.forms[f.form].hp > f.forms[f.form].maxHp) f.forms[f.form].hp = f.forms[f.form].maxHp;
  }
  const curHp = (f) => f.forms[f.form].hp;
  const curMax = (f) => f.forms[f.form].maxHp;

  function damage(f, amount, opts) {
    if (state.sandbox) amount = 0;
    opts = opts || {};
    if (f.wheelBuff > 0 && !opts.pierce) amount *= 0.45;
    f.forms[f.form].hp -= amount;
    popup(f.x, f.y - 96, Math.round(amount), opts.color || '#ff5566');
    f.flash = 0.18;
    // big-hit juice (like the video): extra shake + sparks on heavy hits
    if (amount >= 18) {
      shake(Math.min(16, 5 + amount * 0.25));
      burst(f.x, f.y - 70, opts.color || '#ffd23c', 12, 260);
      ring(f.x, f.y - 70, 60, opts.color || '#ffd23c', 0.35, 3);
    }
    if (f.forms[f.form].hp <= 0) {
      f.forms[f.form].hp = 0;
      if (f.form < 2) { evolve(f, true); }
      else { defeat(f); }
    }
  }
  function heal(f, amount) {
    f.forms[f.form].hp = Math.min(curMax(f), f.forms[f.form].hp + amount);
    popup(f.x, f.y - 96, '+' + Math.round(amount), '#5cff9d');
  }

  function evolve(f, auto) {
    f.form++;
    const def = f.forms[f.form].def;
    f.forms[f.form].hp = f.forms[f.form].maxHp;
    f.transform = 1.0;
    state.flash.a = 1; state.flash.color = def.aura;
    state.shake = Math.max(state.shake, 18);
    const cx = f.x, cy = f.y - 60;
    for (let i = 0; i < 50; i++) {
      const a = rand(0, TAU), sp = rand(70, 340);
      addFx({ type: 'spark', x: cx, y: cy, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 70, life: rand(0.5, 1.1), size: rand(2, 5), color: i % 2 ? def.aura : def.aura2, grav: 240 });
    }
    for (let r = 0; r < 3; r++) addFx({ type: 'ring', x: cx, y: cy, r0: 8, r1: 190 + r * 34, life: 0.7 + r * 0.12, color: def.aura, width: 5 });
    kanji(def.kanji, cx, cy - 30, def.aura2, 1.7, 150);
    sfx(f.side === 'dio' ? 'zawarudo' : 'shrineOpen', { vol: 0.85, rate: f.side === 'dio' ? 1 : 0.92 });
    sfx('fight', { delay: 0.25, vol: 0.8 });
    log((f.side === 'sukuna' ? 'สุคุนะ' : 'ดิโอ') + (auto ? ' ตื่นวิวัฒนาการอัตโนมัติ! → ' : ' เปลี่ยนร่าง! → ') + def.short);
    updateHUD();
  }

  function switchForm(f, idx) {
    if (idx === f.form || idx < 0 || idx > 2) return;
    f.form = idx;
    f.transform = 0.8;
    const def = f.forms[f.form].def;
    state.flash.a = Math.max(state.flash.a, 0.55); state.flash.color = def.aura;
    const cx = f.x, cy = f.y - 60;
    for (let i = 0; i < 24; i++) {
      const a = rand(0, TAU), sp = rand(50, 200);
      addFx({ type: 'spark', x: cx, y: cy, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, life: rand(0.4, 0.8), size: rand(2, 4), color: def.aura, grav: 170 });
    }
    kanji(def.kanji, cx, cy - 26, def.aura2, 1.1, 100);
    sfx('ballHit', { vol: 0.5 });
    log((f.side === 'sukuna' ? 'สุคุนะ' : 'ดิโอ') + ' สลับ → ' + def.short);
    updateHUD();
  }

  function defeat(f) {
    if (state.over) return;
    state.over = true;
    state.winner = f.side === 'sukuna' ? D : S;
    state.flash.a = 1; state.flash.color = '#fff';
    state.shake = Math.max(state.shake, 28);
    const cx = f.x, cy = f.y - 60;
    for (let i = 0; i < 80; i++) {
      const a = rand(0, TAU), sp = rand(90, 440);
      addFx({ type: 'spark', x: cx, y: cy, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 110, life: rand(0.8, 1.6), size: rand(2, 6), color: pick(['#ff5566', '#ffd23c', '#fff']), grav: 280 });
    }
    kanji('終', cx, cy - 40, '#ff3b3b', 2.0, 170);
    sfx('fight', { vol: 1 });
    log((f.side === 'sukuna' ? 'สุคุนะ' : 'ดิโอ') + ' ร่าง 3 ร่วง! ผู้ชนะ: ' + (state.winner.side === 'sukuna' ? 'สุคุนะ' : 'ดิโอ'));
    showEnd();
  }

  /* ---------------- FX system ---------------- */
  const fxList = [];
  function addFx(o) {
    const e = Object.assign({ age: 0, life: 1, x: 0, y: 0, vx: 0, vy: 0, grav: 0, color: '#fff', size: 3, width: 2, rot: 0, spin: 0, alpha: 1 }, o);
    fxList.push(e);
    return e;
  }
  function tickFx(dt) {
    for (let i = fxList.length - 1; i >= 0; i--) {
      const e = fxList[i];
      e.age += dt;
      if (e.update) e.update(e, dt);
      e.x += e.vx * dt; e.y += e.vy * dt;
      if (e.grav) e.vy += e.grav * dt;
      if (e.spin) e.rot += e.spin * dt;
      if (e.age >= e.life) fxList.splice(i, 1);
    }
  }
  function burst(x, y, color, n, spd) {
    for (let i = 0; i < n; i++) {
      const a = rand(0, TAU), v = rand(spd * 0.3, spd);
      addFx({ type: 'spark', x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 30, life: rand(0.3, 0.8), size: rand(2, 5), color, grav: 260 });
    }
  }
  function ring(x, y, r1, color, life, width) {
    addFx({ type: 'ring', x, y, r0: 4, r1, life: life || 0.55, color, width: width || 4 });
  }
  function kanji(text, x, y, color, life, size) {
    addFx({ type: 'kanji', text, x, y, life: life || 1.2, color, size: size || 110, vy: -26 });
  }
  function popup(x, y, text, color) {
    addFx({ type: 'popup', text: String(text), x: x + rand(-14, 14), y, life: 0.9, color, size: 22, vy: -46 });
  }
  function cutin(key, dur, tint, text, tcolor) {
    addFx({ type: 'cutin', imgKey: key, life: dur || 0.8, tint: tint || null, text: text || '', tcolor: tcolor || '#ffd23c', update: (e) => { e.scale = lerp(1.12, 0.98, e.age / e.life); } });
  }
  function flash(color, a) { state.flash.color = color; state.flash.a = Math.max(state.flash.a, a || 0.8); }
  function shake(amt) { state.shake = Math.max(state.shake, amt || 10); }

  /* ---------------- Projectiles ---------------- */
  const projectiles = [];
  function fireBall(f, tx, ty) {
    const ang = Math.atan2(ty - (f.y - 70), tx - f.x);
    const sp = 330;
    projectiles.push({ x: f.x + f.face * 42, y: f.y - 78, vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp, side: f.side, r: 11, life: 3, dead: false, kind: 'ball' });
    burst(f.x + f.face * 46, f.y - 78, f.side === 'sukuna' ? '#ff8a5c' : '#9d7bff', 7, 140);
    sfx('ballHit', { vol: 0.35, rate: 1.3 });
  }
  function tickProjectiles(dt) {
    for (let i = projectiles.length - 1; i >= 0; i--) {
      const p = projectiles[i];
      p.life -= dt;
      p.x += p.vx * dt; p.y += p.vy * dt;
      if (Math.random() < 0.75) addFx({ type: 'spark', x: p.x, y: p.y, vx: rand(-20, 20), vy: rand(-20, 20), life: 0.3, size: rand(2, 4), color: p.side === 'sukuna' ? '#ffb07a' : '#b9a6ff' });
      const enemy = p.side === 'sukuna' ? D : S;
      let hitBall = null;
      for (let j = 0; j < projectiles.length; j++) {
        const q = projectiles[j];
        if (q !== p && q.side !== p.side && dist(p.x, p.y, q.x, q.y) < p.r + q.r) { hitBall = q; break; }
      }
      if (hitBall) {
        burst((p.x + hitBall.x) / 2, (p.y + hitBall.y) / 2, '#fff', 16, 260);
        ring((p.x + hitBall.x) / 2, (p.y + hitBall.y) / 2, 46, '#ffd9a0', 0.4);
        shake(4); sfx('ballHit', { vol: 0.6 });
        p.dead = hitBall.dead = true;
      } else if (dist(p.x, p.y, enemy.x, enemy.y - 70) < p.r + 46) {
        burst(p.x, p.y, p.side === 'sukuna' ? '#ff8a5c' : '#9d7bff', 14, 240);
        damage(enemy, 5 + Math.floor(state.time % 3), { color: '#ffae5c' });
        shake(3); sfx('ballHit', { vol: 0.5 });
        p.dead = true;
      }
      if (p.dead || p.life <= 0 || p.x < ARENA.x - 30 || p.x > ARENA.x + ARENA.w + 30 || p.y > GY + 10) projectiles.splice(i, 1);
    }
  }

  /* ---------------- Timers ---------------- */
  const timers = [];
  function later(sec, fn) { timers.push({ t: sec, fn }); }
  function tickTimers(dt) {
    for (let i = timers.length - 1; i >= 0; i--) {
      const t = timers[i];
      t.t -= dt;
      if (t.t <= 0) { timers.splice(i, 1); t.fn(); }
    }
  }

  /* ---------------- Shared VFX helpers ---------------- */
  function spawnBeam(x, y, ang, f, e, color, bounces) {
    const speed = 900, bounced = { v: 0 }, dmg = { v: false };
    const beam = addFx({ type: 'beam', x, y, life: 2.5, color, width: 10, trail: [], ang });
    beam.update = function (b, dt) {
      if (b.age > 0.16 && !dmg.v) {
        if (dist(b.x, b.y, e.x, e.y - 70) < 60 || b.age > 0.3) {
          dmg.v = true;
          burst(b.x, b.y, color, 12, 260);
          damage(e, 14, { color });
          shake(6); sfx('fight', { vol: 0.6 });
        }
      }
      if (b.age > 0.16 && b.age < 0.9) {
        b.x += Math.cos(b.ang) * speed * dt;
        b.y += Math.sin(b.ang) * speed * dt;
        if (Math.random() < 0.9) b.trail.push({ x: b.x, y: b.y });
        if (b.trail.length > 26) b.trail.shift();
        if ((b.x < ARENA.x + 8 || b.x > ARENA.x + ARENA.w - 8) && bounced.v < bounces) {
          b.ang = Math.PI - b.ang; bounced.v++;
          burst(b.x, b.y, color, 10, 200); shake(4);
        }
        if ((b.y < ARENA.y + 8 || b.y > GY - 8) && bounced.v < bounces) {
          b.ang = -b.ang; bounced.v++;
          burst(b.x, b.y, color, 10, 200);
        }
      }
    };
  }
  function spawnLightning(x1, y1, x2, y2, core, glow) {
    const segs = 10, pts = [{ x: x1, y: y1 }];
    for (let i = 1; i < segs; i++) {
      const t = i / segs;
      pts.push({ x: lerp(x1, x2, t) + rand(-26, 26), y: lerp(y1, y2, t) });
    }
    pts.push({ x: x2, y: y2 });
    addFx({ type: 'lightning', pts, life: 0.5, core, glow, update: (x) => { x.flicker = Math.random() < 0.5; } });
    addFx({ type: 'lightning', pts, life: 0.35, core: glow, glow, update: (x) => { x.flicker = Math.random() < 0.4; } });
  }
  function spawnSlash(x, y, ang, color, size) {
    addFx({ type: 'slash', x, y, life: 0.45, color, size: size || 60, ang, update: (x) => { x.ang += 3.2 * (x.age < 0.2 ? 1 : -0.4); } });
  }
  function clearEnemyFx(f, types) {
    for (let i = fxList.length - 1; i >= 0; i--) {
      const e = fxList[i];
      if (e.enemySide && e.enemySide === f.side && types.indexOf(e.type) >= 0) fxList.splice(i, 1);
    }
  }

  /* ---------------- Skills (16 lore-accurate) ---------------- */
  const SKILLS = {};
  function castSkill(id, f) {
    if (!state.running || state.paused || state.over) return;
    const sk = SKILLS[id];
    if (!sk) return;
    if (f.cd[id] > 0) return;
    if (f.stun > 0 && id !== 'skSukunaRct') return;
    f.cd[id] = sk.cd;
    const enemy = f.side === 'sukuna' ? D : S;
    sk.cast(f, enemy);
    log('▸ ' + (f.side === 'sukuna' ? 'สุคุนะ' : 'ดิโอ') + ' ใช้ ' + sk.name);
    updateSkillButtons();
  }

  /* ===== DIO 1. ザ・ワールド (Time Stop) ===== */
  SKILLS.skDioTimeStop = { cd: 9, name: 'ザ・ワールド', cast: function (f, e) {
    const f3 = f.form === 2;
    if (f3) cutin('cutinOverheaven', 1.1, 'rgba(255,243,196,0.55)', 'THE WORLD OVER HEAVEN', '#ffd23c');
    else cutin('cutinDio1', 1.0, 'rgba(140,110,255,0.35)', 'ザ・ワールド！', '#ffd23c');
    flash(f3 ? '#fff3c4' : '#b9a6ff', 0.7); shake(8);
    sfx('zawarudo', { vol: 1 });
    const cx = f.x, cy = f.y - 60;
    for (let i = 0; i < 60; i++) { const a = rand(0, TAU), sp = rand(40, 260); addFx({ type: 'spark', x: cx, y: cy, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, life: rand(0.6, 1.3), size: rand(2, 5), color: f3 ? '#ffe9a0' : '#a98bff', grav: 0 }); }
    for (let r = 0; r < 4; r++) ring(cx, cy, 200 + r * 24, f3 ? '#ffd23c' : '#8f6bff', 0.8, 6);
    addFx({ type: 'clock', x: cx, y: cy, life: 1.7, color: f3 ? '#fff0b8' : '#d9c8ff', size: 150, update: (x) => { x.rot = (x.age * 0.6) % TAU; } });
    kanji('時', cx, cy - 60, f3 ? '#fff3c4' : '#c9b6ff', 1.5, 130);
    state.timeStop = { active: true, t: 1.7, form3: f3, x: cx, y: cy };
    later(1.7, function () {
      sfx('timeResume', { vol: 0.9 });
      flash(f3 ? '#fff' : '#9d7bff', 0.8); shake(14);
      ring(cx, cy, 260, f3 ? '#ffd23c' : '#a98bff', 0.7, 8);
      burst(e.x, e.y - 70, '#c9a6ff', 26, 320);
      damage(e, f3 ? 34 : 22, { color: '#b9a6ff', pierce: true });
    });
    log('ดิโอ หยุดเวลา! ザ・ワールド' + (f3 ? ' (Over Heaven)' : ''));
  }};

  /* ===== DIO 2. 無駄ラッシュ (Muda Rush) ===== */
  SKILLS.skDioMuda = { cd: 4, name: '無駄ラッシュ', cast: function (f, e) {
    const cx = f.x, cy = f.y - 60;
    sfx('mudaShort', { vol: 0.9 });
    for (let i = 0; i < 18; i++) addFx({ type: 'flame', x: cx + rand(-30, 30), y: cy + rand(-20, 20), life: rand(0.4, 0.8), size: rand(8, 18), color: pick(['#ffd23c', '#ff8a3c', '#ff5c2d']), vy: -70 });
    addFx({ type: 'standarm', x: cx, y: cy, life: 1.0, color: '#c9a6ff', update: (x) => { x.reach = Math.min(1, x.age / 0.25) * 150; } });
    for (let p = 0; p < 6; p++) later(p * 0.12, function () {
      const px = e.x - f.face * rand(20, 60), py = e.y - 70 + rand(-30, 30);
      burst(px, py, '#c9a6ff', 8, 220); ring(px, py, 40, '#e0d2ff', 0.3);
      damage(e, 6, { color: '#c9a6ff' }); shake(5);
      if (p === 0) sfx('mudaRush', { vol: 0.8 });
    });
    later(0.9, function () { kanji('無駄', cx, cy - 60, '#ffd23c', 1.0, 110); flash('#c9a6ff', 0.4); });
    log('ดิโอ รัวหมัดสแตนด์! 無駄ラッシュ');
  }};

  /* ===== DIO 3. チェックメイト (Knife Storm) ===== */
  SKILLS.skDioKnives = { cd: 6, name: 'チェックメイト', cast: function (f, e) {
    const cx = (f.x + e.x) / 2, cy = (f.y + e.y) / 2 - 40;
    sfx('knives', { vol: 0.9 });
    const knives = [];
    const n = 24;
    for (let i = 0; i < n; i++) {
      const ang = (i / n) * TAU + rand(-0.1, 0.1);
      const radius = rand(120, 180);
      const k = addFx({ type: 'knife', x: cx + Math.cos(ang) * radius, y: cy + Math.sin(ang) * radius * 0.7, life: 3.2, ang, radius, cx, cy, launched: false, color: '#e8e8ff', rot: ang });
      knives.push(k);
    }
    kanji('CHECKMATE', cx, cy - 70, '#e0d2ff', 1.0, 64);
    later(1.1, function () {
      knives.forEach(function (k) {
        k.launched = true;
        const ang = Math.atan2(e.y - 70 - k.y, e.x - k.x);
        k.vx = Math.cos(ang) * 520; k.vy = Math.sin(ang) * 520;
        k.update = function () {
          if (dist(k.x, k.y, e.x, e.y - 70) < 46) {
            burst(k.x, k.y, '#e8e8ff', 5, 180);
            damage(e, 4, { color: '#e8e8ff' });
            k.life = 0;
          }
        };
      });
      sfx('knives', { vol: 0.6, rate: 1.4 });
    });
    log('ดิโอ ปามีดล้อม 360°! チェックメイト');
  }};

  /* ===== DIO 4. 空裂眼刺驚 (Eye Beam) ===== */
  SKILLS.skDioEyeBeam = { cd: 5, name: '空裂眼刺驚', cast: function (f, e) {
    const sx = f.x + f.face * 26, sy = f.y - 108;
    sfx('ballHit', { vol: 0.7, rate: 0.7 }); flash('#ff5ce0', 0.35);
    const dir = Math.atan2(e.y - 70 - sy, e.x - sx);
    for (let b = 0; b < 2; b++) {
      const off = (b - 0.5) * 16;
      const a0 = dir + (b ? 0.06 : -0.06);
      spawnBeam(sx + Math.cos(a0) * off, sy + Math.sin(a0) * off, a0, f, e, '#ff5ce0', 1);
    }
    log('ดิโอ ยิงลำแสงเนตร 空裂眼刺驚');
  }};

  /* ===== DIO 5. 気化冷凍法 + 吸血 (Freeze + Blood Drain) ===== */
  SKILLS.skDioFreeze = { cd: 7, name: '気化冷凍法 + 吸血', cast: function (f, e) {
    const cx = e.x, cy = e.y - 70;
    sfx('fight', { vol: 0.7, rate: 0.85 });
    const pr = addFx({ type: 'iceprism', x: cx, y: cy, life: 2.2, size: 70, color: '#9fe8ff', update: (x) => { x.encase = Math.min(1, x.age / 0.5); x.shatter = x.age > 1.5; } });
    pr.enemySide = e.side;
    e.stun = Math.max(e.stun, 1.6);
    kanji('氷', cx, cy - 60, '#9fe8ff', 1.2, 110);
    for (let i = 0; i < 6; i++) later(0.4 + i * 0.14, function () {
      const o = addFx({ type: 'orb', x: cx + rand(-30, 30), y: cy + rand(-20, 20), life: 0.7, color: '#ff2d55', size: 8, vx: (f.x - cx) * 1.6, vy: (f.y - 90 - cy) * 1.6, update: (x) => { x.vx *= 0.94; x.vy *= 0.94; } });
      o.update2 = function () { if (dist(o.x, o.y, f.x, f.y - 80) < 40) { burst(f.x, f.y - 80, '#ff2d55', 6, 160); heal(f, 7); o.life = 0; } };
      o.update = function (x, dt) { x.vx *= 0.94; x.vy *= 0.94; o.update2(); };
    });
    later(1.6, function () {
      burst(cx, cy, '#bff0ff', 30, 320);
      for (let s = 0; s < 8; s++) { const a = rand(0, TAU); addFx({ type: 'spark', x: cx, y: cy, vx: Math.cos(a) * rand(120, 300), vy: Math.sin(a) * rand(120, 300), life: rand(0.4, 0.8), size: rand(2, 5), color: '#d6f6ff', grav: 200 }); }
      damage(e, 18, { color: '#9fe8ff' }); shake(10);
    });
    log('ดิโอ แช่แข็ง + ดูดเลือด! 気化冷凍法');
  }};

  /* ===== DIO 6. ロードローラー (Road Roller) ===== */
  SKILLS.skDioRoller = { cd: 8, name: 'ロードローラー', cast: function (f, e) {
    cutin('cutinRoadRoller', 0.9, 'rgba(255,180,80,0.35)', 'ドグシャア！', '#ffd23c');
    sfx('rollerVoice', { vol: 1 });
    addFx({ type: 'roller', x: e.x, y: ARENA.y - 60, life: 1.8, imgKey: 'roadRoller', targetX: e.x, targetY: e.y - 60, update: (x) => { x.fall = Math.min(1, x.age / 0.7); x.y = lerp(ARENA.y - 60, x.targetY, x.fall); } });
    later(0.75, function () {
      sfx('rollerSmash', { vol: 1 });
      flash('#ffb450', 0.8); shake(22);
      burst(e.x, e.y - 60, '#ffd9a0', 40, 380);
      for (let r = 0; r < 4; r++) ring(e.x, e.y - 60, 120 + r * 40, '#ffb450', 0.6, 7);
      addFx({ type: 'silhouette', x: e.x, y: e.y - 70, life: 0.5, imgKey: 'dogushaa' });
      addFx({ type: 'silhouette', x: e.x, y: e.y - 70, life: 0.5, imgKey: 'roadRollerSil' });
      damage(e, 30, { color: '#ffb450', pierce: true });
      clearEnemyFx(e, ['domainbg', 'crosslines', 'firecloud']);
      log('ดิโอ ทุ่มรถบดถนน! ロードローラー');
    });
  }};

  /* ===== DIO 7. 天国の雷 (Heaven Thunder) ===== */
  SKILLS.skDioThunder = { cd: 9, name: '天国の雷', cast: function (f, e) {
    sfx('fight', { vol: 0.8, rate: 0.8 });
    const cx = e.x;
    addFx({ type: 'sigil', x: cx, y: GY - 4, life: 1.6, color: '#ffd23c', size: 90, update: (x) => { x.rot = x.age * 1.2; } });
    kanji('雷', cx, e.y - 130, '#fff3c4', 1.4, 120);
    for (let i = 0; i < 4; i++) (function (idx) {
      later(idx * 0.32, function () {
        const px = cx + rand(-40, 40);
        spawnLightning(px, ARENA.y - 40, px, e.y - 80, '#fff3c4', '#ffd23c');
        flash('#fff3c4', 0.6); shake(12); sfx('fight', { vol: 0.7 });
        burst(px, e.y - 70, '#fff3c4', 14, 280);
        damage(e, 12, { color: '#ffd23c' });
      });
    })(i);
    log('ดิโอ ผ่าเสาสายฟ้าสวรรค์! 天国の雷');
  }};

  /* ===== DIO 8. 真実の上書き (Reality Overwrite) ===== */
  SKILLS.skDioOverwrite = { cd: 12, name: '真実の上書き', cast: function (f, e) {
    cutin('cutinOverheaven', 1.2, 'rgba(255,255,255,0.6)', '上書き', '#fff3c4');
    sfx('fight', { vol: 0.9, rate: 0.75 });
    const cx = f.x, cy = f.y - 60;
    addFx({ type: 'grid', x: cx, y: cy, life: 1.4, color: '#fff3c4', size: 200, update: (x) => { x.warp = Math.min(1, x.age / 0.5); } });
    kanji('真', cx, cy - 60, '#fff', 1.3, 130);
    later(0.7, function () {
      flash('#fff', 1); shake(24);
      for (let i = 0; i < 40; i++) { const a = rand(0, TAU), sp = rand(100, 420); addFx({ type: 'shard', x: e.x, y: e.y - 70, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 80, life: rand(0.6, 1.2), size: rand(4, 12), color: pick(['#bff0ff', '#fff', '#ffd9a0']), grav: 300, rot: rand(0, TAU), spin: rand(-8, 8) }); }
      for (let r = 0; r < 5; r++) ring(e.x, e.y - 70, 140 + r * 36, '#fff3c4', 0.7, 6);
      burst(e.x, e.y - 70, '#fff3c4', 34, 360);
      damage(e, 42, { color: '#fff3c4', pierce: true });
      heal(f, 20);
      clearEnemyFx(e, ['domainbg', 'crosslines', 'firecloud', 'iceprism', 'knife', 'wheel']);
      log('ดิโอ เขียนทับความจริง! 真実の上書き — ลบล้างทุกสกิล!');
    });
  }};

  /* ===== Sukuna 1. 伏魔御廚子 (Malevolent Shrine) ===== */
  SKILLS.skSukunaDomain = { cd: 8, name: '伏魔御廚子', cast: function (f, e) {
    cutin('cutinDomain1', 0.6, null, '領域展開', '#ffffff');
    later(0.3, function () { cutin('cutinDomain2', 0.7, null); });
    sfx('domainChant', { vol: 1 });
    later(0.3, function () { sfx('shrineOpen', { vol: 0.9 }); });
    const f3 = f.form === 2;
    const bg = addFx({ type: 'domainbg', z: 'back', x: LOGICAL_W / 2, y: GY - 140, life: 4.5, imgKey: 'bgShrine', update: (x) => { x.alpha = x.age < 0.6 ? lerp(0, 0.6, x.age / 0.6) : lerp(0.6, 0.32, Math.max(0, (x.age - 3.2) / 1.3)); } });
    bg.enemySide = e.side;
    // sure-hit slashes crossing the whole screen (video look)
    const lines = [];
    for (let li = 0; li < 16; li++) {
      const la = rand(0, Math.PI), lcx = rand(-60, LOGICAL_W + 60), lcy = rand(-60, LOGICAL_H + 60), llen = rand(420, 900);
      lines.push({ x1: lcx - Math.cos(la) * llen, y1: lcy - Math.sin(la) * llen, x2: lcx + Math.cos(la) * llen, y2: lcy + Math.sin(la) * llen, w: rand(1.6, 3.6), ph: rand(0, 6.28) });
    }
    const cl = addFx({ type: 'crosslines', life: 4.5, lines });
    cl.enemySide = e.side;
    if (f3) addFx({ type: 'firering', x: LOGICAL_W / 2, y: GY - 130, life: 4, color: '#ff7a2d', r: 210, update: (x) => { x.rot = x.age * 0.8; } });
    const slashes = f3 ? 10 : 7;
    for (let i = 0; i < slashes; i++) later(0.5 + i * 0.22, function () {
      const px = e.x + rand(-60, 60), py = e.y - 70 + rand(-50, 50);
      spawnSlash(px, py, rand(-0.6, 0.6), f.forms[f.form].def.aura, rand(40, 80));
      burst(px, py, '#fff', 6, 200);
      damage(e, 7, { color: '#ffb07a' });
      sfx('slashes', { vol: 0.5, rate: 1.2 });
    });
    log('สุคุนะ กางอาณาเขต! 伏魔御廚子' + (f3 ? ' (เพลิงเฮอัน)' : ''));
  }};

  /* ===== Sukuna 2. 蜘蛛の糸 & 捌 (Spiderweb Cleave) ===== */
  SKILLS.skSukunaWeb = { cd: 5, name: '蜘蛛の糸 & 捌', cast: function (f, e) {
    sfx('cleave', { vol: 0.9 });
    const cx = e.x, cy = e.y - 40;
    for (let i = 0; i < 4; i++) { const off = (i - 1.5) * 26; spawnSlash(cx + off, cy, rand(-0.5, 0.5), '#ff5c5c', 60); }
    const wb = addFx({ type: 'web', x: cx, y: GY - 6, life: 1.4, color: '#ff3b3b', size: 120, update: (x) => { x.frac = Math.min(1, x.age / 0.35); } });
    wb.enemySide = e.side;
    later(0.35, function () {
      flash('#ff3b3b', 0.5); shake(10);
      burst(cx, cy, '#ff5c5c', 26, 300);
      for (let r = 0; r < 4; r++) ring(cx, cy, 60 + r * 30, '#ff8a5c', 0.5, 5);
      damage(e, 16, { color: '#ff5c5c' });
    });
    log('สุคุนะ กางตาข่ายสะบั้น! 蜘蛛の糸 & 捌');
  }};

  /* ===== Sukuna 3. 黒閃 (Black Flash) ===== */
  SKILLS.skSukunaBlackFlash = { cd: 4, name: '黒閃', cast: function (f, e) {
    sfx('cleave', { vol: 0.95 }); sfx('fight', { delay: 0.18, vol: 0.9 });
    const sx = f.x, sy = f.y - 60;
    const tx = e.x - f.face * 46, ty = e.y - 70;
    const steps = 5;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      (function (t) { later(t * 0.09, function () { addFx({ type: 'afterimage', x: lerp(sx, tx, t), y: lerp(sy, ty, t), life: 0.4, color: f.forms[f.form].def.aura, size: 90 }); }); })(t);
    }
    later(steps * 0.09 + 0.02, function () {
      f.x = tx;
      flash('#000', 0.9); state.invert = 0.14; shake(18);
      burst(tx, ty, '#ff2d2d', 30, 340);
      for (let b = 0; b < 8; b++) {
        const a = (b / 8) * TAU + rand(-0.2, 0.2);
        addFx({ type: 'lightning', pts: [{ x: tx, y: ty }, { x: tx + Math.cos(a) * rand(70, 130), y: ty + Math.sin(a) * rand(70, 130) }], life: 0.4, core: '#000', glow: '#ff2d2d', update: (x) => { x.flicker = Math.random() < 0.6; } });
      }
      for (let r = 0; r < 3; r++) ring(tx, ty, 70 + r * 40, '#ff2d2d', 0.5, 6);
      damage(e, 26, { color: '#ff2d2d', pierce: true });
      kanji('黒閃', tx, ty - 50, '#ff5c5c', 0.9, 80);
    });
    log('สุคุนะ ประกายทมิฬ! 黒閃');
  }};

  /* ===== Sukuna 4. 竈・開 (Fuga) ===== */
  SKILLS.skSukunaFuga = { cd: 6, name: '竈・開', cast: function (f, e) {
    cutin('cutinFuga1', 0.55, 'rgba(255,120,40,0.35)', '竈・開', '#ffd23c');
    later(0.3, function () { cutin('cutinFuga2', 0.7, 'rgba(255,180,60,0.4)'); });
    sfx('fugaChant', { vol: 1 });
    const cx = e.x, cy = e.y - 70;
    addFx({ type: 'target', x: cx, y: cy, life: 0.9, color: '#ffd23c', size: 80, update: (x) => { x.ring = (x.age * 3) % 1; } });
    later(0.85, function () {
      sfx('fugaBoom', { vol: 1 });
      flash('#ff8a3c', 0.7); shake(16);
      const ang = Math.atan2(cy - (f.y - 90), cx - f.x);
      projectiles.push({ x: f.x, y: f.y - 90, vx: Math.cos(ang) * 620, vy: Math.sin(ang) * 620, side: 'sukuna', r: 16, life: 2, dead: false, kind: 'fire' });
      burst(cx, cy, '#ff8a3c', 30, 340);
      for (let r = 0; r < 4; r++) ring(cx, cy, 60 + r * 35, '#ffd23c', 0.6, 6);
      damage(e, 20, { color: '#ff8a3c', pierce: true });
      const fc = addFx({ type: 'firecloud', x: cx, y: cy, life: 4.5, size: 90, update: (x) => { x.alpha = x.age < 0.4 ? x.age / 0.4 : Math.max(0, 1 - (x.age - 3) / 1.5); } });
      fc.enemySide = e.side;
      for (let k = 0; k < 4; k++) later(0.6 + k * 0.7, function () {
        if (dist(cx, cy, e.x, e.y - 70) < 110) { burst(e.x + rand(-20, 20), e.y - 70 + rand(-20, 20), '#ff8a3c', 5, 140); damage(e, 4, { color: '#ff8a3c' }); }
      });
    });
    log('สุคุนะ เปิดเตาพลาย! 竈・開 — ศรเพลิงระเบิด!');
  }};

  /* ===== Sukuna 5. 反転術式 (Reversed Cursed Technique) ===== */
  SKILLS.skSukunaRct = { cd: 9, name: '反転術式', cast: function (f) {
    sfx('rct', { vol: 1 });
    const cx = f.x, cy = f.y - 60;
    addFx({ type: 'spotlight', x: cx, y: GY, life: 1.8, color: '#1a1a2e', size: 120, update: (x) => { x.alpha = x.age < 0.4 ? x.age / 0.4 : Math.max(0, 1 - (x.age - 1.2) / 0.6); } });
    for (let i = 0; i < 4; i++) later(i * 0.14, function () { ring(cx, cy, 50 + i * 34, '#ffffff', 0.8, 3); });
    for (let s = 0; s < 16; s++) (function () { later(rand(0, 0.8), function () { addFx({ type: 'spark', x: cx + rand(-40, 40), y: cy + rand(-10, 30), vx: rand(-20, 20), vy: -rand(60, 130), life: rand(0.6, 1.1), size: rand(2, 5), color: '#ffffff', grav: -40 }); }); })();
    kanji('反転', cx, cy - 60, '#ffffff', 1.2, 90);
    later(0.5, function () { heal(f, 30); clearEnemyFx(f, ['knife', 'iceprism']); log('สุคุนะ เร่งฟื้นฟูเลือดด้วยไสยเวทย้อนกลับ! 反転術式'); });
  }};

  /* ===== Sukuna 6. 魔虚羅の法輪 (Mahoraga Wheel) ===== */
  SKILLS.skSukunaWheel = { cd: 8, name: '魔虚羅の法輪', cast: function (f, e) {
    sfx('fight', { vol: 0.8 }); sfx('slashes', { delay: 0.3, vol: 0.7 });
    const cx = f.x, cy = f.y - 150;
    const wh = addFx({ type: 'wheel', x: cx, y: cy, life: 5, color: '#ffd23c', size: 90, update: (x) => { x.rot = x.age * 2.2; } });
    wh.enemySide = e.side;
    f.wheelBuff = Math.max(f.wheelBuff, 5);
    clearEnemyFx(f, ['knife', 'iceprism', 'firecloud']);
    kanji('魔虚羅', cx, cy - 40, '#ffd23c', 1.2, 70);
    for (let i = 0; i < 14; i++) { const a = rand(0, TAU); addFx({ type: 'spark', x: cx, y: cy, vx: Math.cos(a) * rand(80, 200), vy: Math.sin(a) * rand(80, 200), life: rand(0.4, 0.8), size: rand(2, 4), color: '#ffd23c' }); }
    later(0.35, function () {
      const ang = Math.atan2(e.y - 70 - cy, e.x - cx);
      projectiles.push({ x: cx, y: cy, vx: Math.cos(ang) * 430, vy: Math.sin(ang) * 430, side: 'sukuna', r: 18, life: 2, dead: false, kind: 'gold' });
      sfx('slashes', { vol: 0.8 });
    });
    log('สุคุนะ ร่าย魔虚羅の法輪! ปรับตัว ลดดาเมจ + คลื่นดาบสวน');
  }};

  /* ===== Sukuna 7. 神武解 & 穿血 (Kamutoke + Piercing Blood) ===== */
  SKILLS.skSukunaKamutoke = { cd: 7, name: '神武解 & 穿血', cast: function (f, e) {
    sfx('slashes', { vol: 0.9 });
    const sx = f.x + f.face * 30, sy = f.y - 90;
    const tx = e.x, ty = e.y - 70;
    const ang = Math.atan2(ty - sy, tx - sx);
    spawnBeam(sx, sy, ang, f, e, '#ff2d4d', 0);
    kanji('穿血', (sx + tx) / 2, ty - 70, '#ff2d4d', 1.0, 70);
    const cx = f.x, cy = f.y - 150;
    for (let i = 0; i < 5; i++) later(0.25 + i * 0.18, function () {
      const px = e.x + rand(-50, 50);
      spawnLightning(cx, cy, px, e.y - 80, '#bff0ff', '#7ad7ff');
      flash('#bff0ff', 0.35); shake(8); sfx('fight', { vol: 0.55 });
      burst(px, e.y - 70, '#7ad7ff', 10, 240);
      damage(e, 9, { color: '#7ad7ff' });
    });
    later(0.9, function () { damage(e, 14, { color: '#ff2d4d' }); });
    log('สุคุนะ ยิงเจาะโลหิต + วัชระสายฟ้าเฮอัน! 神武解 & 穿血');
  }};

  /* ===== Sukuna 8. 世界を断つ斬撃 (World-Cutting Slash) ===== */
  SKILLS.skSukunaWorldSlash = { cd: 12, name: '世界を断つ斬撃', cast: function (f, e) {
    cutin('cutinHeian', 1.1, 'rgba(255,60,60,0.45)', '竈・伏魔・御廚子', '#ff8a5c');
    sfx('shrineOpen', { vol: 1 }); sfx('slashes', { delay: 0.5, vol: 0.9 });
    const cx = LOGICAL_W / 2, cy = GY - 150;
    ['龍鱗', '反発', '番いの流星'].forEach((t, i) => later(0.35 + i * 0.45, function () { kanji(t, cx, cy - 30 - i * 10, '#ff5c5c', 0.9, 80); }));
    later(1.5, function () {
      state.worldCut = { active: true, t: 1.3, intensity: 1 };
      flash('#fff', 1); shake(26); sfx('fight', { vol: 1 });
      kanji('断', cx, cy, '#ff2d2d', 1.4, 200);
      damage(e, 48, { color: '#ff2d2d', pierce: true });
      clearEnemyFx(e, ['domainbg', 'crosslines', 'firecloud', 'iceprism', 'knife']);
      log('สุคุนะ ผ่าโลก! 世界を断つ斬撃 — 龍鱗·反発·番いの流星!');
    });
  }};

  /* ---------------- AI (auto battle) ---------------- */
  const AI_SKILLS = {
    sukuna: ['skSukunaWeb', 'skSukunaBlackFlash', 'skSukunaFuga', 'skSukunaRct', 'skSukunaDomain', 'skSukunaWheel', 'skSukunaKamutoke', 'skSukunaWorldSlash'],
    dio: ['skDioMuda', 'skDioKnives', 'skDioEyeBeam', 'skDioTimeStop', 'skDioFreeze', 'skDioRoller', 'skDioThunder', 'skDioOverwrite'],
  };
  function aiUpdate(f, e, dt) {
    if (f.stun > 0 || state.paused || state.over) return;
    const desired = 130;
    const d = dist(f.x, f.y, e.x, e.y);
    if (d > desired + 24) {
      const dir = e.x > f.x ? 1 : -1;
      f.tx = clamp(e.x - dir * desired, ARENA.x + 64, ARENA.x + ARENA.w - 64);
      f.x = lerp(f.x, f.tx, dt * 2.2);
      f.face = dir;
    } else {
      f.x = lerp(f.x, f.tx, dt * 1.5);
    }
    if (curHp(f) < curMax(f) * 0.35) {
      const healId = f.side === 'sukuna' ? 'skSukunaRct' : 'skDioFreeze';
      if (f.cd[healId] <= 0) { castSkill(healId, f); return; }
    }
    f.aiTimer -= dt;
    if (f.aiTimer <= 0) {
      f.aiTimer = rand(1.0, 2.2);
      const pool = AI_SKILLS[f.side].filter((id) => f.cd[id] <= 0);
      if (pool.length && d < 340) castSkill(pick(pool), f);
    }
    f.ballTimer -= dt;
    if (f.ballTimer <= 0 && d < 400) { f.ballTimer = rand(0.7, 1.4); fireBall(f, e.x, e.y - 70); }
  }

  /* ---------------- Manual play (player controls Sukuna) ---------------- */
  function playerUpdate(f, e, dt) {
    if (f.stun > 0 || state.paused || state.over) return;
    playerAtkCd = Math.max(0, playerAtkCd - dt);
    playerFireCd = Math.max(0, playerFireCd - dt);
    const left = keysDown.ArrowLeft || keysDown.a || keysDown.A || touchDown.left;
    const right = keysDown.ArrowRight || keysDown.d || keysDown.D || touchDown.right;
    const speed = 240;
    if (left) { f.x = clamp(f.x - speed * dt, ARENA.x + 56, ARENA.x + ARENA.w - 56); f.face = -1; }
    if (right) { f.x = clamp(f.x + speed * dt, ARENA.x + 56, ARENA.x + ARENA.w - 56); f.face = 1; }
    if (!left && !right) f.face = e.x >= f.x ? 1 : -1;
    // basic punch (J / 👊)
    const wantAtk = keysDown.j || keysDown.J || touchDown.atk;
    if (wantAtk && playerAtkCd <= 0) {
      playerAtkCd = 0.38;
      f.armThrust = 0.25;
      sfx('ballHit', { vol: 0.55, rate: 0.9 });
      const d = dist(f.x, f.y, e.x, e.y);
      if (d < 150) {
        burst(e.x - f.face * 30, e.y - 70, '#ffd23c', 10, 220);
        damage(e, 9 + f.form * 3, { color: '#ffd23c' });
        shake(5);
      } else {
        // whiff whoosh spark in facing direction
        burst(f.x + f.face * 60, f.y - 70, '#ffffff', 4, 120);
      }
    }
    // fire ball (K / 🔥)
    const wantFire = keysDown.k || keysDown.K || touchDown.fire;
    if (wantFire && playerFireCd <= 0) {
      playerFireCd = 0.55;
      fireBall(f, e.x, e.y - 70);
    }
  }

  /* ---------------- Cine mode ---------------- */
  let cineTimer = 0, cineQueue = [];
  function buildCine() {
    cineQueue = [];
    const q = (t, fn) => cineQueue.push({ t, fn });
    q(0.4, () => switchForm(S, 1));
    q(0.9, () => switchForm(D, 1));
    q(1.4, () => castSkill('skDioTimeStop', D));
    q(3.2, () => castSkill('skSukunaFuga', S));
    q(4.8, () => castSkill('skDioMuda', D));
    q(6.2, () => castSkill('skSukunaBlackFlash', S));
    q(7.6, () => castSkill('skDioKnives', D));
    q(9.2, () => castSkill('skSukunaDomain', S));
    q(11.2, () => castSkill('skDioRoller', D));
    q(12.8, () => switchForm(S, 2));
    q(13.4, () => switchForm(D, 2));
    q(14.0, () => castSkill('skSukunaWheel', S));
    q(15.6, () => castSkill('skDioFreeze', D));
    q(17.2, () => castSkill('skSukunaKamutoke', S));
    q(18.8, () => castSkill('skDioThunder', D));
    q(20.4, () => castSkill('skSukunaWeb', S));
    q(22.0, () => castSkill('skDioEyeBeam', D));
    q(23.6, () => castSkill('skSukunaRct', S));
    q(25.2, () => switchForm(S, 2));
    q(25.8, () => switchForm(D, 2));
    q(26.4, () => castSkill('skSukunaWorldSlash', S));
    q(29.0, () => castSkill('skDioOverwrite', D));
    q(31.6, () => castSkill('skDioMuda', D));
    q(33.2, () => castSkill('skSukunaBlackFlash', S));
    q(34.8, () => castSkill('skDioTimeStop', D));
    q(36.4, () => castSkill('skSukunaDomain', S));
    q(38.6, () => castSkill('skDioKnives', D));
    q(40.2, () => castSkill('skSukunaFuga', S));
    q(41.8, () => castSkill('skDioRoller', D));
    q(43.4, () => castSkill('skSukunaKamutoke', S));
    q(45.0, () => castSkill('skDioThunder', D));
    q(46.6, () => castSkill('skSukunaWheel', S));
    q(48.2, () => castSkill('skDioFreeze', D));
    q(49.8, () => castSkill('skSukunaRct', S));
    q(51.4, () => castSkill('skDioEyeBeam', D));
    q(53.0, () => castSkill('skSukunaWeb', S));
    q(55.0, () => switchForm(S, 2));
    q(55.6, () => switchForm(D, 2));
    q(56.2, () => castSkill('skSukunaWorldSlash', S));
    q(58.8, () => castSkill('skDioOverwrite', D));
    q(61.4, () => castSkill('skDioMuda', D));
    q(63.0, () => castSkill('skSukunaBlackFlash', S));
    q(64.6, () => castSkill('skDioTimeStop', D));
    q(66.2, () => castSkill('skSukunaDomain', S));
    q(68.4, () => castSkill('skDioKnives', D));
    q(70.0, () => castSkill('skSukunaFuga', S));
    q(71.6, () => castSkill('skDioRoller', D));
    q(73.2, () => castSkill('skSukunaKamutoke', S));
    q(74.8, () => castSkill('skDioThunder', D));
    q(76.4, () => castSkill('skSukunaWheel', S));
    q(78.0, () => castSkill('skDioFreeze', D));
    q(79.6, () => castSkill('skSukunaRct', S));
    q(81.2, () => castSkill('skDioEyeBeam', D));
    q(82.8, () => castSkill('skSukunaWeb', S));
  }

  /* ---------------- Update loop ---------------- */
  function tickCooldowns(dt) {
    [S, D].forEach((f) => {
      for (const k in f.cd) if (f.cd[k] > 0) f.cd[k] = Math.max(0, f.cd[k] - dt);
      if (f.wheelBuff > 0) f.wheelBuff = Math.max(0, f.wheelBuff - dt);
      if (f.stun > 0) f.stun = Math.max(0, f.stun - dt);
      if (f.transform > 0) f.transform = Math.max(0, f.transform - dt * 1.6);
      if (f.flash > 0) f.flash = Math.max(0, f.flash - dt);
    });
  }

  function update(dt) {
    if (!state.running || state.paused) return;
    if (state.shake > 0) state.shake = Math.max(0, state.shake - dt * 60);
    if (state.flash.a > 0) state.flash.a = Math.max(0, state.flash.a - dt * 3.2);
    if (state.invert > 0) state.invert = Math.max(0, state.invert - dt);
    if (state.timeStop && state.timeStop.active) {
      state.timeStop.t -= dt;
      if (state.timeStop.t <= 0) state.timeStop = null;
    }
    if (state.worldCut && state.worldCut.active) {
      state.worldCut.t -= dt;
      if (state.worldCut.t <= 0) state.worldCut = null;
    }

    if (state.mode === 'cine') {
      cineTimer += dt;
      while (cineQueue.length && cineQueue[0].t <= cineTimer) { const fn = cineQueue.shift().fn; fn(); }
    } else if (state.mode === 'manual') {
      playerUpdate(S, D, dt);
      aiUpdate(D, S, dt);
    } else {
      aiUpdate(S, D, dt);
      aiUpdate(D, S, dt);
    }

    S.bob += dt * 2; D.bob += dt * 2;
    tickTimers(dt);
    tickFx(dt);
    tickProjectiles(dt);
    tickCooldowns(dt);
    state.time += dt;
    updateHUD();
  }

  /* ---------------- Render ---------------- */
  function drawBg() {
    let dom = false, ts = false, wc = false;
    for (const e of fxList) {
      if (e.type === 'domainbg') dom = true;
      if (e.type === 'spotlight') dom = true;
    }
    if (state.timeStop && state.timeStop.active) ts = true;
    if (state.worldCut && state.worldCut.active) wc = true;

    if (wc) { ctx.fillStyle = '#05050a'; ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H); }
    else if (dom) {
      if (imgReady(IMGS.bgShrine)) { ctx.globalAlpha = 0.5; ctx.drawImage(IMGS.bgShrine, 0, 0, LOGICAL_W, LOGICAL_H); ctx.globalAlpha = 1; }
      ctx.fillStyle = 'rgba(20, 8, 16, 0.35)'; ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H);
    } else if (ts) { ctx.fillStyle = '#c7c3b6'; ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H); }
    else { ctx.fillStyle = '#f4f2ec'; ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H); }

    // arena floor + back wall
    ctx.fillStyle = 'rgba(0,0,0,0.06)';
    ctx.fillRect(0, GY - 6, LOGICAL_W, 10);
    // perspective floor
    const grad = ctx.createLinearGradient(0, GY, 0, LOGICAL_H);
    grad.addColorStop(0, 'rgba(60,55,70,0.18)');
    grad.addColorStop(1, 'rgba(30,28,40,0.4)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, GY, LOGICAL_W, LOGICAL_H - GY);
    // back wall lines
    ctx.strokeStyle = 'rgba(0,0,0,0.08)'; ctx.lineWidth = 1;
    for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.moveTo(0, 90 + i * 60); ctx.lineTo(LOGICAL_W, 90 + i * 60); ctx.stroke(); }
  }

  function drawFighter(f, isDio) {
    const def = f.forms[f.form].def;
    const frozen = state.timeStop && state.timeStop.active && !isDio;
    const bobY = Math.sin(f.bob) * 2;
    const x = f.x, y = f.y + bobY;

    // aura glow
    const glowR = f.r + 18 + (f.transform > 0 ? (1 - f.transform) * 30 : 0);
    const gg = ctx.createRadialGradient(x, y - 10, f.r * 0.5, x, y - 10, glowR + 20);
    gg.addColorStop(0, hexA(def.aura, 0.32));
    gg.addColorStop(1, hexA(def.aura, 0));
    ctx.fillStyle = gg;
    ctx.beginPath(); ctx.arc(x, y - 10, glowR + 20, 0, TAU); ctx.fill();

    // video-style aura ring (pale circle around the ball)
    const ringPulse = 1 + Math.sin(state.time * 3.2 + (isDio ? 1.7 : 0)) * 0.05;
    const auraR = (f.r + 15) * ringPulse;
    ctx.fillStyle = hexA(def.aura2, 0.10);
    ctx.beginPath(); ctx.arc(x, y - 10, auraR, 0, TAU); ctx.fill();
    ctx.strokeStyle = hexA(def.aura2, 0.7); ctx.lineWidth = 2.6;
    ctx.beginPath(); ctx.arc(x, y - 10, auraR, 0, TAU); ctx.stroke();

    // ground shadow
    ctx.fillStyle = 'rgba(0,0,0,0.25)';
    ctx.beginPath(); ctx.ellipse(x, GY + 4, f.r * 0.9, f.r * 0.3, 0, 0, TAU); ctx.fill();

    ctx.save();
    ctx.translate(x, y - 10);

    // stand arm for DIO
    if (isDio && !state.over) {
      ctx.save();
      ctx.strokeStyle = hexA(def.aura2, 0.8);
      ctx.lineWidth = 7; ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(f.face * 18, 0);
      ctx.lineTo(f.face * (38 + (f.armThrust > 0 ? 26 : 0)), -8);
      ctx.stroke();
      ctx.fillStyle = hexA(def.aura2, 0.9);
      ctx.beginPath(); ctx.arc(f.face * (40 + (f.armThrust > 0 ? 28 : 0)), -8, 9, 0, TAU); ctx.fill();
      ctx.restore();
    }

    // portrait circle
    ctx.save();
    ctx.beginPath(); ctx.arc(0, 0, f.r, 0, TAU); ctx.closePath(); ctx.clip();
    const raw = isDio ? IMGS[def.key] : IMGS[def.key];
    if (imgReady(raw)) {
      ctx.drawImage(raw, -f.r, -f.r, f.r * 2, f.r * 2);
    } else {
      ctx.fillStyle = def.aura; ctx.fillRect(-f.r, -f.r, f.r * 2, f.r * 2);
    }
    if (f.flash > 0) { ctx.fillStyle = 'rgba(255,255,255,0.48)'; ctx.fillRect(-f.r, -f.r, f.r * 2, f.r * 2); }
    ctx.restore();

    // ring border
    ctx.lineWidth = 3.6;
    ctx.strokeStyle = frozen ? '#5b5e66' : def.aura;
    ctx.beginPath(); ctx.arc(0, 0, f.r, 0, TAU); ctx.stroke();

    // form kanji above
    if (f.transform > 0) {
      ctx.globalAlpha = clamp(f.transform, 0, 1);
      ctx.font = `900 ${Math.round(30 * clamp(f.transform, 0, 1))}px serif`;
      ctx.textAlign = 'center';
      ctx.fillStyle = def.aura2;
      ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 6;
      ctx.fillText(def.kanji, 0, -f.r - 14);
      ctx.shadowBlur = 0;
      ctx.globalAlpha = 1;
    }

    // frozen halo
    if (frozen) {
      ctx.save(); ctx.translate(0, -f.r - 8); ctx.rotate(-0.18);
      ctx.strokeStyle = '#facc15'; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.ellipse(0, 0, 17, 5.5, 0, 0, TAU); ctx.stroke();
      ctx.restore();
    }
    ctx.restore();
  }

  function hexA(hex, a) {
    const h = hex.replace('#', '');
    const r = parseInt(h.substr(0, 2), 16), g = parseInt(h.substr(2, 2), 16), b = parseInt(h.substr(4, 2), 16);
    return `rgba(${r},${g},${b},${a})`;
  }

  function drawFx(e) {
    const a = clamp(e.age / e.life, 0, 1);
    const alpha = e.alpha != null ? e.alpha * (1 - a * 0.4) : (1 - a);
    ctx.save();
    switch (e.type) {
      case 'spark':
        ctx.globalAlpha = alpha; ctx.fillStyle = e.color;
        ctx.beginPath(); ctx.arc(e.x, e.y, e.size * (1 - a * 0.5), 0, TAU); ctx.fill();
        break;
      case 'ring':
        ctx.globalAlpha = alpha; ctx.strokeStyle = e.color; ctx.lineWidth = e.width;
        const rr = lerp(e.r0, e.r1, a);
        ctx.beginPath(); ctx.arc(e.x, e.y, rr, 0, TAU); ctx.stroke();
        break;
      case 'kanji':
        ctx.globalAlpha = alpha;
        ctx.font = `900 ${e.size}px serif`; ctx.textAlign = 'center';
        ctx.fillStyle = e.color;
        ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 8;
        ctx.fillText(e.text, e.x, e.y);
        break;
      case 'popup':
        ctx.globalAlpha = alpha;
        ctx.font = `900 ${e.size}px sans-serif`; ctx.textAlign = 'center';
        ctx.lineJoin = 'round'; ctx.strokeStyle = '#18181b'; ctx.lineWidth = 3.8;
        ctx.strokeText(e.text, e.x, e.y);
        ctx.fillStyle = e.color; ctx.fillText(e.text, e.x, e.y);
        break;
      case 'cutin': {
        const im = IMGS[e.imgKey];
        ctx.globalAlpha = Math.min(1, alpha * 1.6);
        // full-bleed backdrop (video: cut-in covers the whole arena)
        ctx.fillStyle = '#0b0b0f';
        ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H);
        ctx.save();
        ctx.translate(LOGICAL_W / 2, LOGICAL_H / 2);
        ctx.scale(e.scale || 1, e.scale || 1);
        if (imgReady(im)) {
          const iw = im.naturalWidth || 512, ih = im.naturalHeight || 512;
          const sc = Math.max(LOGICAL_W / iw, LOGICAL_H / ih);
          const dw = iw * sc, dh = ih * sc;
          ctx.drawImage(im, -dw / 2, -dh / 2, dw, dh);
          if (e.tint) { ctx.globalAlpha = Math.min(1, alpha * 1.6) * 0.45; ctx.fillStyle = e.tint; ctx.fillRect(-dw / 2, -dh / 2, dw, dh); ctx.globalAlpha = Math.min(1, alpha * 1.6); }
        } else {
          ctx.fillStyle = '#171a22'; ctx.fillRect(-LOGICAL_W / 2, -LOGICAL_H / 2, LOGICAL_W, LOGICAL_H);
        }
        ctx.restore();
        // big manga-style shout text (ザ・ワールド！ / 領域展開 / ドグシャア…)
        if (e.text) {
          const pop = Math.min(1, (e.age || 0) / 0.16);
          ctx.save();
          ctx.translate(LOGICAL_W / 2, LOGICAL_H * 0.8);
          ctx.rotate(-0.05);
          ctx.scale(0.55 + 0.45 * pop, 0.55 + 0.45 * pop);
          ctx.globalAlpha = Math.min(1, alpha * 2);
          ctx.font = '900 52px serif';
          ctx.textAlign = 'center';
          ctx.lineJoin = 'round';
          ctx.strokeStyle = '#000'; ctx.lineWidth = 11; ctx.strokeText(e.text, 0, 0);
          ctx.strokeStyle = '#fff'; ctx.lineWidth = 5; ctx.strokeText(e.text, 0, 0);
          ctx.fillStyle = e.tcolor; ctx.fillText(e.text, 0, 0);
          ctx.restore();
        }
        break;
      }
      case 'clock':
        ctx.globalAlpha = alpha; ctx.translate(e.x, e.y); ctx.rotate(e.rot || 0);
        ctx.strokeStyle = e.color; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(0, 0, e.size * 0.7, 0, TAU); ctx.stroke();
        for (let i = 0; i < 12; i++) { const ang = (i / 12) * TAU; ctx.beginPath(); ctx.moveTo(Math.cos(ang) * e.size * 0.55, Math.sin(ang) * e.size * 0.55); ctx.lineTo(Math.cos(ang) * e.size * 0.68, Math.sin(ang) * e.size * 0.68); ctx.stroke(); }
        ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(-0.4) * e.size * 0.45, Math.sin(-0.4) * e.size * 0.45); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(1.6) * e.size * 0.6, Math.sin(1.6) * e.size * 0.6); ctx.stroke();
        break;
      case 'standarm':
        ctx.globalAlpha = alpha;
        ctx.strokeStyle = e.color; ctx.lineWidth = 8; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(e.x, e.y); ctx.lineTo(e.x + e.reach * (S.side === 'dio' ? -1 : 1), e.y - 6); ctx.stroke();
        ctx.fillStyle = e.color;
        ctx.beginPath(); ctx.arc(e.x + e.reach * (S.side === 'dio' ? -1 : 1), e.y - 6, 10, 0, TAU); ctx.fill();
        break;
      case 'knife': {
        if (e.launched) { e.x += e.vx * 0.016; e.y += e.vy * 0.016; if (e.update) e.update(); }
        ctx.globalAlpha = alpha; ctx.translate(e.x, e.y); ctx.rotate(e.rot);
        ctx.strokeStyle = '#14161c'; ctx.fillStyle = '#262932'; ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.arc(-14, 0, 2.2, 0, TAU); ctx.stroke();
        ctx.fillRect(-12, -2, 7, 4); ctx.strokeRect(-12, -2, 7, 4);
        ctx.fillStyle = '#f1f5f9';
        ctx.beginPath(); ctx.moveTo(-5, -3.4); ctx.lineTo(13, 0); ctx.lineTo(-5, 3.4); ctx.closePath(); ctx.fill(); ctx.stroke();
        break;
      }
      case 'iceprism': {
        ctx.globalAlpha = alpha * e.encase;
        ctx.translate(e.x, e.y);
        const sz = e.size * e.encase;
        ctx.strokeStyle = e.color; ctx.lineWidth = 3;
        for (let i = 0; i < 6; i++) { const ang = (i / 6) * TAU - Math.PI / 2; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(ang) * sz, Math.sin(ang) * sz); ctx.stroke(); }
        ctx.beginPath();
        for (let i = 0; i < 6; i++) { const ang = (i / 6) * TAU - Math.PI / 2; const px = Math.cos(ang) * sz, py = Math.sin(ang) * sz; if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py); }
        ctx.closePath(); ctx.stroke();
        break;
      }
      case 'orb':
        ctx.globalAlpha = alpha; ctx.fillStyle = e.color;
        ctx.shadowColor = e.color; ctx.shadowBlur = 10;
        ctx.beginPath(); ctx.arc(e.x, e.y, e.size, 0, TAU); ctx.fill();
        break;
      case 'roller': {
        const im = IMGS.roadRoller;
        ctx.globalAlpha = alpha;
        if (imgReady(im)) ctx.drawImage(im, e.x - 90, e.y - 45, 180, 90);
        else { ctx.fillStyle = '#444'; ctx.fillRect(e.x - 90, e.y - 45, 180, 90); }
        break;
      }
      case 'silhouette': {
        const im = IMGS[e.imgKey];
        ctx.globalAlpha = alpha;
        if (imgReady(im)) ctx.drawImage(im, e.x - 110, e.y - 60, 220, 120);
        break;
      }
      case 'sigil':
        ctx.globalAlpha = alpha; ctx.translate(e.x, e.y); ctx.rotate(e.rot || 0);
        ctx.strokeStyle = e.color; ctx.lineWidth = 3;
        for (let i = 0; i < 8; i++) { const ang = (i / 8) * TAU; ctx.beginPath(); ctx.moveTo(Math.cos(ang) * e.size * 0.4, Math.sin(ang) * e.size * 0.4); ctx.lineTo(Math.cos(ang) * e.size, Math.sin(ang) * e.size); ctx.stroke(); }
        ctx.beginPath(); ctx.arc(0, 0, e.size * 0.5, 0, TAU); ctx.stroke();
        break;
      case 'lightning': {
        ctx.globalAlpha = alpha * (e.flicker ? 1 : 0.5);
        ctx.strokeStyle = e.glow; ctx.lineWidth = 8; ctx.shadowColor = e.glow; ctx.shadowBlur = 16;
        ctx.beginPath(); ctx.moveTo(e.pts[0].x, e.pts[0].y); for (let i = 1; i < e.pts.length; i++) ctx.lineTo(e.pts[i].x, e.pts[i].y); ctx.stroke();
        ctx.strokeStyle = e.core; ctx.lineWidth = 3; ctx.stroke();
        break;
      }
      case 'grid': {
        ctx.globalAlpha = alpha * 0.7; ctx.translate(e.x, e.y);
        ctx.strokeStyle = e.color; ctx.lineWidth = 1.5;
        const sz = e.size * e.warp;
        for (let i = -4; i <= 4; i++) {
          const off = i * sz * 0.14;
          ctx.beginPath(); ctx.moveTo(-sz + off, -sz); ctx.quadraticCurveTo(off, 0, -sz + off, sz); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(-sz, -sz + off); ctx.quadraticCurveTo(0, off, sz, -sz + off); ctx.stroke();
        }
        break;
      }
      case 'shard':
        ctx.globalAlpha = alpha; ctx.translate(e.x, e.y); ctx.rotate(e.rot);
        ctx.fillStyle = e.color;
        ctx.beginPath(); ctx.moveTo(0, -e.size); ctx.lineTo(e.size * 0.5, 0); ctx.lineTo(0, e.size); ctx.lineTo(-e.size * 0.5, 0); ctx.closePath(); ctx.fill();
        break;
      case 'domainbg': {
        if (imgReady(IMGS.bgShrine)) { ctx.globalAlpha = e.alpha; ctx.drawImage(IMGS.bgShrine, 0, 0, LOGICAL_W, LOGICAL_H); }
        const ta = clamp((e.alpha || 0) * 2.4, 0, 1);
        if (ta > 0) {
          ctx.globalAlpha = ta;
          ctx.textAlign = 'center';
          ctx.font = '900 50px serif';
          ctx.shadowColor = 'rgba(0,0,0,0.95)'; ctx.shadowBlur = 16;
          ctx.fillStyle = '#ffffff';
          ctx.fillText('伏魔御廚子', LOGICAL_W / 2, 98);
          ctx.shadowBlur = 0;
          ctx.font = '700 12px sans-serif';
          ctx.fillStyle = 'rgba(255,255,255,0.9)';
          ctx.fillText('M A L E V O L E N T   S H R I N E', LOGICAL_W / 2, 122);
        }
        break;
      }
      case 'crosslines': {
        for (let i = 0; i < e.lines.length; i++) {
          const L = e.lines[i];
          const fl = 0.5 + 0.5 * Math.sin(e.age * 30 + L.ph);
          ctx.globalAlpha = alpha * (0.30 + 0.35 * fl);
          ctx.strokeStyle = '#ff2b3a'; ctx.lineWidth = L.w + 3;
          ctx.beginPath(); ctx.moveTo(L.x1, L.y1); ctx.lineTo(L.x2, L.y2); ctx.stroke();
          ctx.globalAlpha = alpha * (0.55 + 0.45 * fl);
          ctx.lineWidth = L.w;
          ctx.beginPath(); ctx.moveTo(L.x1, L.y1); ctx.lineTo(L.x2, L.y2); ctx.stroke();
          ctx.globalAlpha = alpha * (0.35 + 0.5 * fl);
          ctx.strokeStyle = '#ffffff'; ctx.lineWidth = Math.max(0.8, L.w * 0.35);
          ctx.beginPath(); ctx.moveTo(L.x1, L.y1); ctx.lineTo(L.x2, L.y2); ctx.stroke();
        }
        break;
      }
      case 'firering':
        ctx.globalAlpha = alpha * 0.8; ctx.translate(e.x, e.y); ctx.rotate(e.rot || 0);
        ctx.strokeStyle = e.color; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.arc(0, 0, e.r, 0, TAU); ctx.stroke();
        for (let i = 0; i < 12; i++) { const ang = (i / 12) * TAU; ctx.beginPath(); ctx.moveTo(Math.cos(ang) * (e.r - 12), Math.sin(ang) * (e.r - 12)); ctx.lineTo(Math.cos(ang) * (e.r + 12), Math.sin(ang) * (e.r + 12)); ctx.stroke(); }
        break;
      case 'web': {
        ctx.globalAlpha = alpha * e.frac; ctx.translate(e.x, e.y);
        ctx.strokeStyle = e.color; ctx.lineWidth = 1.5;
        const sz = e.size * e.frac;
        for (let i = 0; i < 8; i++) { const ang = (i / 8) * TAU; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(ang) * sz, Math.sin(ang) * sz * 0.4); ctx.stroke(); }
        for (let r = 1; r <= 3; r++) { ctx.beginPath(); for (let i = 0; i <= 8; i++) { const ang = (i / 8) * TAU; const px = Math.cos(ang) * sz * r / 3, py = Math.sin(ang) * sz * 0.4 * r / 3; if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py); } ctx.stroke(); }
        break;
      }
      case 'slash':
        ctx.globalAlpha = alpha; ctx.translate(e.x, e.y); ctx.rotate(e.ang);
        ctx.strokeStyle = e.color; ctx.lineWidth = 4; ctx.shadowColor = e.color; ctx.shadowBlur = 8;
        ctx.beginPath(); ctx.arc(0, 0, e.size, -0.8, 0.8); ctx.stroke();
        break;
      case 'afterimage':
        ctx.globalAlpha = alpha * 0.5; ctx.fillStyle = e.color;
        ctx.beginPath(); ctx.arc(e.x, e.y, e.size, 0, TAU); ctx.fill();
        break;
      case 'spotlight': {
        ctx.globalAlpha = alpha;
        const rg = ctx.createRadialGradient(e.x, e.y, 20, e.x, e.y, e.size);
        rg.addColorStop(0, 'rgba(235,235,235,0.1)');
        rg.addColorStop(0.45, 'rgba(55,54,56,0.7)');
        rg.addColorStop(1, 'rgba(28,28,30,0.85)');
        ctx.fillStyle = rg; ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H);
        break;
      }
      case 'target':
        ctx.globalAlpha = alpha; ctx.translate(e.x, e.y);
        ctx.strokeStyle = e.color; ctx.lineWidth = 2;
        const rs = e.size * (1 + e.ring * 0.3);
        ctx.beginPath(); ctx.arc(0, 0, rs, 0, TAU); ctx.stroke();
        ctx.beginPath(); ctx.arc(0, 0, e.size, 0, TAU); ctx.stroke();
        for (let i = 0; i < 4; i++) { const ang = (i / 4) * TAU + Math.PI / 4; ctx.beginPath(); ctx.moveTo(Math.cos(ang) * rs * 0.6, Math.sin(ang) * rs * 0.6); ctx.lineTo(Math.cos(ang) * rs, Math.sin(ang) * rs); ctx.stroke(); }
        break;
      case 'beam':
        ctx.globalAlpha = alpha;
        ctx.strokeStyle = e.color; ctx.lineWidth = e.width; ctx.shadowColor = e.color; ctx.shadowBlur = 12;
        ctx.beginPath();
        for (let i = 0; i < e.trail.length; i++) { const p = e.trail[i]; if (i === 0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y); }
        ctx.stroke();
        ctx.beginPath(); ctx.arc(e.x, e.y, e.width * 1.2, 0, TAU); ctx.fillStyle = e.color; ctx.fill();
        break;
      case 'wheel':
        ctx.globalAlpha = alpha; ctx.translate(e.x, e.y); ctx.rotate(e.rot || 0);
        ctx.strokeStyle = e.color; ctx.lineWidth = 5;
        ctx.beginPath(); ctx.arc(0, 0, e.size, 0, TAU); ctx.stroke();
        for (let i = 0; i < 8; i++) { const ang = (i / 8) * TAU; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(ang) * e.size, Math.sin(ang) * e.size); ctx.stroke(); }
        for (let i = 0; i < 8; i++) { const ang = (i / 8) * TAU; ctx.fillStyle = e.color; ctx.beginPath(); ctx.arc(Math.cos(ang) * e.size, Math.sin(ang) * e.size, 6, 0, TAU); ctx.fill(); }
        break;
      case 'firecloud': {
        ctx.globalAlpha = alpha * e.alpha; ctx.translate(e.x, e.y);
        for (let i = 0; i < 5; i++) {
          const ox = rand(-e.size * 0.6, e.size * 0.6), oy = rand(-e.size * 0.3, e.size * 0.3);
          const rg = ctx.createRadialGradient(ox, oy, 4, ox, oy, e.size * 0.4);
          rg.addColorStop(0, 'rgba(255,220,120,0.9)');
          rg.addColorStop(0.5, 'rgba(255,140,60,0.7)');
          rg.addColorStop(1, 'rgba(255,80,30,0)');
          ctx.fillStyle = rg;
          ctx.beginPath(); ctx.arc(ox, oy, e.size * 0.4, 0, TAU); ctx.fill();
        }
        break;
      }
    }
    ctx.restore();
  }

  function drawProjectile(p) {
    ctx.save();
    if (p.kind === 'fire') {
      ctx.fillStyle = '#ff8a3c'; ctx.shadowColor = '#ff8a3c'; ctx.shadowBlur = 16;
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, TAU); ctx.fill();
      ctx.fillStyle = '#ffd23c'; ctx.beginPath(); ctx.arc(p.x, p.y, p.r * 0.5, 0, TAU); ctx.fill();
    } else if (p.kind === 'gold') {
      ctx.fillStyle = '#ffd23c'; ctx.shadowColor = '#ffd23c'; ctx.shadowBlur = 14;
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.stroke();
    } else {
      const col = p.side === 'sukuna' ? '#ff8a5c' : '#9d7bff';
      ctx.fillStyle = col; ctx.shadowColor = col; ctx.shadowBlur = 12;
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, TAU); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(p.x, p.y, p.r * 0.45, 0, TAU); ctx.fill();
    }
    ctx.restore();
  }

  function render() {
    ctx.save();
    if (state.shake > 0 && state.running && !state.paused) {
      const mag = state.shakeMag * (state.shake / 30);
      ctx.translate(rand(-mag, mag), rand(-mag, mag));
    }
    drawBg();

    // persistent fx (behind fighters)
    for (const e of fxList) if (e.z === 'back') drawFx(e);

    drawFighter(S, false);
    // roller drawn between
    for (const e of fxList) if (e.type === 'roller' || e.type === 'silhouette') drawFx(e);
    drawFighter(D, true);

    for (const e of fxList) if (e.z !== 'back' && e.type !== 'roller' && e.type !== 'silhouette') drawFx(e);
    for (const p of projectiles) drawProjectile(p);

    // time-stop negative sphere
    if (state.timeStop && state.timeStop.active) {
      const r = 240 + Math.sin(state.time * 4) * 8;
      const ts = state.timeStop;
      const rg = ctx.createRadialGradient(ts.x, ts.y, r * 0.3, ts.x, ts.y, r);
      rg.addColorStop(0, hexA(ts.form3 ? '#ffd23c' : '#8f6bff', 0.55));
      rg.addColorStop(0.8, hexA(ts.form3 ? '#fff3c4' : '#c9b6ff', 0.3));
      rg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = rg;
      ctx.beginPath(); ctx.arc(ts.x, ts.y, r, 0, TAU); ctx.fill();
    }

    // world cut split
    if (state.worldCut && state.worldCut.active) {
      const p = 1 - state.worldCut.t / 1.3;
      ctx.save();
      ctx.fillStyle = 'rgba(0,0,0,' + (0.4 * (1 - p)) + ')';
      ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H);
      ctx.strokeStyle = hexA('#ff2d2d', 0.8);
      ctx.lineWidth = 6 + Math.sin(state.time * 20) * 2;
      ctx.shadowColor = '#ff2d2d'; ctx.shadowBlur = 20;
      ctx.beginPath();
      ctx.moveTo(0, lerp(80, 430, p));
      ctx.lineTo(LOGICAL_W, lerp(430, 80, p));
      ctx.stroke();
      ctx.restore();
    }

    // fight banner
    if (state.running && state.time < 1.2) {
      const p = state.time / 1.2;
      ctx.save();
      ctx.globalAlpha = 1 - p;
      ctx.save();
      ctx.translate(LOGICAL_W / 2, LOGICAL_H / 2);
      ctx.rotate(-0.05);
      ctx.font = '900 58px serif'; ctx.textAlign = 'center';
      ctx.lineJoin = 'round';
      ctx.strokeStyle = '#14161d'; ctx.lineWidth = 11;
      ctx.strokeText('FIGHT!', 0, 0);
      ctx.fillStyle = '#ffd23c';
      ctx.fillText('FIGHT!', 0, 0);
      ctx.restore();
      ctx.restore();
    }

    ctx.restore();

    // full-screen flash + invert
    if (state.flash.a > 0) {
      ctx.save();
      ctx.globalAlpha = state.flash.a;
      ctx.fillStyle = state.flash.color;
      ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H);
      ctx.restore();
    }
    if (state.invert > 0) {
      ctx.save();
      ctx.globalCompositeOperation = 'difference';
      ctx.globalAlpha = state.invert * 2;
      ctx.fillStyle = '#fff';
      ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H);
      ctx.restore();
    }
  }

  /* ---------------- HUD ---------------- */
  const el = (id) => document.getElementById(id);
  const hudNameS = el('hudNameSukuna'), pipsS = el('pipsSukuna');
  const hpDmgS = el('hpDmgSukuna'), hpFillS = el('hpFillSukuna'), hpTxtS = el('hpTxtSukuna');
  const lineFill = el('sukunaLineFill');
  const hudNameD = el('hudNameDio'), pipsD = el('pipsDio');
  const hpDmgD = el('hpDmgDio'), hpFillD = el('hpFillDio'), hpTxtD = el('hpTxtDio');
  const dioGauge = el('dioGaugeFill');
  const timerEl = el('bfTimer');

  function updateHUD() {
    // Sukuna
    const sd = S.forms[S.form].def;
    hudNameS.textContent = sd.name;
    hpFillS.style.width = clamp(curHp(S) / curMax(S) * 100, 0, 100) + '%';
    hpDmgS.style.width = (100 - clamp(curHp(S) / curMax(S) * 100, 0, 100)) + '%';
    hpTxtS.textContent = Math.max(0, Math.round(curHp(S))) + ' / ' + curMax(S);
    hpFillS.className = 'bf-hp-fill' + (S.form >= 2 ? ' form-2-sukuna' : '') + (S.form === 2 ? ' form-3-sukuna' : '');
    updatePips(pipsS, S.form);
    lineFill.style.width = (20 + S.form * 25) + '%';

    // DIO
    const dd = D.forms[D.form].def;
    hudNameD.textContent = dd.name;
    hpFillD.style.width = clamp(curHp(D) / curMax(D) * 100, 0, 100) + '%';
    hpDmgD.style.width = (100 - clamp(curHp(D) / curMax(D) * 100, 0, 100)) + '%';
    hpTxtD.textContent = Math.max(0, Math.round(curHp(D))) + ' / ' + curMax(D);
    hpFillD.className = 'bf-hp-fill' + (D.form >= 2 ? ' form-2-dio' : '') + (D.form === 2 ? ' form-3-dio' : '');
    updatePips(pipsD, D.form);
    dioGauge.style.width = (30 + D.form * 25) + '%';

    // timer
    const t = state.time;
    const mm = String(Math.floor(t / 60)).padStart(2, '0');
    const ss = String(Math.floor(t % 60)).padStart(2, '0');
    timerEl.textContent = mm + ':' + ss;
  }
  function updatePips(container, form) {
    if (!container) return;
    const pips = container.querySelectorAll('.bf-pip');
    pips.forEach((p, i) => p.classList.toggle('active', i <= form));
  }

  function log(msg) {
    const box = el('bfLog');
    if (!box) return;
    box.innerHTML = '<div>' + msg + '</div>';
  }

  function showEnd() {
    const card = el('bfStageCard');
    if (!card) return;
    setTimeout(() => {
      const win = state.winner;
      log('🏆 จบศึก! ผู้ชนะ: ' + (win.side === 'sukuna' ? 'สุคุนะ' : 'ดิโอ') + ' (' + (win.side === 'sukuna' ? '3 ร่างเฮอัน' : '3 ร่างเหนือสวรรค์') + ')');
    }, 1200);
  }

  /* ---------------- UI wiring ---------------- */
  const btnStart = el('bfStartBtn'), introOverlay = el('bfIntroOverlay');
  const btnFree = el('btnModeFree'), btnCine = el('btnModeCine'), btnManual = el('btnModeManual');
  const MODE_LABELS = { free: 'สู้อัตโนมัติ', manual: 'เล่นเอง', cine: 'ไฮไลท์' };
  function syncModeButtons() {
    btnFree && btnFree.classList.toggle('is-active', state.mode === 'free');
    btnManual && btnManual.classList.toggle('is-active', state.mode === 'manual');
    btnCine && btnCine.classList.toggle('is-active', state.mode === 'cine');
    const bar = el('btnPause');
    if (bar) bar.title = 'โหมดปัจจุบัน: ' + (MODE_LABELS[state.mode] || state.mode);
    const hint = el('tcHint');
    if (hint) hint.textContent = state.mode === 'manual'
      ? 'โหมดเล่นเอง: ← → เดิน · J โจมตี · K ยิงลูกบอล · สกิลกดปุ่มด้านล่าง'
      : 'โหมด: ' + (MODE_LABELS[state.mode] || '') + ' — กด "เล่นเอง" เพื่อบังคับสุคุนะ';
  }
  const btnRestart = el('btnRestart'), btnPause = el('btnPause'), btnSandbox = el('btnSandbox');
  const rngS = el('rngSukunaHp'), lblS = el('lblSukunaHp');
  const rngD = el('rngDioHp'), lblD = el('lblDioHp');
  const rngV = el('rngVol'), lblV = el('lblVol');

  function startMatch() {
    // reset
    [S, D] = [makeFighter('sukuna', 168), makeFighter('dio', 344)];
    setFormMaxHp(S); setFormMaxHp(D);
    S.forms[0].hp = S.forms[0].maxHp;
    D.forms[0].hp = D.forms[0].maxHp;
    fxList.length = 0; projectiles.length = 0; timers.length = 0;
    state.running = true; state.paused = false; state.over = false; state.winner = null;
    state.time = 0; state.shake = 0; state.flash.a = 0; state.invert = 0;
    state.timeStop = null; state.worldCut = null;
    if (introOverlay) introOverlay.style.display = 'none';
    if (btnStart) btnStart.textContent = '▶ สู้ต่อ (FIGHT)';
    if (state.mode === 'cine') { cineTimer = 0; buildCine(); }
    sfx('fight', { vol: 1 });
    log('⚔️ ศึก 3 ร่างเริ่มแล้ว! เมื่อเลือดหมดจะวิวัฒนาการอัตโนมัติ 1 ➔ 2 ➔ 3');
    updateHUD(); updateSkillButtons();
  }

  if (btnStart) btnStart.addEventListener('click', () => {
    try { initAudio().catch(function () {}); } catch (err) {}
    startMatch();
  });

  btnFree && btnFree.addEventListener('click', () => {
    state.mode = 'free'; syncModeButtons();
    log('โหมด: สู้อัตโนมัติตามคลิป (AI ใช้สกิล + วิวัฒนาการ 1 ➔ 2 ➔ 3)');
  });
  btnManual && btnManual.addEventListener('click', () => {
    state.mode = 'manual'; syncModeButtons();
    log('🎮 โหมดเล่นเอง: บังคับสุคุนะด้วย ← → เดิน, J โจมตี, K ยิงลูกบอล (ดิโอเป็น AI)');
  });
  btnCine && btnCine.addEventListener('click', () => {
    state.mode = 'cine'; syncModeButtons();
    log('โหมด: ไฮไลท์โชว์เคส (เรียงฉากสกิลต่อเนื่อง)');
    if (state.running) { cineTimer = 0; buildCine(); }
  });
  btnRestart && btnRestart.addEventListener('click', () => {
    try { initAudio().catch(function () {}); } catch (err) {}
    startMatch();
  });
  btnPause && btnPause.addEventListener('click', () => {
    if (!state.running) return;
    state.paused = !state.paused;
    btnPause.textContent = state.paused ? '▶ เล่นต่อ' : '⏸ พักเกม';
  });
  btnSandbox && btnSandbox.addEventListener('click', () => {
    state.sandbox = !state.sandbox;
    btnSandbox.textContent = state.sandbox ? '♾️ เลือดอมตะ: เปิด' : '♾️ เลือดอมตะ: ปิด';
  });

  // HP sliders
  rngS && rngS.addEventListener('input', () => { SUKUNA_BASE_HP = +rngS.value; lblS.textContent = rngS.value; setFormMaxHp(S); updateHUD(); });
  rngD && rngD.addEventListener('input', () => { DIO_BASE_HP = +rngD.value; lblD.textContent = rngD.value; setFormMaxHp(D); updateHUD(); });
  rngV && rngV.addEventListener('input', () => {
    lblV.textContent = rngV.value + '%';
    if (masterGain) masterGain.gain.value = +rngV.value / 100;
  });

  // form tabs (read current S/D at click time, so restart works)
  function bindTabs(containerId, side) {
    const c = el(containerId);
    if (!c) return;
    c.querySelectorAll('[data-form]').forEach((btn) => {
      const handler = (ev) => {
        ev.preventDefault();
        switchForm(side === 'sukuna' ? S : D, +btn.dataset.form);
      };
      btn.addEventListener('click', handler);
    });
  }
  bindTabs('tabsDio', 'dio');
  bindTabs('tabsSukuna', 'sukuna');

  // skill buttons — click + touch (mobile)
  const SKILL_IDS = [
    'skDioTimeStop', 'skDioMuda', 'skDioKnives', 'skDioEyeBeam', 'skDioFreeze', 'skDioRoller', 'skDioThunder', 'skDioOverwrite',
    'skSukunaDomain', 'skSukunaWeb', 'skSukunaBlackFlash', 'skSukunaFuga', 'skSukunaRct', 'skSukunaWheel', 'skSukunaKamutoke', 'skSukunaWorldSlash',
  ];
  const fighterOf = (id) => (id.indexOf('skDio') === 0 ? D : S);
  SKILL_IDS.forEach((id) => {
    const b = el(id);
    if (!b) return;
    const handler = (ev) => { ev.preventDefault(); castSkill(id, fighterOf(id)); };
    b.addEventListener('click', handler);
    b.addEventListener('touchstart', handler, { passive: false });
  });

  function updateSkillButtons() {
    SKILL_IDS.forEach((id) => {
      const b = el(id);
      if (!b) return;
      const f = fighterOf(id);
      const cd = f.cd[id] || 0;
      b.style.opacity = cd > 0 ? '0.45' : '1';
    });
  }

  // keyboard hotkeys (desktop)
  const KEYMAP = {
    '1': 'skDioTimeStop', '2': 'skDioMuda', '3': 'skDioKnives', '4': 'skDioEyeBeam',
    'q': 'skDioFreeze', 'Q': 'skDioFreeze',
    'w': 'skDioRoller', 'W': 'skDioRoller',
    'e': 'skDioThunder', 'E': 'skDioThunder',
    'r': 'skDioOverwrite', 'R': 'skDioOverwrite',
    '5': 'skSukunaDomain', '6': 'skSukunaWeb', '7': 'skSukunaBlackFlash', '8': 'skSukunaFuga',
    't': 'skSukunaRct', 'T': 'skSukunaRct',
    'y': 'skSukunaWheel', 'Y': 'skSukunaWheel',
    'u': 'skSukunaKamutoke', 'U': 'skSukunaKamutoke',
    'i': 'skSukunaWorldSlash', 'I': 'skSukunaWorldSlash',
  };
  window.addEventListener('keydown', (e) => {
    keysDown[e.key] = true;
    if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', ' '].includes(e.key)) e.preventDefault();
    const id = KEYMAP[e.key];
    if (id) { e.preventDefault(); castSkill(id, fighterOf(id)); }
  });
  window.addEventListener('keyup', (e) => { keysDown[e.key] = false; });
  window.addEventListener('blur', () => { for (const k in keysDown) keysDown[k] = false; for (const t in touchDown) touchDown[t] = false; });

  /* touch controls (phone): hold to move / attack */
  function bindHold(id, prop) {
    const b = el(id);
    if (!b) return;
    const on = (ev) => { ev.preventDefault(); touchDown[prop] = true; b.classList.add('is-down'); initAudio(); };
    const off = (ev) => { if (ev) ev.preventDefault(); touchDown[prop] = false; b.classList.remove('is-down'); };
    b.addEventListener('touchstart', on, { passive: false });
    b.addEventListener('touchend', off);
    b.addEventListener('touchcancel', off);
    b.addEventListener('mousedown', on);
    b.addEventListener('mouseup', off);
    b.addEventListener('mouseleave', off);
  }
  bindHold('tcLeft', 'left');
  bindHold('tcRight', 'right');
  bindHold('tcAtk', 'atk');
  bindHold('tcFire', 'fire');

  /* install as app (PWA) + download game files to device */
  let deferredPrompt = null;
  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredPrompt = e;
    const bi = el('btnInstall');
    if (bi) bi.classList.add('is-active');
  });
  const btnInstall = el('btnInstall');
  btnInstall && btnInstall.addEventListener('click', async () => {
    if (deferredPrompt) {
      deferredPrompt.prompt();
      try { await deferredPrompt.userChoice; } catch (err) {}
      deferredPrompt = null;
      return;
    }
    alert('📱 วิธีติดตั้ง:\n\n• iPhone/iPad: กดปุ่มแชร์ ➜ "เพิ่มไปยังหน้าจอหลัก"\n• Android (Chrome): เมนู ⋮ ➜ "เพิ่มไปยังหน้าจอหลัก" / "ติดตั้งแอป"\n• Windows/Mac (Chrome/Edge): ไอคอนติดตั้ง 📥 ที่แถบที่อยู่ หรือเมนู ⋮ ➜ "ติดตั้ง Ball Fight Arena"\n\nเกมจะเล่นออฟไลน์ได้และมีไอคอนเป็นของตัวเอง');
  });
  const btnDownload = el('btnDownload');
  btnDownload && btnDownload.addEventListener('click', async () => {
    btnDownload.disabled = true;
    btnDownload.textContent = '⏳ กำลังเตรียมไฟล์...';
    try {
      const res = await fetch('ball-fight-zip.json', { cache: 'no-store' });
      if (!res.ok) throw new Error('manifest missing');
      const files = await res.json();
      const zipFiles = {};
      const loads = files.map(async (p) => {
        const r = await fetch(p, { cache: 'force-cache' });
        if (!r.ok) throw new Error(p);
        zipFiles[p] = await r.arrayBuffer();
      });
      await Promise.all(loads);
      if (typeof JSZip === 'undefined') throw new Error('JSZip not loaded');
      const zip = new JSZip();
      for (const p in zipFiles) zip.file(p.replace(/^\.?\//, ''), zipFiles[p]);
      zip.file('README.txt', 'Ball Fight Arena — สุคุนะ vs ดิโอ\nวิธีเล่น: เปิด index.html ด้วยเบราว์เซอร์ (แนะนำ Chrome)\nรองรับมือถือและคอม ติดตั้งเป็นแอปได้จากเบราว์เซอร์\n');
      const blob = await zip.generateAsync({ type: 'blob' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'ball-fight-arena.zip';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      log('📥 โหลด ball-fight-arena.zip สำเร็จ — แตกไฟล์แล้วเปิด index.html เพื่อเล่นออฟไลน์');
    } catch (err) {
      console.warn(err);
      alert('โหลดไฟล์ไม่สำเร็จ กรุณาลองใหม่ หรือใช้ปุ่ม "ติดตั้งเป็นแอป" แทน');
    } finally {
      btnDownload.disabled = false;
      btnDownload.textContent = '📥 โหลดเกมลงเครื่อง (ZIP)';
    }
  });
  const btnFs = el('btnFullscreen');
  btnFs && btnFs.addEventListener('click', () => {
    const card = document.querySelector('.bf-stage-card');
    if (!document.fullscreenElement) { (card.requestFullscreen || card.webkitRequestFullscreen || function(){}).call(card); }
    else document.exitFullscreen();
  });

  /* ---------------- Main loop ---------------- */
  let last = performance.now();
  function frame(now) {
    const dt = Math.min(0.08, (now - last) / 1000);
    last = now;
    try { update(dt); render(); } catch (err) { console.error(err); }
    requestAnimationFrame(frame);
  }

  // debug probe (used by automated tests)
  window.__bfDebug = function () {
    return { running: state.running, paused: state.paused, over: state.over, time: state.time, mode: state.mode,
             timeStop: !!(state.timeStop && state.timeStop.active), timers: timers.length,
             hpS: curHp(S), hpD: curHp(D), fx: fxList.length };
  };

  // boot
  setFormMaxHp(S); setFormMaxHp(D);
  S.forms[0].hp = S.forms[0].maxHp;
  D.forms[0].hp = D.forms[0].maxHp;
  updateHUD(); updateSkillButtons(); syncModeButtons();
  requestAnimationFrame(frame);
})();
