// THE FILM: ¿Qué harías si tu cuarto se llena de humo?  Every visual is a pure function of t.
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

  // ---------------- the set: a bedroom filling with smoke ----------------
  const DOORX = SAFE.x + SAFE.w - 250; // door on the right
  function smoke(ctx, t, depth, { alpha = 0.85 } = {}) { // a layer of smoke from the ceiling down to y=depth
    if (depth <= 0) return;
    ctx.save();
    const g = ctx.createLinearGradient(0, 0, 0, depth + 120);
    g.addColorStop(0, `rgba(55,55,62,${alpha})`); g.addColorStop(0.8, `rgba(90,90,98,${alpha * 0.85})`); g.addColorStop(1, 'rgba(110,110,118,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, depth + 120);
    // billows along the lower edge
    for (let i = 0; i < 9; i++) { const x = ((i * 157 + t * 40) % (W + 300)) - 150; const y = depth + Math.sin(t * 1.3 + i) * 18; ctx.fillStyle = `rgba(95,95,104,${alpha * 0.7})`; ctx.beginPath(); ctx.ellipse(x, y, 130, 60, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.restore();
  }
  function room(ctx, t, { smokeY = 600, glow = 0, fireIn = 0, dim = 0 } = {}) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#3E4A6B'); g.addColorStop(1, '#2A3352');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // wallpaper stripes
    ctx.save(); ctx.globalAlpha = 0.07; ctx.fillStyle = '#FFFFFF'; for (let x = 0; x < W; x += 90) ctx.fillRect(x, 0, 40, GROUND); ctx.restore();
    // window on the left, night outside
    G.rrect(ctx, SAFE.x + 30, 560, 260, 320, 12, { fill: '#0E1630', lw: 8, stroke: '#C9B48A', seed: 500 });
    G.line(ctx, [[SAFE.x + 160, 560], [SAFE.x + 160, 880]], { color: '#C9B48A', lw: 8, seed: 501 });
    G.ellipse(ctx, SAFE.x + 230, 620, 24, 24, { fill: '#F4E37A', lw: 0, seed: 502 });
    // the bed
    vol(ctx, (c) => {
      G.rrect(c, 40, GROUND - 230, 520, 200, 24, { fill: '#5B7BD5', lw: 6, seed: 510 });
      G.rrect(c, 60, GROUND - 270, 160, 70, 30, { fill: '#F4F1E8', lw: 5, seed: 511 });
      G.rrect(c, 30, GROUND - 380, 36, 380, 12, { fill: '#8A5A3A', lw: 5, seed: 512 });
    }, { d: 10, drop: 0.25 });
    // the door, light/glow under it
    G.rrect(ctx, DOORX - 150, GROUND - 640, 300, 620, 10, { fill: '#9C6B44', lw: 7, seed: 520 });
    G.rrect(ctx, DOORX - 115, GROUND - 600, 230, 240, 8, { fill: 'rgba(0,0,0,0.12)', lw: 4, seed: 521 });
    G.rrect(ctx, DOORX - 115, GROUND - 330, 230, 270, 8, { fill: 'rgba(0,0,0,0.12)', lw: 4, seed: 522 });
    G.ellipse(ctx, DOORX - 110, GROUND - 330, 16, 16, { fill: '#E8C25A', lw: 4, seed: 523 });
    if (glow > 0) {
      const k = glow * (0.75 + 0.25 * Math.sin(t * 9));
      const gg = ctx.createRadialGradient(DOORX, GROUND - 20, 0, DOORX, GROUND - 20, 320);
      gg.addColorStop(0, `rgba(255,140,40,${0.85 * k})`); gg.addColorStop(1, 'rgba(255,90,20,0)');
      ctx.fillStyle = gg; ctx.fillRect(DOORX - 340, GROUND - 340, 680, 420);
      G.line(ctx, [[DOORX - 150, GROUND - 24], [DOORX + 150, GROUND - 24]], { color: `rgba(255,200,90,${k})`, lw: 8, seed: 524 });
      // smoke curling in under the door
      for (let i = 0; i < 4; i++) { const a = ((t * 0.6 + i / 4) % 1); ctx.fillStyle = `rgba(110,110,118,${0.5 * (1 - a)})`; ctx.beginPath(); ctx.ellipse(DOORX - 120 - a * 200, GROUND - 40 - a * 260, 50 + a * 70, 30 + a * 40, 0, 0, Math.PI * 2); ctx.fill(); }
    }
    // floor
    G.poly(ctx, [[-40, GROUND - 20], [W + 40, GROUND - 20], [W + 40, H + 40], [-40, H + 40]], { fill: '#6B4A33', lw: 4, seed: 530 });
    for (let i = 0; i < 6; i++) G.line(ctx, [[-40, GROUND + 40 + i * 90], [W + 40, GROUND + 40 + i * 90]], { color: 'rgba(0,0,0,0.18)', lw: 4, seed: 531 + i });
    if (fireIn > 0) { // the fire bursting in through the open door
      const k = fireIn;
      ctx.save(); ctx.globalCompositeOperation = 'screen';
      for (let i = 0; i < 7; i++) { const x = DOORX - 120 + i * 40; const hh = (260 + 160 * Math.sin(t * 8 + i * 1.7)) * k; const fg = ctx.createLinearGradient(0, GROUND - hh, 0, GROUND); fg.addColorStop(0, 'rgba(255,220,80,0)'); fg.addColorStop(0.4, 'rgba(255,150,40,0.9)'); fg.addColorStop(1, 'rgba(255,60,20,0.95)'); ctx.fillStyle = fg; ctx.beginPath(); ctx.moveTo(x - 50, GROUND); ctx.quadraticCurveTo(x - 30, GROUND - hh * 0.6, x, GROUND - hh); ctx.quadraticCurveTo(x + 30, GROUND - hh * 0.6, x + 50, GROUND); ctx.fill(); }
      ctx.restore();
    }
    smoke(ctx, t, smokeY);
    if (dim) { ctx.fillStyle = `rgba(10,10,20,${dim})`; ctx.fillRect(0, 0, W, H); }
  }
  // hero lying prone / crawling: rotate the standing figure onto the floor
  function crawler(ctx, x, y, s, t, extra = {}) {
    const crawl = Math.sin(t * 5);
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI / 2 - 0.1); ctx.translate(-x, -y);
    P3(ctx, { x, y, s, pose: 'stand', style: HERO, eyes: 'normal', brows: 'worried', mouth: 'flat', handR: [180, -380 + crawl * 40], handL: [-180, -380 - crawl * 40], ...extra });
    ctx.restore();
  }

  // big headline at the top of the safe area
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
  const HX = 520;
  function sceneHook(ctx, t) {
    const hit = t >= ev.bite;
    const sm = hit ? 380 + 260 * ease.outCubic(clamp((t - ev.bite) / 3)) : 380;
    ctx.save(); if (hit) { const sh = 12 * Math.exp(-(t - ev.bite) * 6); ctx.translate(U.noise1(t * 40, 1) * sh, U.noise1(t * 40, 2) * sh); }
    room(ctx, t, { smokeY: sm, glow: t >= L.ask.at ? 1 : 0 });
    const asking = t >= L.ask.at;
    const cough = hit && !asking && Math.sin(t * 9) > 0.3;
    P3(ctx, { x: HX, y: GROUND + 10, s: 1.55, pose: 'stand', style: HERO, eyes: hit ? (cough ? 'closed' : 'wide') : 'tired', brows: hit ? 'worried' : 'neutral', mouth: hit ? (cough ? 'o' : 'wavy') : 'flat', look: asking ? 0.7 : 0, sweat: hit ? 0.8 : 0, handL: hit && !asking ? [-40, -520] : undefined });
    ctx.restore();
    if (hit && t < ev.bite + 1.0) {
      const a = (t - ev.bite) / 1.0;
      G.text(ctx, '¡COF, COF!', CX - 60, 1000 - 40 * a, { size: 110, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 16, align: 'center', alpha: 1 - a * a, boil: 0 });
    }
    if (asking) {
      const p = ease.outBack(clamp((t - wordT('ask', 2)) / 0.3), 3);
      ctx.save(); ctx.translate(DOORX, GROUND - 760); ctx.rotate(0.06); ctx.scale(p, p);
      G.rrect(ctx, -130, -55, 260, 110, 30, { fill: '#FF7A1F', lw: 6, seed: 980 });
      G.text(ctx, '¡FUEGO!', 0, 22, { size: 62, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 });
      ctx.restore();
    }
    headline(ctx, t, L.hook.at, '¿QUÉ HARÍAS SI', { size: 84, t1: L.ask.at - 0.01, sub: 'TU CUARTO SE LLENA DE HUMO?', subColor: '#FFD23F' });
    headline(ctx, t, L.ask.at, '¿ABRES LA\nPUERTA?', { size: 104 });
    if (t < ev.bite) headline(ctx, t, 0, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TU CUARTO SE LLENA DE HUMO?', subColor: '#FFD23F' });
  }

  function sceneMovie(ctx, t) {
    const myth = t < L.error.at + 1.2;
    if (myth) {
      room(ctx, t, { smokeY: 700, glow: 1, dim: 0.1 });
      const run = clamp((t - ev.movieIn) / 3.5);
      P3(ctx, { x: lerp(SAFE.x + 160, DOORX - 230, run), y: GROUND + 10, s: 1.55, pose: 'walk', walk: t * 2.4, style: HERO, eyes: 'wide', brows: 'worried', mouth: 'o', sweat: 0.8 });
      G.text(ctx, 'LO QUE TODOS HARÍAN', CX, 470, { size: 66, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 11, align: 'center', boil: 0 });
      [['¡PARARSE', 6], ['Y CORRER', 10], ['A LA PUERTA!', 13]].forEach(([w, wi], i) => {
        const tw = wordT('movie', wi);
        if (t >= tw) { const p = ease.outBack(clamp((t - tw) / 0.25), 3); ctx.save(); ctx.translate(CX, 1500 - 200 + i * 0); ctx.translate((i - 1) * 0, 0); ctx.restore(); ctx.save(); ctx.translate(CX + 60, 640 + i * 95); ctx.rotate((i - 1) * 0.05); ctx.scale(p, p); G.text(ctx, w, 0, 0, { size: 58, fam: 'Inter', weight: 900, color: '#FFD23F', stroke: '#111', strokeW: 11, align: 'center', boil: 0 }); ctx.restore(); }
      });
      stamp(ctx, t, ev.stamp1, 'ERROR');
    } else {
      // the truth: smoke on top, clean air below
      const u = ease.inOutCubic(clamp((t - (L.error.at + 1.4)) / 1.5));
      ctx.fillStyle = '#9FD3F2'; ctx.fillRect(0, 0, W, H);
      smoke(ctx, t, 960, { alpha: 0.95 });
      G.poly(ctx, [[-40, GROUND - 20], [W + 40, GROUND - 20], [W + 40, H + 40], [-40, H + 40]], { fill: '#6B4A33', lw: 4, seed: 530 });
      // standing: head in the smoke (red), crawling: in clean air (green)
      P3(ctx, { x: SAFE.x + 230, y: GROUND - 10, s: 1.35, pose: 'stand', style: HERO, eyes: 'closed', brows: 'worried', mouth: 'wavy' });
      G.ellipse(ctx, SAFE.x + 230, GROUND - 10 - 1.35 * 470, 120, 120, { fill: 'rgba(0,0,0,0)', lw: 0, seed: 1 });
      ctx.save(); ctx.strokeStyle = '#E02A2A'; ctx.lineWidth = 14; ctx.beginPath(); ctx.ellipse(SAFE.x + 230, GROUND - 10 - 1.35 * 440, 120, 120, 0, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
      if (u > 0) {
        ctx.save(); ctx.globalAlpha = u;
        crawler(ctx, CX - 20, GROUND - 75, 1.05, t, { eyes: 'normal', mouth: 'smile' });
        G.text(ctx, '✓', SAFE.x + SAFE.w - 120, GROUND - 260, { size: 150, weight: 900, color: '#1E9A4C', stroke: '#FFFFFF', strokeW: 14, align: 'center', boil: 0 });
        ctx.restore();
      }
      headline(ctx, t, L.error.at + 1.2, 'EL HUMO SUBE', { size: 96, y: SAFE.y + 60, sub: 'ABAJO EL AIRE ES MÁS LIMPIO', subColor: '#BFE6FF' });
    }
  }

  function sceneRope(ctx, t) {
    const no = t >= L.nope.at;
    const open = no ? ease.outCubic(clamp((t - L.nope.at) / 0.3)) : 0;
    ctx.save(); if (no) { const sh = 14 * Math.exp(-(t - L.nope.at) * 5); ctx.translate(U.noise1(t * 40, 1) * sh, U.noise1(t * 40, 2) * sh); }
    room(ctx, t, { smokeY: 700, glow: 1, fireIn: open });
    P3(ctx, { x: DOORX - 330, y: GROUND + 10, s: 1.55, pose: 'stand', style: HERO, eyes: no ? 'wide' : 'normal', brows: 'worried', mouth: no ? 'o' : 'flat', handR: [150, -310], sweat: no ? 1 : 0.4 });
    ctx.restore();
    headline(ctx, t, L.rope.at, '¿ABRIR PARA\nVER QUÉ PASA?', { size: 92 });
    if (t >= ev.stamp2) stamp(ctx, t, ev.stamp2, 'TAMPOCO');
  }

  const STEPS = [
    { k: 's1', n: '1', title: 'GATEA', sub: 'abajo hay aire limpio' },
    { k: 's2', n: '2', title: 'TOCA LA PUERTA', sub: 'con el dorso de la mano' },
    { k: 's3', n: '3', title: 'TAPA LA RENDIJA', sub: 'con una toalla o ropa' },
    { k: 's4', n: '4', title: 'PIDE AYUDA', sub: 'ventana y bomberos' },
  ];
  function icon(ctx, i, x, y, t) {
    if (i === 0) { G.rrect(ctx, x - 50, y - 6, 84, 26, 12, { fill: '#F07A2A', lw: 4, seed: 540 }); G.ellipse(ctx, x + 48, y + 2, 18, 18, { fill: '#E9B48A', lw: 4, seed: 541 }); G.line(ctx, [[x - 62, y + 34], [x + 66, y + 34]], { color: '#555', lw: 6, seed: 542 }); }
    if (i === 1) { G.rrect(ctx, x - 30, y - 50, 60, 100, 6, { fill: '#9C6B44', lw: 4, seed: 543 }); G.ellipse(ctx, x + 34, y, 22, 28, { fill: '#E9B48A', lw: 4, seed: 544 }); }
    if (i === 2) { G.rrect(ctx, x - 50, y - 50, 100, 80, 6, { fill: '#9C6B44', lw: 4, seed: 545 }); G.rrect(ctx, x - 60, y + 26, 120, 26, 10, { fill: '#5BB6E8', lw: 4, seed: 546 }); }
    if (i === 3) { G.rrect(ctx, x - 22, y - 40, 44, 80, 10, { fill: '#333', lw: 4, seed: 547 }); G.text(ctx, '116', x, y - 52, { size: 30, weight: 900, color: '#E02A2A', align: 'center', boil: 0 }); }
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
      G.text(ctx, st.title, SAFE.x + 170, y + 4, { size: st.title.length > 14 ? 52 : 62, fam: 'Inter', weight: 900, color: '#111', boil: 0 });
      G.text(ctx, st.sub, SAFE.x + 172, y + 62, { size: 40, fam: 'Inter', weight: 600, color: '#555', boil: 0 });
      ctx.restore();
      ctx.save(); ctx.translate(SAFE.x + SAFE.w - 120, y + 20); ctx.scale(1.05, 1.05); icon(ctx, i, 0, 0, t); ctx.restore();
    });
    ctx.restore();
  }

  function sceneDry(ctx, t) {
    const n = t >= L.never.at;
    ctx.fillStyle = n ? '#1D3A5A' : '#2E2A2A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 16, r0: 0, r1: 1400, color: n ? 'rgba(120,200,255,0.10)' : 'rgba(255,140,60,0.10)', lw: 80, spin: t * 0.15 });
    if (!n) {
      // a small flame vs a huge smoke cloud
      const p = ease.outBack(clamp((t - wordT('dry', 9)) / 0.4), 2);
      ctx.save(); ctx.translate(CX + 150, 1000); ctx.scale(0.6 + 0.4 * p, 0.6 + 0.4 * p);
      for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; ctx.fillStyle = 'rgba(85,85,95,0.95)'; ctx.beginPath(); ctx.ellipse(Math.cos(a) * 150, Math.sin(a) * 110, 170, 140, 0, 0, Math.PI * 2); ctx.fill(); }
      ctx.restore();
      ctx.save(); ctx.translate(SAFE.x + 170, 1180);
      const hh = 160 + 20 * Math.sin(t * 9); const fg = ctx.createLinearGradient(0, -hh, 0, 0); fg.addColorStop(0, '#FFE066'); fg.addColorStop(1, '#FF4A1C');
      ctx.fillStyle = fg; ctx.beginPath(); ctx.moveTo(-60, 0); ctx.quadraticCurveTo(-50, -hh * 0.6, 0, -hh); ctx.quadraticCurveTo(50, -hh * 0.6, 60, 0); ctx.fill();
      ctx.restore();
      headline(ctx, t, wordT('dry', 4), 'EL HUMO MATA MÁS', { size: 86, y: SAFE.y + 60, sub: 'QUE EL FUEGO', subColor: '#FFB07A' });
    } else {
      // the smoke detector, red light blinking
      const p = ease.outBack(clamp((t - L.never.at) / 0.35), 2.5);
      ctx.save(); ctx.translate(CX, 1000); ctx.scale(p, p);
      vol(ctx, (c) => { G.ellipse(c, 0, 0, 230, 230, { fill: '#F2F2EE', lw: 7, seed: 995 }); G.ellipse(c, 0, 0, 150, 150, { fill: '#E2E2DC', lw: 4, seed: 996 }); for (let i = 0; i < 6; i++) G.line(c, [[-90, -60 + i * 24], [90, -60 + i * 24]], { color: '#BDBDB5', lw: 6, seed: 997 + i }); });
      if (Math.sin(t * 8) > 0) G.ellipse(ctx, 150, -150, 22, 22, { fill: '#FF3B30', lw: 0, seed: 999 });
      ctx.restore();
      headline(ctx, t, L.never.at, 'NUNCA LE QUITES', { size: 86, y: SAFE.y + 60, sub: 'LAS PILAS AL DETECTOR', subColor: '#8FD3FF' });
    }
  }

  function sceneCta(ctx, t) {
    ctx.fillStyle = '#F07A2A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 20, r0: 0, r1: 1500, color: 'rgba(255,210,63,0.25)', lw: 70, spin: t * 0.2 });
    P3(ctx, { x: CX, y: 1520, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: VO ? Subs.mouth(VO, t, 'narrador') : 'grin', gesture: 'point', blush: 0.5 });
    headline(ctx, t, L.cta.at, '¿TÚ HABRÍAS\nABIERTO?', { size: 96, color: '#FFFFFF' });
    const p = ease.outBack(clamp((t - wordT('cta', 4)) / 0.35), 2.5);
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
    room(ctx, t, { smokeY: 380 });
    P3(ctx, { x: HX, y: GROUND + 10, s: 1.55, pose: 'stand', style: HERO, eyes: 'tired', brows: 'neutral', mouth: 'flat' });
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TU CUARTO SE LLENA DE HUMO?', subColor: '#FFD23F' });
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
