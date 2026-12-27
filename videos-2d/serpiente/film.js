// THE FILM: ¿Qué harías si te muerde una serpiente?  Every visual is a pure function of t.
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

  function jungle(ctx, t, { dim = 0 } = {}) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#7FD3C4'); g.addColorStop(0.55, '#BDE8B0'); g.addColorStop(1, '#BDE8B0');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // far trees, out of focus (depth of field)
    blurred(ctx, (c) => {
      for (let i = 0; i < 6; i++) {
        const x = -60 + i * 230 + (i % 2) * 40, h = 420 + (i % 3) * 90;
        G.rrect(c, x + 70, GROUND - h, 46, h, 10, { fill: '#7A5432', lw: 4, seed: 300 + i });
        G.ellipse(c, x + 93, GROUND - h - 60, 170, 130, { fill: i % 2 ? '#3E9A55' : '#4BAE5E', lw: 5, seed: 310 + i, hatch: { color: 'rgba(0,0,0,0.12)', gap: 10 } });
      }
    }, 7);
    G.poly(ctx, [[-40, GROUND - 20], [W + 40, GROUND - 40], [W + 40, H + 40], [-40, H + 40]], { fill: '#D9B97E', lw: 5, seed: 330, hatch: { color: 'rgba(120,80,40,0.15)', gap: 9 } });
    // grass tufts in front
    for (let i = 0; i < 14; i++) {
      const x = i * 82 + (i % 3) * 13, y = GROUND + 10 + (i % 4) * 40;
      const sway = Math.sin(t * 2 + i) * 6;
      G.poly(ctx, [[x - 30, y], [x - 12 + sway, y - 70], [x, y - 10], [x + 14 + sway, y - 90], [x + 24, y - 8], [x + 40 + sway, y - 60], [x + 46, y]], { fill: '#3E9A55', lw: 4, seed: 340 + i });
    }
    if (dim) { ctx.fillStyle = `rgba(0,0,0,${dim})`; ctx.fillRect(0, 0, W, H); }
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
  function sceneHook(ctx, t) {
    jungle(ctx, t);
    // the snake creeps from the right, lunges on the bite, then pulls back hissing
    const lunge = t < ev.bite ? ease.inQuad(clamp((t - (ev.bite - 0.22)) / 0.22)) : Math.max(0, 1 - (t - ev.bite) / 0.5);
    const sx = t < ev.bite - 0.22 ? 660 - Math.sin(t * 3) * 6 : 660;
    ctx.save(); const z = t >= ev.bite ? 1 + 0.12 * Math.exp(-(t - ev.bite) * 2) : 1; const sh = t >= ev.bite ? 14 * Math.exp(-(t - ev.bite) * 8) : 0; ctx.translate(440, GROUND); ctx.scale(z, z); ctx.translate(-440 + U.noise1(t * 40, 1) * sh, -GROUND + U.noise1(t * 40, 2) * sh);
    snake(ctx, { x: sx, y: GROUND + 40, s: 1.3, t, lunge, open: lunge > 0.5 ? 1 : 0.3 * lunge, facing: -1 });
    const hit = t >= ev.bite;
    const jump = hit ? Math.max(0, Math.sin(clamp((t - ev.bite) / 0.45) * Math.PI)) * 90 : 0;
    const asking = t >= L.ask.at;
    P3(ctx, {
      x: 340, y: GROUND + 20 - jump, s: 1.62, pose: 'stand', style: HERO,
      eyes: hit ? 'wide' : 'normal', brows: hit ? 'worried' : 'neutral', mouth: hit ? (asking ? 'wavy' : 'open') : 'smile',
      look: asking ? 0 : (hit ? 0.8 : 0.4), lookY: hit && !asking ? 0.8 : 0, sweat: hit ? 1 : 0, knee: hit ? [0, 0.6] : [0, 0],
      gesture: asking ? 'shrug' : undefined,
    });
    ctx.restore();
    if (hit && t < ev.bite + 0.9) { // impact burst
      const a = (t - ev.bite) / 0.9;
      G.rays(ctx, 430, GROUND + 10, { n: 12, r0: 40, r1: 40 + 140 * ease.outQuad(a), color: '#FFD23F', lw: 10, alpha: 1 - a });
      G.text(ctx, '¡AY!', 640, GROUND - 260 - 40 * a, { size: 150, fam: 'Inter', weight: 900, color: '#FF4D3D', stroke: '#111', strokeW: 18, align: 'center', alpha: 1 - a * a, boil: 0 });
    }
    headline(ctx, t, L.hook.at, '¿QUÉ HARÍAS SI', { size: 84, t1: L.ask.at - 0.01, sub: 'TE MUERDE UNA SERPIENTE?', subColor: '#FFD23F' });
    headline(ctx, t, L.ask.at, '¿LE CHUPAS\nEL VENENO?', { size: 104 });
    if (t < ev.bite) headline(ctx, t, 0, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE MUERDE UNA SERPIENTE?', subColor: '#FFD23F' });
  }

  function sceneMovie(ctx, t) {
    const myth = t < L.error.at + 1.2; // the "movie" version, then the truth
    if (myth) {
      ctx.fillStyle = '#2A2118'; ctx.fillRect(0, 0, W, H);
      // a film frame
      G.rrect(ctx, 70, 420, W - 140, 960, 20, { fill: '#E8D3A6', lw: 6, seed: 410 });
      for (let i = 0; i < 9; i++) { ctx.fillStyle = '#E8D3A6'; ctx.fillRect(30, 420 + i * 112, 26, 60); ctx.fillRect(W - 56, 420 + i * 112, 26, 60); }
      // hero kneels and sucks the bite (sitting pose, head down to the ankle)
      G.ellipse(ctx, 360, 1235, 210, 70, { fill: '#9A9A9A', lw: 5, seed: 405 });
      P3(ctx, { x: 360, y: 1190, s: 1.45, pose: 'sit', style: HERO, headRot: 0.3, headY: 30, eyes: 'closed', mouth: 'o', knee: [1, 0], handL: [-60, -120], handR: [40, -110] });
      G.text(ctx, 'EN LAS PELÍCULAS', CX, 520, { size: 64, fam: 'Inter', weight: 900, color: '#7A4A1E', align: 'center', boil: 0 });
      ['CORTAS', 'CHUPAS', 'ESCUPES'].forEach((w, i) => {
        const tw = wordT('movie', 7 + i);
        if (t >= tw) { const p = ease.outBack(clamp((t - tw) / 0.25), 3); ctx.save(); ctx.translate(790, 760 + i * 130); ctx.rotate((i - 1) * 0.06); ctx.scale(p, p); G.text(ctx, w, 0, 0, { size: 72, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 12, align: 'center', boil: 0 }); ctx.restore(); }
      });
      ctx.fillStyle = 'rgba(120,80,30,0.18)'; ctx.fillRect(0, 0, W, H); // sepia wash
      stamp(ctx, t, ev.stamp1, 'ERROR');
    } else {
      // the truth: a leg, the venom climbing the veins toward the heart
      ctx.fillStyle = '#1D2B3A'; ctx.fillRect(0, 0, W, H);
      const u = clamp((t - (L.error.at + 1.2)) / 3.5);
      G.rrect(ctx, CX - 110, 520, 220, 860, 100, { fill: '#E9B48A', lw: 6, seed: 420 });
      G.ellipse(ctx, CX + 40, 1340, 150, 70, { fill: '#E9B48A', lw: 6, seed: 421 });
      G.ellipse(ctx, CX - 30, 1250, 10, 10, { fill: '#8A1A1A', lw: 0, seed: 422 });
      G.ellipse(ctx, CX + 10, 1250, 10, 10, { fill: '#8A1A1A', lw: 0, seed: 423 });
      const vein = [[CX - 10, 1250], [CX - 40, 1100], [CX + 20, 950], [CX - 30, 800], [CX + 10, 640], [CX, 520]];
      G.line(ctx, vein, { color: '#3D5A8A', lw: 16, seed: 430 });
      const k = Math.max(2, Math.ceil(u * vein.length));
      const part = vein.slice(0, k).map((p, i, a) => (i === a.length - 1 && k < vein.length ? [lerp(a[i - 1][0], p[0], (u * vein.length) % 1), lerp(a[i - 1][1], p[1], (u * vein.length) % 1)] : p));
      G.line(ctx, part, { color: '#7CFF4A', lw: 16, seed: 431 });
      G.heart(ctx, CX, 470, 3 + 0.3 * Math.sin(t * 14));
      headline(ctx, t, L.error.at + 1.2, 'EL VENENO YA', { size: 90, y: SAFE.y + 60, sub: 'VIAJA POR TU SANGRE', subColor: '#7CFF4A' });
    }
  }

  function sceneRope(ctx, t) {
    ctx.fillStyle = '#F4E6C8'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 900, { n: 18, r0: 0, r1: 1400, color: 'rgba(240,122,42,0.12)', lw: 60, spin: t * 0.1 });
    const tight = clamp((t - L.rope.at) / 1.5);
    const purple = clamp((t - L.nope.at - 0.6) / 2.5);
    P3(ctx, { x: CX, y: 1480, s: 1.55, pose: 'stand', style: HERO, eyes: purple > 0 ? 'wide' : 'normal', brows: 'worried', mouth: tight > 0.5 ? 'wavy' : 'flat', handR: [210, -300], handL: [60, -330], sweat: tight });
    // rope around the right upper arm (viewer's right)
    const ax = CX + 1.55 * 150, ay = 1480 - 1.55 * 312;
    for (let i = 0; i < 3; i++) G.line(ctx, [[ax - 40, ay - 22 + i * 18 + tight * 4], [ax + 40, ay - 14 + i * 18 - tight * 4]], { color: '#B8862E', lw: 14, seed: 440 + i });
    if (purple > 0) { ctx.save(); ctx.globalAlpha = purple * 0.75; G.ellipse(ctx, CX + 1.55 * 210, 1480 - 1.55 * 300, 50, 50, { fill: '#7A3FA0', lw: 0, seed: 450 }); ctx.restore(); }
    headline(ctx, t, L.rope.at, '¿UN TORNIQUETE?', { size: 96 });
    if (t >= ev.stamp2) stamp(ctx, t, ev.stamp2, 'TAMPOCO');
    if (t >= L.nope.at + 1.5) { ctx.fillStyle = 'rgba(244,230,200,0.0)'; }
  }

  const STEPS = [
    { k: 's1', n: '1', title: 'ALÉJATE', sub: 'de la serpiente' },
    { k: 's2', n: '2', title: 'QUIETO Y TRANQUILO', sub: 'el veneno va más lento' },
    { k: 's3', n: '3', title: 'QUÍTATE ANILLOS', sub: 'y relojes: se va a hinchar' },
    { k: 's4', n: '4', title: 'AL HOSPITAL', sub: 'lo antes posible' },
  ];
  function icon(ctx, i, x, y, t) {
    if (i === 0) { snake(ctx, { x: x + 20, y: y + 30, s: 0.22, t, facing: 1, len: 400 }); G.line(ctx, [[x - 50, y], [x - 110, y]], { color: '#1E7A3C', lw: 10, seed: 510 }); G.poly(ctx, [[x - 130, y], [x - 100, y - 20], [x - 100, y + 20]], { fill: '#1E7A3C', lw: 0, seed: 511 }); }
    if (i === 1) G.heart(ctx, x, y, 0.9 + 0.06 * Math.sin(t * 4));
    if (i === 2) { G.ellipse(ctx, x, y, 38, 38, { fill: 'none', lw: 12, seed: 520, stroke: '#D9A520' }); G.ellipse(ctx, x - 20, y - 34, 12, 12, { fill: '#8FD3FF', lw: 3, seed: 521 }); }
    if (i === 3) { G.rrect(ctx, x - 50, y - 50, 100, 100, 18, { fill: '#FFFFFF', lw: 5, seed: 530 }); G.rrect(ctx, x - 12, y - 36, 24, 72, 4, { fill: '#E02A2A', lw: 0, seed: 531 }); G.rrect(ctx, x - 36, y - 12, 72, 24, 4, { fill: '#E02A2A', lw: 0, seed: 532 }); }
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
    ctx.fillStyle = '#26193A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 950, { n: 16, r0: 0, r1: 1400, color: 'rgba(124,255,74,0.08)', lw: 80, spin: t * 0.15 });
    snake(ctx, { x: CX + 330, y: 900, s: 2.1, t, open: 0.8 + 0.2 * Math.sin(t * 3), facing: -1, len: 420 });
    headline(ctx, t, L.dry.at, '¿MORDIDA SECA?', { size: 100, color: '#7CFF4A', t1: L.never.at - 0.01 });
    // two drops: venom or nothing
    const n = t >= L.never.at;
    const roll = n ? Math.floor((t - L.never.at) * 6) % 2 : -1;
    [['CON VENENO', '#7CFF4A'], ['EN SECO', '#FFFFFF']].forEach(([lab, col], i) => {
      const x = CX - 220 + i * 440, y = 1180;
      const on = roll === i;
      ctx.save(); ctx.globalAlpha = clamp((t - wordT('dry', 5)) / 0.3) * (n && !on ? 0.45 : 1);
      G.shape(ctx, [[x, y - 90], [x + 50, y], [x, y + 50], [x - 50, y]], { fill: i ? 'rgba(255,255,255,0.15)' : col, lw: 5, seed: 700 + i, stroke: col });
      G.text(ctx, lab, x, y + 130, { size: 54, fam: 'Inter', weight: 900, color: col, stroke: '#111', strokeW: 8, align: 'center', boil: 0 });
      ctx.restore();
    });
    if (n) headline(ctx, t, L.never.at, '¿CUÁL TE TOCÓ?', { size: 84, y: 520, color: '#FFFFFF' });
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
    jungle(ctx, t);
    snake(ctx, { x: 660 - Math.sin(t * 3) * 6, y: GROUND + 40, s: 1.3, t, lunge: 0, open: 0, facing: -1 });
    P3(ctx, { x: 340, y: GROUND + 20, s: 1.62, pose: 'stand', style: HERO, eyes: 'normal', mouth: 'smile', look: 0.4 });
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE MUERDE UNA SERPIENTE?', subColor: '#FFD23F' });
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
