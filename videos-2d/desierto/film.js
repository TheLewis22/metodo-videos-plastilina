// THE FILM: ¿Qué harías si te pierdes en el desierto?  Every visual is a pure function of t.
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
  const snake = (ctx, o) => vol(ctx, (c) => snake2d(c, o), { d: o.s < 0.5 ? 4 : 14, drop: o.s < 0.5 ? 0.15 : 0.32 });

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

  // ---------------- props ----------------
  function snake2d(ctx, o) {
    const { x, y, s = 1, t, lunge = 0, open = 0, facing = -1, len = 520, seed = 5 } = o;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s);
    const pts = [];
    const n = 26;
    for (let i = 0; i <= n; i++) {
      const u = i / n; // 0 = tail, 1 = head
      const px = lerp(len, 0, u) - lunge * 160 * u * u;
      const py = Math.sin(u * 7 + t * 5) * 26 * (1 - u * 0.7) - lunge * 70 * u * u * (1 - u) * 4 - (u > 0.8 ? (u - 0.8) * 260 * (1 - lunge * 0.4) : 0);
      pts.push([px, py]);
    }
    G.limb(ctx, pts, { color: '#5FA33A', lw: 46, outline: '#1E2A14' });
    // diamonds along the back
    for (let i = 2; i < n - 3; i += 2) { const [px, py] = pts[i]; G.ellipse(ctx, px, py, 9, 6, { fill: '#2F6B22', lw: 0, seed: seed + i }); }
    const [hx, hy] = pts[n];
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(-0.25 - lunge * 0.3);
    // tongue
    if (open < 0.2 && Math.sin(t * 9) > 0.2) G.line(ctx, [[-30, 6], [-62, 6], [-72, -2], [-62, 6], [-72, 14]], { color: '#D8323C', lw: 4, seed: seed + 50 });
    // jaw
    const jaw = open * 0.9;
    ctx.save(); ctx.rotate(jaw * 0.6);
    G.shape(ctx, G.ellPts(-8, 12, 40, 16), { fill: '#4C8C2E', lw: 4, seed: seed + 60 });
    ctx.restore();
    if (open > 0.1) { // fangs
      G.poly(ctx, [[-36, -4], [-30, 26 * open], [-24, -4]], { fill: '#FFFFFF', lw: 3, seed: seed + 70 });
      G.poly(ctx, [[-14, -4], [-8, 26 * open], [-2, -4]], { fill: '#FFFFFF', lw: 3, seed: seed + 71 });
    }
    G.shape(ctx, G.ellPts(0, -6, 52, 30), { fill: '#6DB544', lw: 5, seed: seed + 80 });
    G.ellipse(ctx, 8, -20, 13, 13, { fill: '#FFE14D', lw: 3, seed: seed + 90 });
    G.ellipse(ctx, 8, -20, 3.5, 10, { fill: '#111', lw: 0, seed: seed + 91 });
    ctx.restore();
    ctx.restore();
  }

  function desert(ctx, t, { dim = 0 } = {}) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#FF9A3C'); g.addColorStop(0.45, '#FFD27A'); g.addColorStop(1, '#FFE3A3');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // the sun, pulsing
    const sr = 120 + 6 * Math.sin(t * 2);
    const sg = ctx.createRadialGradient(780, 470, 0, 780, 470, sr * 3);
    sg.addColorStop(0, 'rgba(255,250,220,0.9)'); sg.addColorStop(0.35, 'rgba(255,230,150,0.45)'); sg.addColorStop(1, 'rgba(255,230,150,0)');
    ctx.fillStyle = sg; ctx.fillRect(0, 0, W, H);
    G.ellipse(ctx, 780, 470, sr, sr, { fill: '#FFF6C8', lw: 0, seed: 290 });
    // far dunes, out of focus
    blurred(ctx, (c) => {
      G.poly(c, [[-40, GROUND - 180], [220, GROUND - 330], [520, GROUND - 210], [820, GROUND - 360], [W + 40, GROUND - 230], [W + 40, GROUND], [-40, GROUND]], { fill: '#E9A95A', lw: 0, seed: 300 });
      G.poly(c, [[-40, GROUND - 80], [300, GROUND - 200], [640, GROUND - 90], [W + 40, GROUND - 170], [W + 40, GROUND + 40], [-40, GROUND + 40]], { fill: '#F0BC6E', lw: 0, seed: 301 });
      // a far cactus
      G.rrect(c, 130, GROUND - 330, 34, 170, 16, { fill: '#5E8F4A', lw: 0, seed: 302 });
    }, 7);
    G.poly(ctx, [[-40, GROUND - 20], [W * 0.5, GROUND - 50], [W + 40, GROUND - 10], [W + 40, H + 40], [-40, H + 40]], { fill: '#F5CB85', lw: 4, seed: 330 });
    // ripples in the sand
    for (let i = 0; i < 6; i++) { const y = GROUND + 60 + i * 70; G.line(ctx, [[60 + (i % 2) * 120, y], [260 + (i % 2) * 120, y - 14], [460 + (i % 2) * 120, y]], { color: 'rgba(190,130,60,0.45)', lw: 5, seed: 340 + i }); }
    // heat shimmer
    ctx.save(); ctx.globalAlpha = 0.18; for (let i = 0; i < 4; i++) { const y = GROUND - 60 - i * 26; ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, y + Math.sin(t * 4 + i) * 6, W, 3); } ctx.restore();
    if (dim) { ctx.fillStyle = `rgba(60,20,0,${dim})`; ctx.fillRect(0, 0, W, H); }
  }
  // a plastic water bottle; level 0..1
  function bottle(ctx, x, y, s, level, t) {
    vol(ctx, (c) => {
      c.save(); c.translate(x, y); c.scale(s, s);
      G.rrect(c, -30, -70, 60, 140, 18, { fill: 'rgba(210,240,255,0.85)', lw: 4, seed: 950 });
      const lh = 128 * level;
      if (lh > 2) G.rrect(c, -24, 64 - lh, 48, lh, 12, { fill: '#4FB6FF', lw: 0, seed: 951 });
      G.rrect(c, -14, -92, 28, 24, 6, { fill: '#2D7FD0', lw: 4, seed: 952 });
      G.rrect(c, -30, -20, 60, 34, 4, { fill: '#FFFFFF', lw: 3, seed: 953 });
      c.restore();
    }, { d: 6, drop: 0.2 });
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
  // the hero holds the half-full bottle in his right hand (viewer's right)
  const HOLD = [150, -300];
  function heroWithBottle(ctx, o, level, t) {
    P3(ctx, { ...o, handR: HOLD });
    bottle(ctx, o.x + o.s * HOLD[0] + 10, o.y + o.s * HOLD[1] - 40, o.s * 0.75, level, t);
  }
  function sceneHook(ctx, t) {
    desert(ctx, t);
    const hit = t >= ev.bite;
    ctx.save(); const z = hit ? 1 + 0.12 * Math.exp(-(t - ev.bite) * 2) : 1; const sh = hit ? 12 * Math.exp(-(t - ev.bite) * 8) : 0; ctx.translate(440, GROUND); ctx.scale(z, z); ctx.translate(-440 + U.noise1(t * 40, 1) * sh, -GROUND + U.noise1(t * 40, 2) * sh);
    const asking = t >= L.ask.at;
    const sag = hit ? Math.min(1, (t - ev.bite) / 0.3) : 0;
    heroWithBottle(ctx, {
      x: 380, y: GROUND + 20 + sag * 12, s: 1.62, pose: 'stand', style: HERO,
      eyes: hit ? (asking ? 'wide' : 'tired') : 'normal', brows: hit ? 'worried' : 'neutral', mouth: hit ? (asking ? 'wavy' : 'open') : 'smile',
      look: asking ? 0.6 : 0.2, sweat: hit ? 1 : 0.4, blush: hit ? 0.6 : 0,
    }, 0.5, t);
    ctx.restore();
    if (hit && t < ev.bite + 0.9) {
      const a = (t - ev.bite) / 0.9;
      G.rays(ctx, 640, 520, { n: 14, r0: 60, r1: 60 + 160 * ease.outQuad(a), color: '#FFF2A8', lw: 12, alpha: 1 - a });
      G.text(ctx, '¡QUÉ CALOR!', 600, GROUND - 640 - 40 * a, { size: 110, fam: 'Inter', weight: 900, color: '#FF5A1F', stroke: '#111', strokeW: 16, align: 'center', alpha: 1 - a * a, boil: 0 });
    }
    if (asking) { // a "½" badge pops on the bottle
      const p = ease.outBack(clamp((t - wordT('ask', 3)) / 0.3), 3);
      ctx.save(); ctx.translate(380 + 1.62 * HOLD[0] + 120, GROUND + 20 + 1.62 * HOLD[1] - 150); ctx.scale(p, p);
      G.ellipse(ctx, 0, 0, 62, 62, { fill: '#FFD23F', lw: 6, seed: 980 });
      G.text(ctx, '½', 0, 26, { size: 78, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 });
      ctx.restore();
    }
    headline(ctx, t, L.hook.at, '¿QUÉ HARÍAS SI', { size: 84, t1: L.ask.at - 0.01, sub: 'TE PIERDES EN EL DESIERTO?', subColor: '#FFD23F' });
    headline(ctx, t, L.ask.at, '¿GUARDAS\nEL AGUA?', { size: 104 });
    if (t < ev.bite) headline(ctx, t, 0, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE PIERDES EN EL DESIERTO?', subColor: '#FFD23F' });
  }

  function sceneMovie(ctx, t) {
    const myth = t < L.error.at + 1.2;
    if (myth) {
      desert(ctx, t, { dim: 0.25 });
      // the tiny sip: bottle up to the mouth
      const sip = 0.5 + 0.5 * Math.sin(t * 3);
      P3(ctx, { x: CX - 120, y: 1450, s: 1.55, pose: 'stand', style: HERO, eyes: 'closed', mouth: 'o', handR: [90, -335 - sip * 10], sweat: 1, headRot: -0.15 });
      ctx.save(); ctx.translate(CX - 120 + 1.55 * 62, 1450 + 1.55 * (-372 - sip * 10)); ctx.rotate(-2.3); bottle(ctx, 0, 0, 1.1, 0.5, t); ctx.restore();
      G.text(ctx, 'LO QUE TODOS HACEN', CX, 470, { size: 70, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 11, align: 'center', boil: 0 });
      [['SOLO UN', 7], ['SORBITO', 9], ['PARA QUE DURE', 10]].forEach(([w, wi], i) => {
        const tw = wordT('movie', wi);
        if (t >= tw) { const p = ease.outBack(clamp((t - tw) / 0.25), 3); ctx.save(); ctx.translate(CX + 190, 820 + i * 100); ctx.rotate((i - 1) * 0.05); ctx.scale(p, p); G.text(ctx, w, 0, 0, { size: 56, fam: 'Inter', weight: 900, color: '#FFD23F', stroke: '#111', strokeW: 11, align: 'center', boil: 0 }); ctx.restore(); }
      });
      stamp(ctx, t, ev.stamp1, 'ERROR');
    } else {
      // the truth: water helps inside you, not in the bottle
      ctx.fillStyle = '#1D3A5A'; ctx.fillRect(0, 0, W, H);
      G.rays(ctx, CX, 1000, { n: 16, r0: 0, r1: 1400, color: 'rgba(120,200,255,0.10)', lw: 70, spin: t * 0.1 });
      const u = ease.inOutCubic(clamp((t - (L.error.at + 1.4)) / 2.2));
      // bottle on the left drains, the body gauge on the right fills
      bottle(ctx, SAFE.x + 190, 1120, 2.3, 0.5 * (1 - u), t);
      G.line(ctx, [[SAFE.x + 300, 1000], [SAFE.x + 430, 1000]], { color: '#8FD3FF', lw: 14, seed: 960 });
      G.poly(ctx, [[SAFE.x + 450, 1000], [SAFE.x + 410, 970], [SAFE.x + 410, 1030]], { fill: '#8FD3FF', lw: 0, seed: 961 });
      P3(ctx, { x: SAFE.x + 650, y: 1440, s: 1.45, pose: 'stand', style: HERO, eyes: u > 0.6 ? 'happy' : 'normal', mouth: u > 0.6 ? 'grin' : 'flat', sweat: 1 - u });
      // water level gauge beside him
      const gx = SAFE.x + SAFE.w - 40, gy0 = 820, gh = 520;
      G.rrect(ctx, gx - 30, gy0, 60, gh, 30, { fill: 'rgba(255,255,255,0.15)', lw: 5, seed: 962, stroke: '#FFFFFF' });
      const lv = 0.25 + 0.6 * u;
      G.rrect(ctx, gx - 22, gy0 + gh - 8 - (gh - 16) * lv, 44, (gh - 16) * lv, 22, { fill: '#4FB6FF', lw: 0, seed: 963 });
      headline(ctx, t, L.error.at + 1.2, 'MEJOR DENTRO', { size: 96, y: SAFE.y + 60, sub: 'DE TI QUE EN LA BOTELLA', subColor: '#8FD3FF' });
    }
  }

  function sceneRope(ctx, t) {
    ctx.fillStyle = '#F4E6C8'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 900, { n: 18, r0: 0, r1: 1400, color: 'rgba(240,122,42,0.12)', lw: 60, spin: t * 0.1 });
    const yuck = t >= L.nope.at;
    P3(ctx, { x: CX - 40, y: 1480, s: 1.55, pose: 'stand', style: HERO, eyes: yuck ? 'closed' : 'normal', brows: 'worried', mouth: yuck ? 'wavy' : 'flat', handR: [170, -330], sweat: 0.8, look: 0.5 });
    // a cup of yellow liquid
    const cx = CX - 40 + 1.55 * 175, cy = 1480 + 1.55 * -330 - 30;
    G.poly(ctx, [[cx - 55, cy - 70], [cx + 55, cy - 70], [cx + 42, cy + 60], [cx - 42, cy + 60]], { fill: '#FFFFFF', lw: 6, seed: 970 });
    G.poly(ctx, [[cx - 50, cy - 40], [cx + 50, cy - 40], [cx + 42, cy + 56], [cx - 42, cy + 56]], { fill: '#F2D13A', lw: 0, seed: 971 });
    if (yuck) for (let i = 0; i < 3; i++) { const a = ((t * 1.2 + i / 3) % 1); G.line(ctx, [[cx - 20 + i * 20, cy - 90 - a * 120], [cx - 10 + i * 20, cy - 130 - a * 120]], { color: `rgba(110,150,40,${1 - a})`, lw: 8, seed: 972 + i }); }
    headline(ctx, t, L.rope.at, '¿TOMAR\nTU ORINA?', { size: 96 });
    if (t >= ev.stamp2) stamp(ctx, t, ev.stamp2, 'TAMPOCO');
  }

  const STEPS = [
    { k: 's1', n: '1', title: 'NO CAMINES DE DÍA', sub: 'busca sombra y espera' },
    { k: 's2', n: '2', title: 'TAPA TU PIEL', sub: 'y la cabeza, con ropa' },
    { k: 's3', n: '3', title: 'COME Y HABLA POCO', sub: 'así pierdes menos agua' },
    { k: 's4', n: '4', title: 'MUÉVETE DE NOCHE', sub: 'cuando hace fresco' },
  ];
  function icon(ctx, i, x, y, t) {
    if (i === 0) { G.ellipse(ctx, x, y, 34, 34, { fill: '#FFB020', lw: 4, seed: 540 }); G.line(ctx, [[x - 50, y + 50], [x + 50, y - 50]], { color: '#E02A2A', lw: 10, seed: 541 }); }
    if (i === 1) { G.ellipse(ctx, x, y + 14, 56, 16, { fill: '#C9A46A', lw: 4, seed: 542 }); G.shape(ctx, G.ellPts(x, y, 32, 30), { fill: '#D9B97E', lw: 4, seed: 543 }); }
    if (i === 2) { G.rrect(ctx, x - 44, y - 34, 88, 60, 22, { fill: '#FFFFFF', lw: 5, seed: 544 }); G.poly(ctx, [[x - 20, y + 24], [x - 34, y + 48], [x - 4, y + 24]], { fill: '#FFFFFF', lw: 5, seed: 545 }); G.text(ctx, '…', x, y + 4, { size: 44, weight: 900, color: '#111', align: 'center', boil: 0 }); }
    if (i === 3) { G.ellipse(ctx, x, y, 36, 36, { fill: '#F4E37A', lw: 4, seed: 546 }); G.ellipse(ctx, x + 18, y - 10, 30, 30, { fill: '#FFF8E7', lw: 0, seed: 547 }); }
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
      ctx.save(); ctx.translate(SAFE.x + SAFE.w - 90, y + 20); ctx.scale(1.4, 1.4); icon(ctx, i, 0, 0, t); ctx.restore();
    });
    ctx.restore();
  }

  function sceneDry(ctx, t) {
    const n = t >= L.never.at;
    ctx.fillStyle = n ? '#1D3A5A' : '#3A1E1E'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 16, r0: 0, r1: 1400, color: n ? 'rgba(120,200,255,0.10)' : 'rgba(255,140,60,0.10)', lw: 80, spin: t * 0.15 });
    if (!n) {
      // a backpack with a full bottle still inside
      const p = ease.outBack(clamp((t - L.dry.at) / 0.4), 2);
      ctx.save(); ctx.translate(CX, 1040); ctx.scale(p, p);
      vol(ctx, (c) => {
        G.rrect(c, -210, -230, 420, 470, 90, { fill: '#C0562E', lw: 6, seed: 990 });
        G.rrect(c, -150, 20, 300, 170, 40, { fill: '#A64422', lw: 5, seed: 991 });
        G.line(c, [[-120, -230], [-90, -320], [90, -320], [120, -230]], { color: '#7A2E14', lw: 22, seed: 992 });
      });
      ctx.restore();
      if (t >= wordT('dry', 9)) bottle(ctx, CX + 150 * p, 760, 2.1, 1, t);
      headline(ctx, t, wordT('dry', 4), 'MURIERON DE SED', { size: 90, y: SAFE.y + 60, sub: 'CON AGUA EN LA MOCHILA', subColor: '#FFB07A' });
    } else {
      // ration sweat, not water: a big sweat drop
      const p = ease.outBack(clamp((t - L.never.at) / 0.35), 2.5);
      ctx.save(); ctx.translate(CX, 1020); ctx.scale(p, p);
      vol(ctx, (c) => G.shape(c, [[0, -190], [120, 20], [80, 130], [0, 160], [-80, 130], [-120, 20]], { fill: '#8FD3FF', lw: 6, seed: 995 }));
      ctx.restore();
      headline(ctx, t, L.never.at, 'RACIONA EL SUDOR,', { size: 86, y: SAFE.y + 60, sub: 'NO EL AGUA', subColor: '#8FD3FF' });
    }
  }

  function sceneCta(ctx, t) {
    ctx.fillStyle = '#F07A2A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 20, r0: 0, r1: 1500, color: 'rgba(255,210,63,0.25)', lw: 70, spin: t * 0.2 });
    P3(ctx, { x: CX, y: 1520, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: VO ? Subs.mouth(VO, t, 'narrador') : 'grin', gesture: 'point', blush: 0.5 });
    headline(ctx, t, L.cta.at, '¿TÚ QUÉ\nHABRÍAS HECHO?', { size: 96, color: '#FFFFFF' });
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
    for (const c of [ev.movieIn, ev.ropeIn, ev.rightIn, ev.dryIn, ev.ctaIn, L.loop.at + 1.2]) { const a = t - c; if (a >= 0 && a < 0.15) { ctx.fillStyle = `rgba(255,255,255,${0.6 * (1 - a / 0.15)})`; ctx.fillRect(0, 0, W, H); } }
    Subs.draw(ctx, t, SUBS, { style: 'pop', size: 62, y: SAFE.y + SAFE.h - 30 });
  }
  // the end: the opening shot again, the snake creeping in, so the loop is seamless
  function sceneHookLoop(ctx, t) {
    desert(ctx, t);
    heroWithBottle(ctx, { x: 380, y: GROUND + 20, s: 1.62, pose: 'stand', style: HERO, eyes: 'normal', brows: 'neutral', mouth: 'smile', look: 0.2, sweat: 0.4 }, 0.5, t);
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE PIERDES EN EL DESIERTO?', subColor: '#FFD23F' });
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
