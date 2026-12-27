// THE FILM: ¿Qué harías si te persigue un cocodrilo?  Every visual is a pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, Ch = globalThis.Ch, S = globalThis.SCORE, Studio = globalThis.Studio, Subs = globalThis.Subs, UI = globalThis.UI;
  const { ev, L, DURATION } = S;
  const { clamp, lerp, ease, pulse } = U;
  const W = G.W, H = G.H, SAFE = G.SAFE;
  const CX = SAFE.x + SAFE.w / 2; // horizontal centre of the safe area (the right edge is covered by buttons)
  const GROUND = 1340;

  // ---------------- "3D" look: soft volume on characters, depth of field, light, grade ----------------
  const pool = []; let pi = 0;
  function layer(ctx) {
    const cw = ctx.canvas.width, ch = ctx.canvas.height;
    let c = pool[pi]; if (!c) { c = document.createElement('canvas'); pool[pi] = c; } pi++;
    if (c.width !== cw || c.height !== ch) { c.width = cw; c.height = ch; }
    const x = c.getContext('2d');
    x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none';
    x.clearRect(0, 0, cw, ch); return x;
  }
  const release = (n = 1) => { pi -= n; };
  // draw fn into a layer, shade its silhouette (light top-left, shadow bottom-right), drop a soft shadow
  function vol(ctx, fn, { d = 16, light = 'rgba(255,246,225,0.55)', dark = 'rgba(45,20,70,0.5)', drop = 0.32 } = {}) {
    const A = layer(ctx); A.setTransform(ctx.getTransform()); A.globalAlpha = ctx.globalAlpha; fn(A); A.setTransform(1, 0, 0, 1, 0, 0); A.globalAlpha = 1;
    const w = A.canvas.width, h = A.canvas.height, px = d * G.scale;
    for (const [col, dx, dy, b] of [[dark, -px, -px * 1.2, 1], [light, px * 0.6, px * 0.6, 0.6]]) {
      const S = layer(ctx);
      S.drawImage(A.canvas, 0, 0); S.globalCompositeOperation = 'source-in'; S.fillStyle = col; S.fillRect(0, 0, w, h);
      S.globalCompositeOperation = 'destination-out'; S.filter = `blur(${px * b}px)`; S.drawImage(A.canvas, dx, dy); S.filter = 'none';
      A.globalCompositeOperation = 'source-atop'; A.drawImage(S.canvas, 0, 0); A.globalCompositeOperation = 'source-over';
      release();
    }
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
    ctx.shadowColor = `rgba(20,10,30,${drop})`; ctx.shadowBlur = 34 * G.scale; ctx.shadowOffsetX = 10 * G.scale; ctx.shadowOffsetY = 22 * G.scale;
    ctx.drawImage(A.canvas, 0, 0); ctx.restore(); release();
  }
  // background layer drawn out of focus
  function blurred(ctx, fn, r = 6) {
    const B = layer(ctx); B.setTransform(ctx.getTransform()); fn(B); B.setTransform(1, 0, 0, 1, 0, 0);
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = `blur(${r * G.scale}px)`; ctx.drawImage(B.canvas, 0, 0); ctx.restore(); release();
  }
  const P3 = (ctx, o) => vol(ctx, (c) => Ch.person(c, o));
  
  // the channel's hero: brown hair, orange tee, khaki trousers
  const HERO = { skin: '#E9B48A', hair: '#5A3A22', hairStyle: 'short', outfit: 'tee', shirt: '#F07A2A', trim: '#C85A14', bottoms: 'pants', shorts: '#C9B48A', shoes: '#3B3B3B', build: 'regular' };
  globalThis.CAST = { heroe: HERO };

  let VO = null, SUBS = [];
  const wordT = (k, i) => { // the time word i of line k is said (from the voiceover, else spread evenly)
    const l = L[k];
    const line = VO && VO.lines && VO.lines.find((x) => Math.abs(x.t - l.at) < 0.05);
    if (line && line.words[i]) return line.words[i].t;
    const n = l.text.split(/\s+/).length;
    return l.at + (l.dur * i) / n;
  };

  // ---------------- the set: a riverbank ----------------
  const WATER = 1500; // water line on the left side
  function croc(ctx, o) {
    const { x, y, s = 1, open = 0, facing = 1, t = 0, tired = 0 } = o;
    vol(ctx, (c) => {
      c.save(); c.translate(x, y); c.scale(s * facing, s);
      const sway = Math.sin(t * 4) * 12 * (1 - tired);
      // tail
      G.poly(c, [[-180, -40], [-520, -10 + sway], [-180, 30]], { fill: '#4E8A3A', lw: 6, seed: 300 });
      // legs
      for (const [lx, ly] of [[-120, 40], [-40, 46], [90, 40], [170, 46]]) G.rrect(c, lx - 18, ly - 10, 36, 50, 14, { fill: '#3F7430', lw: 5, seed: 301 + lx });
      // body
      G.shape(c, G.ellPts(0, 0, 230, 70), { fill: '#5C9C44', lw: 6, seed: 305 });
      // back bumps
      for (let i = -4; i <= 4; i++) G.poly(c, [[i * 44 - 16, -58], [i * 44, -86], [i * 44 + 16, -58]], { fill: '#3F7430', lw: 4, seed: 310 + i });
      // head: lower jaw
      c.save(); c.translate(210, 0);
      G.rrect(c, 0, 0, 230, 46, 20, { fill: '#C8D99A', lw: 5, seed: 320 });
      // upper jaw rotates open
      c.save(); c.rotate(-open * 0.55);
      G.rrect(c, 0, -56, 250, 60, 24, { fill: '#5C9C44', lw: 6, seed: 321 });
      for (let i = 0; i < 7; i++) G.poly(c, [[30 + i * 30, 4], [42 + i * 30, 26], [54 + i * 30, 4]], { fill: '#FFFFFF', lw: 3, seed: 330 + i });
      G.ellipse(c, 236, -40, 8, 6, { fill: '#1E2A14', lw: 0, seed: 340 });
      c.restore();
      // eye bump
      G.ellipse(c, 30, -70, 30, 26, { fill: '#5C9C44', lw: 5, seed: 341 });
      G.ellipse(c, 34, -74, 16, 14 * (1 - tired * 0.7), { fill: '#FFD23F', lw: 3, seed: 342 });
      G.ellipse(c, 34, -74, 4, 11 * (1 - tired * 0.7), { fill: '#111', lw: 0, seed: 343 });
      c.restore();
      c.restore();
    }, { d: 12, drop: 0.3 });
  }
  function bank(ctx, t, { dim = 0 } = {}) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#7FC8F0'); g.addColorStop(0.5, '#BFE6F5'); g.addColorStop(1, '#BFE6F5');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    blurred(ctx, (c) => {
      for (let i = 0; i < 6; i++) { const x = 60 + i * 200; G.rrect(c, x - 14, 700, 28, 300, 10, { fill: '#6B4A2A', lw: 0, seed: 350 + i }); G.ellipse(c, x, 680, 120, 90, { fill: '#3E8A3A', lw: 0, seed: 360 + i }); }
      G.poly(c, [[-40, 980], [W + 40, 940], [W + 40, 1100], [-40, 1100]], { fill: '#5FA048', lw: 0, seed: 370 });
    }, 6);
    // sand bank
    G.poly(ctx, [[-40, 1060], [W + 40, 1020], [W + 40, H + 40], [-40, H + 40]], { fill: '#D9BE84', lw: 4, seed: 380 });
    // the river in front (bottom)
    const wy = WATER;
    G.poly(ctx, [[-40, wy], [W + 40, wy + 40], [W + 40, H + 40], [-40, H + 40]], { fill: '#3E8FB8', lw: 4, seed: 381 });
    for (let i = 0; i < 6; i++) { const y = wy + 70 + i * 60; const x = ((i * 200 + t * 60) % (W + 300)) - 150; G.line(ctx, [[x, y], [x + 120, y - 10], [x + 240, y]], { color: 'rgba(255,255,255,0.45)', lw: 5, seed: 390 + i }); }
    if (dim) { ctx.fillStyle = `rgba(10,20,10,${dim})`; ctx.fillRect(0, 0, W, H); }
  }
  function headline(ctx, t, t0, text, { color = '#FFD23F', size = 92, y = SAFE.y + 90, sub, subColor = '#FFFFFF', t1 = 1e9 } = {}) {
    if (t < t0 || t > t1) return;
    const p = ease.outBack(clamp((t - t0) / 0.3), 2.5);
    const lines = text.split('\n');
    ctx.save(); ctx.translate(CX, y); ctx.scale(p, p);
    lines.forEach((ln, i) => G.text(ctx, ln, 0, i * size * 1.05, { size, fam: 'Inter', weight: 900, color, stroke: '#111', strokeW: size * 0.16, align: 'center', boil: 0 }));
    if (sub) G.text(ctx, sub, 0, lines.length * size * 1.05 + 10, { size: size * 0.62, fam: 'Inter', weight: 900, color: subColor, stroke: '#111', strokeW: size * 0.09, align: 'center', boil: 0 });
    ctx.restore();
  }
  function stamp(ctx, t, t0, word) {
    if (t < t0) return;
    const a = t - t0;
    const k = a < 0.12 ? lerp(2.2, 1, ease.outQuad(a / 0.12)) : 1;
    ctx.save(); ctx.translate(CX, 840); ctx.scale(k, k); ctx.rotate(-0.12);
    ctx.globalAlpha = clamp(a / 0.05);
    G.line(ctx, [[-230, -230], [230, 230]], { color: '#E02A2A', lw: 60, seed: 901 });
    G.line(ctx, [[230, -230], [-230, 230]], { color: '#E02A2A', lw: 60, seed: 902 });
    G.text(ctx, word, 0, 330, { size: 130, fam: 'Inter', weight: 900, color: '#E02A2A', stroke: '#FFFFFF', strokeW: 18, align: 'center', boil: 0 });
    ctx.restore();
  }

  // ---------------- scenes ----------------
  const HX = 760, HY = 1300;
  function sceneHook(ctx, t) {
    const hit = t >= ev.bite;
    ctx.save(); if (hit) { const sh = 12 * Math.exp(-(t - ev.bite) * 6); ctx.translate(U.noise1(t * 40, 1) * sh, U.noise1(t * 40, 2) * sh); }
    bank(ctx, t);
    const emerge = hit ? ease.outBack(clamp((t - ev.bite) / 0.5), 1.5) : 0;
    const snap = hit ? Math.max(0, Math.sin((t - ev.bite) * 6)) : 0;
    croc(ctx, { x: 300, y: lerp(1660, 1420, emerge), s: 1.1, open: hit ? 0.3 + 0.7 * snap : 0, t });
    const asking = t >= L.ask.at;
    P3(ctx, { x: HX, y: HY, s: 1.45, pose: 'stand', style: HERO, eyes: hit ? 'wide' : 'happy', brows: hit ? 'worried' : 'neutral', mouth: hit ? 'o' : 'smile', look: hit ? -0.6 : 0, sweat: hit ? 1 : 0, blush: hit ? 0.4 : 0 });
    ctx.restore();
    if (hit && t < ev.bite + 1.0) { const a = (t - ev.bite) / 1.0; G.text(ctx, '¡SPLASH!', 420, 1200 - 40 * a, { size: 110, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#1E5A8A', strokeW: 16, align: 'center', alpha: 1 - a * a, boil: 0 }); }
    if (asking) {
      const p = ease.outBack(clamp((t - wordT('ask', 2)) / 0.3), 3);
      ctx.save(); ctx.translate(CX, 900); ctx.rotate(-0.05); ctx.scale(p, p);
      G.rrect(ctx, -170, -55, 340, 110, 30, { fill: '#FFD23F', lw: 6, seed: 980 });
      G.text(ctx, '¡3 METROS!', 0, 22, { size: 60, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 });
      ctx.restore();
    }
    headline(ctx, t, L.hook.at, '¿QUÉ HARÍAS SI', { size: 84, t1: L.ask.at - 0.01, sub: 'TE PERSIGUE UN COCODRILO?', subColor: '#FFD23F' });
    headline(ctx, t, L.ask.at, '¿CORRES EN\nZIGZAG?', { size: 104 });
    if (t < ev.bite) headline(ctx, t, 0, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE PERSIGUE UN COCODRILO?', subColor: '#FFD23F' });
  }

  function sceneMovie(ctx, t) {
    const myth = t < L.error.at + 1.2;
    if (myth) {
      bank(ctx, t, { dim: 0.1 });
      const zz = Math.sin(t * 3.2);
      // dotted zigzag path
      ctx.save(); ctx.setLineDash([18, 18]); ctx.strokeStyle = 'rgba(255,255,255,0.8)'; ctx.lineWidth = 8; ctx.beginPath(); for (let i = 0; i <= 8; i++) { const yy = 1450 - i * 60; const xx = CX + (i % 2 ? 160 : -160); i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); } ctx.stroke(); ctx.restore();
      croc(ctx, { x: 200, y: 1560, s: 0.8, open: 0.4 + 0.3 * Math.sin(t * 6), t });
      P3(ctx, { x: CX + zz * 170, y: 1280, s: 1.35, pose: 'walk', walk: t * 2.6, style: HERO, eyes: 'wide', brows: 'worried', mouth: 'o', sweat: 0.8 });
      G.text(ctx, 'LO QUE TODOS CREEN', CX, 470, { size: 66, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 11, align: 'center', boil: 0 });
      [['NO SABE', 8], ['GIRAR', 10], ['¡Y SE CONFUNDE!', 13]].forEach(([w, wi], i) => {
        const tw = wordT('movie', wi);
        if (t >= tw) { const p = ease.outBack(clamp((t - tw) / 0.25), 3); ctx.save(); ctx.translate(CX, 600 + i * 90); ctx.rotate((i - 1) * 0.04); ctx.scale(p, p); G.text(ctx, w, 0, 0, { size: 60, fam: 'Inter', weight: 900, color: '#FFD23F', stroke: '#111', strokeW: 11, align: 'center', boil: 0 }); ctx.restore(); }
      });
      stamp(ctx, t, ev.stamp1, 'ERROR');
    } else {
      // two paths from the same start: zigzag (long, red) vs straight (short, green)
      ctx.fillStyle = '#E9D7A6'; ctx.fillRect(0, 0, W, H);
      const u = clamp((t - (L.error.at + 1.4)) / 2.5);
      const sy = 1420, ey = 620;
      const zig = (k) => { ctx.save(); ctx.strokeStyle = '#E02A2A'; ctx.lineWidth = 16; ctx.beginPath(); const n = 8; for (let i = 0; i <= n * k; i++) { const yy = sy - (sy - ey) * i / n; const xx = SAFE.x + 230 + (i % 2 ? 110 : -110); i ? ctx.lineTo(xx, yy) : ctx.moveTo(SAFE.x + 230, sy); } ctx.stroke(); ctx.restore(); };
      zig(ease.inOutCubic(u));
      ctx.save(); ctx.strokeStyle = '#1E9A4C'; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(SAFE.x + SAFE.w - 250, sy); ctx.lineTo(SAFE.x + SAFE.w - 250, sy - (sy - ey) * Math.min(1, ease.inOutCubic(u) * 1.6)); ctx.stroke(); ctx.restore();
      G.text(ctx, 'ZIGZAG', SAFE.x + 230, 1520, { size: 56, fam: 'Inter', weight: 900, color: '#E02A2A', align: 'center', boil: 0 });
      G.text(ctx, 'RECTO', SAFE.x + SAFE.w - 250, 1520, { size: 56, fam: 'Inter', weight: 900, color: '#1E9A4C', align: 'center', boil: 0 });
      if (u > 0.7) G.text(ctx, '¡LLEGAS ANTES!', SAFE.x + SAFE.w - 250, 560, { size: 50, fam: 'Inter', weight: 900, color: '#1E9A4C', stroke: '#FFF', strokeW: 8, align: 'center', boil: 0 });
      headline(ctx, t, L.error.at + 1.2, 'ES UN MITO', { size: 96, y: SAFE.y + 60, sub: 'EL ZIGZAG TE FRENA', subColor: '#FFB07A' });
    }
  }

  function sceneRope(ctx, t) {
    const no = t >= L.nope.at;
    bank(ctx, t, { dim: 0.08 });
    const near = ease.inOutCubic(clamp((t - ev.ropeIn) / 4));
    croc(ctx, { x: lerp(150, 330, near), y: 1450, s: 0.85, open: no ? 0.8 : 0.2, t });
    // hero playing dead, lying on the sand
    ctx.save(); ctx.translate(SAFE.x + SAFE.w - 40, 1330); ctx.rotate(-Math.PI / 2 + 0.05); ctx.translate(-(SAFE.x + SAFE.w - 40), -1330);
    P3(ctx, { x: SAFE.x + SAFE.w - 40, y: 1330, s: 1.1, pose: 'stand', style: HERO, eyes: no ? 'wide' : 'closed', mouth: no ? 'o' : 'flat', brows: 'worried' });
    ctx.restore();
    headline(ctx, t, L.rope.at, '¿HACERTE\nEL MUERTO?', { size: 100 });
    if (t >= ev.stamp2) stamp(ctx, t, ev.stamp2, 'TAMPOCO');
  }

  const STEPS = [
    { k: 's1', n: '1', title: 'CORRE RECTO', sub: 'lo más rápido posible' },
    { k: 's2', n: '2', title: 'LEJOS DEL AGUA', sub: 'ahí es más fuerte' },
    { k: 's3', n: '3', title: 'SI TE ATRAPA, PELEA', sub: 'ojos y hocico' },
    { k: 's4', n: '4', title: 'EVITA LA ORILLA', sub: 'en zonas con cocodrilos' },
  ];
  function icon(ctx, i, x, y, t) {
    if (i === 0) { G.line(ctx, [[x - 50, y], [x + 40, y]], { color: '#1E9A4C', lw: 12, seed: 540 }); G.poly(ctx, [[x + 62, y], [x + 32, y - 24], [x + 32, y + 24]], { fill: '#1E9A4C', lw: 0, seed: 541 }); }
    if (i === 1) { for (let k = 0; k < 2; k++) G.line(ctx, [[x - 50, y - 10 + k * 26], [x - 20, y - 22 + k * 26], [x + 10, y - 10 + k * 26], [x + 40, y - 22 + k * 26]], { color: '#3E8FB8', lw: 8, seed: 542 + k }); G.line(ctx, [[x - 50, y - 40], [x + 50, y + 40]], { color: '#E02A2A', lw: 8, seed: 544 }); }
    if (i === 2) { G.rrect(ctx, x - 34, y - 30, 68, 60, 18, { fill: '#E9B48A', lw: 5, seed: 545 }); for (let k = 0; k < 3; k++) G.line(ctx, [[x - 20 + k * 18, y - 30], [x - 20 + k * 18, y - 10]], { color: '#B8805A', lw: 4, seed: 546 + k }); }
    if (i === 3) { G.poly(ctx, [[x, y - 46], [x + 50, y + 36], [x - 50, y + 36]], { fill: '#FFD23F', lw: 5, seed: 549 }); G.text(ctx, '!', x, y + 26, { size: 56, weight: 900, color: '#111', align: 'center', boil: 0 }); }
  }
  function sceneSteps(ctx, t) {
    ctx.fillStyle = '#1E7A3C'; ctx.fillRect(0, 0, W, H);
    const slide = ease.outCubic(clamp((t - ev.rightIn) / 0.4));
    ctx.save(); ctx.translate(0, (1 - slide) * H);
    G.tornPaper(ctx, SAFE.x + 10, 370, SAFE.w - 20, 1010, { fill: '#FFF8E7', seed: 600 });
    G.text(ctx, 'LO CORRECTO', CX, 490, { size: 96, fam: 'Inter', weight: 900, color: '#1E7A3C', align: 'center', boil: 0 });
    STEPS.forEach((st, i) => {
      const t0 = ev.checks[i];
      if (t < t0) return;
      const p = ease.outBack(clamp((t - t0) / 0.3), 2.5);
      const y = 620 + i * 205;
      const active = t < (i < 3 ? ev.checks[i + 1] : ev.dryIn);
      ctx.save(); ctx.translate(SAFE.x + 90, y); ctx.scale(p, p);
      G.ellipse(ctx, 0, 0, 56, 56, { fill: active ? '#FFD23F' : '#1E7A3C', lw: 5, seed: 610 + i });
      G.text(ctx, st.n, 0, 22, { size: 64, weight: 900, color: active ? '#111' : '#FFF', align: 'center', boil: 0 });
      ctx.restore();
      ctx.save(); ctx.globalAlpha = clamp((t - t0) / 0.2);
      G.text(ctx, st.title, SAFE.x + 170, y + 4, { size: st.title.length > 14 ? 50 : 62, fam: 'Inter', weight: 900, color: '#111', boil: 0 });
      G.text(ctx, st.sub, SAFE.x + 172, y + 62, { size: 40, fam: 'Inter', weight: 600, color: '#555', boil: 0 });
      ctx.restore();
      ctx.save(); ctx.translate(SAFE.x + SAFE.w - 110, y + 20); ctx.scale(1.0, 1.0); icon(ctx, i, 0, 0, t); ctx.restore();
    });
    ctx.restore();
  }

  function sceneDry(ctx, t) {
    const n = t >= L.never.at;
    if (!n) {
      bank(ctx, t);
      // a tired croc turning back to the water
      const back = clamp((t - L.dry.at - 3.5) / 2.5);
      croc(ctx, { x: lerp(560, 360, back), y: lerp(1380, 1520, back), s: 0.9, facing: back > 0.05 ? -1 : 1, open: 0.25, t, tired: 1 });
      for (let i = 0; i < 3; i++) { const a = ((t * 0.7 + i / 3) % 1); G.text(ctx, 'z', 640 + i * 30 + a * 40, 1220 - a * 160, { size: 50 + i * 14, weight: 900, color: '#FFFFFF', stroke: '#1E5A8A', strokeW: 8, alpha: 1 - a, boil: 0 }); }
      headline(ctx, t, wordT('dry', 4), 'EN TIERRA', { size: 96, y: SAFE.y + 60, sub: 'SE CANSA RÁPIDO', subColor: '#FFFFFF' });
    } else {
      // only the eyes above the water: the real danger
      ctx.fillStyle = '#1D3A5A'; ctx.fillRect(0, 0, W, H);
      G.poly(ctx, [[-40, 1000], [W + 40, 1000], [W + 40, H + 40], [-40, H + 40]], { fill: '#2E6F94', lw: 0, seed: 700 });
      for (let i = 0; i < 6; i++) { const y = 1060 + i * 70; const x = ((i * 220 + t * 50) % (W + 300)) - 150; G.line(ctx, [[x, y], [x + 120, y - 10], [x + 240, y]], { color: 'rgba(255,255,255,0.3)', lw: 5, seed: 710 + i }); }
      const p = ease.outBack(clamp((t - L.never.at) / 0.4), 2);
      ctx.save(); ctx.translate(CX, 1000); ctx.scale(p, p);
      for (const dx of [-70, 70]) { G.ellipse(ctx, dx, 0, 48, 36, { fill: '#5C9C44', lw: 6, seed: 720 + dx }); G.ellipse(ctx, dx, -6, 26, 22, { fill: '#FFD23F', lw: 4, seed: 722 + dx }); G.ellipse(ctx, dx, -6, 6, 18, { fill: '#111', lw: 0, seed: 724 + dx }); }
      G.rrect(ctx, -40, 30, 280, 26, 13, { fill: '#5C9C44', lw: 5, seed: 726 });
      ctx.restore();
      headline(ctx, t, L.never.at, 'EL PELIGRO REAL', { size: 90, y: SAFE.y + 60, sub: 'ESTÁ EN EL AGUA', subColor: '#8FD3FF' });
    }
  }

  function sceneCta(ctx, t) {
    ctx.fillStyle = '#F07A2A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 20, r0: 0, r1: 1500, color: 'rgba(255,210,63,0.25)', lw: 70, spin: t * 0.2 });
    P3(ctx, { x: CX, y: 1520, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: VO ? Subs.mouth(VO, t, 'narrador') : 'grin', gesture: 'point', blush: 0.5 });
    headline(ctx, t, L.cta.at, '¿TÚ HABRÍAS\nHECHO ZIGZAG?', { size: 92, color: '#FFFFFF' });
    const p = ease.outBack(clamp((t - wordT('cta', 5)) / 0.35), 2.5);
    if (p > 0) { ctx.save(); ctx.translate(CX + 200, 760); ctx.scale(p, p); G.rrect(ctx, -190, -70, 380, 140, 40, { fill: '#FFFFFF', lw: 6, seed: 800 }); G.poly(ctx, [[-60, 66], [-110, 130], [-10, 66]], { fill: '#FFFFFF', lw: 6, seed: 801 }); G.text(ctx, 'COMENTA', 0, 22, { size: 62, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 }); ctx.restore(); }
  }

  // ---------------- the cut list ----------------
  function draw(ctx, t) {
    const loopBack = t >= L.loop.at + 1.2; // the last line plays over the opening shot, so the end flows into the start
    // a slow, always-moving camera (periodic over the film, so the last frame still matches the first)
    const ph = (2 * Math.PI * t) / DURATION;
    const zc = 1.035 + 0.03 * (1 - Math.cos(ph * 6)) / 2;
    ctx.save(); ctx.translate(W / 2 + 14 * Math.sin(ph * 5), H / 2 + 10 * Math.sin(ph * 7)); ctx.scale(zc, zc); ctx.translate(-W / 2, -H / 2);
    if (t < ev.movieIn) sceneHook(ctx, t);
    else if (t < ev.ropeIn) sceneMovie(ctx, t);
    else if (t < ev.rightIn) sceneRope(ctx, t);
    else if (t < ev.dryIn) sceneSteps(ctx, t);
    else if (t < ev.ctaIn) sceneDry(ctx, t);
    else if (!loopBack) sceneCta(ctx, t);
    else sceneHookLoop(ctx, t);
    ctx.restore();
    // cinematic key light from the top left, cool fill from the bottom right
    const kl = ctx.createRadialGradient(W * 0.2, H * 0.12, 0, W * 0.2, H * 0.12, H * 0.9);
    kl.addColorStop(0, 'rgba(255,236,200,0.35)'); kl.addColorStop(1, 'rgba(255,236,200,0)');
    const fl = ctx.createRadialGradient(W * 0.9, H * 0.95, 0, W * 0.9, H * 0.95, H * 0.7);
    fl.addColorStop(0, 'rgba(70,60,160,0.22)'); fl.addColorStop(1, 'rgba(70,60,160,0)');
    ctx.save(); ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = kl; ctx.fillRect(0, 0, W, H); ctx.fillStyle = fl; ctx.fillRect(0, 0, W, H); ctx.restore();
    // a quick white flash on every cut
    for (const c of [ev.bite, ev.movieIn, ev.ropeIn, ev.rightIn, ev.dryIn, ev.ctaIn, L.loop.at + 1.2]) { const a = t - c; if (a >= 0 && a < 0.15) { ctx.fillStyle = `rgba(255,255,255,${0.6 * (1 - a / 0.15)})`; ctx.fillRect(0, 0, W, H); } }
    Subs.draw(ctx, t, SUBS, { style: 'pop', size: 62, y: SAFE.y + SAFE.h - 30 });
  }
  // the end: the opening shot again, the snake creeping in, so the loop is seamless
  function sceneHookLoop(ctx, t) {
    bank(ctx, t);
    croc(ctx, { x: 300, y: 1660, s: 1.1, open: 0, t });
    P3(ctx, { x: HX, y: HY, s: 1.45, pose: 'stand', style: HERO, eyes: 'happy', brows: 'neutral', mouth: 'smile' });
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE PERSIGUE UN COCODRILO?', subColor: '#FFD23F' });
  }

  Studio.film({
    async init() {
      VO = await Studio.loadJSON('out/voice.json');
      SUBS = VO ? Subs.fromVoice(VO, { maxWords: 5, hold: 0.2 }) : [];
    },
    draw,
    fadeOut: 0, // the last frame must match the first one: no fade
    post: { paper: 0, vignette: 0.38, grain: 0.015 },
  });
  // colour grade + soft bloom on the finished frame
  Studio.afterFrame = (ctx) => {
    const c = ctx.canvas, L1 = layer(ctx); L1.drawImage(c, 0, 0);
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.filter = 'saturate(1.2) contrast(1.07)'; ctx.drawImage(L1.canvas, 0, 0);
    ctx.filter = `blur(${24 * G.scale}px) brightness(1.1)`; ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = 0.16; ctx.drawImage(L1.canvas, 0, 0);
    ctx.restore(); release();
  };
})();
