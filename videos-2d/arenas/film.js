// THE FILM: ¿Qué harías si caes en arenas movedizas?  Every visual is a pure function of t.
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

  // ---------------- the set: a swamp with a quicksand pit ----------------
  const PIT = 1330; // quicksand surface
  const FRIEND = { skin: '#C98E66', hair: '#222222', hairStyle: 'short', outfit: 'tee', shirt: '#3A7BD5', trim: '#2A5BA5', bottoms: 'pants', shorts: '#55606E', shoes: '#333', build: 'regular' };
  function swamp(ctx, t, { dim = 0 } = {}) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#A9D98A'); g.addColorStop(0.5, '#D9EFC0'); g.addColorStop(1, '#D9EFC0');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    blurred(ctx, (c) => {
      for (let i = 0; i < 7; i++) { const x = 40 + i * 170; G.rrect(c, x - 16, 640, 32, 420, 12, { fill: '#5A3E26', lw: 0, seed: 350 + i }); G.ellipse(c, x, 620, 130, 110, { fill: i % 2 ? '#2F7A35' : '#3E8F3E', lw: 0, seed: 360 + i }); }
    }, 6);
    G.poly(ctx, [[-40, 1080], [W + 40, 1050], [W + 40, H + 40], [-40, H + 40]], { fill: '#B79A62', lw: 4, seed: 380 });
    // the pit
    G.shape(ctx, G.ellPts(CX, PIT + 60, 470, 170), { fill: '#8A6A3C', lw: 6, seed: 381 });
    if (dim) { ctx.fillStyle = `rgba(20,20,10,${dim})`; ctx.fillRect(0, 0, W, H); }
  }
  // the front of the pit drawn over the hero, so he looks sunk in
  function pitFront(ctx, t) {
    ctx.save(); ctx.beginPath(); ctx.ellipse(CX, PIT + 60, 470, 170, 0, 0, Math.PI * 2); ctx.clip();
    const g = ctx.createLinearGradient(0, PIT, 0, PIT + 230); g.addColorStop(0, '#9C7A46'); g.addColorStop(1, '#6E5230');
    ctx.fillStyle = g; ctx.fillRect(0, PIT + 10 + 4 * Math.sin(t * 2), W, 400);
    for (let i = 0; i < 5; i++) { const a = ((t * 0.5 + i / 5) % 1); ctx.strokeStyle = `rgba(255,240,200,${0.35 * (1 - a)})`; ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(CX + (i - 2) * 120, PIT + 60, 30 + a * 80, 10 + a * 25, 0, 0, Math.PI * 2); ctx.stroke(); }
    ctx.restore();
  }
  const sunk = (ctx, o, depth, t) => { // depth: 0 standing on the surface, 1 to the waist
    ctx.save(); ctx.beginPath(); ctx.rect(-200, -200, W + 400, PIT + 230); ctx.clip();
    P3(ctx, { ...o, x: CX, y: PIT + 40 + depth * 330 * o.s / 1.5 });
    ctx.restore();
    pitFront(ctx, t);
  };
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
    const hit = t >= ev.bite;
    ctx.save(); if (hit) { const sh = 10 * Math.exp(-(t - ev.bite) * 6); ctx.translate(U.noise1(t * 40, 1) * sh, U.noise1(t * 40, 2) * sh); }
    swamp(ctx, t);
    const d = hit ? 0.55 + 0.45 * ease.outCubic(clamp((t - ev.bite) / 2.5)) : 0;
    const asking = t >= L.ask.at;
    if (!hit) { P3(ctx, { x: CX, y: PIT + 40, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: 'smile' }); pitFront(ctx, t); }
    else sunk(ctx, { s: 1.5, pose: 'stand', style: HERO, eyes: 'wide', brows: 'worried', mouth: asking ? 'wavy' : 'o', sweat: 1, gesture: 'cheer', blush: 0.4 }, d, t);
    ctx.restore();
    if (hit && t < ev.bite + 1.0) { const a = (t - ev.bite) / 1.0; G.text(ctx, '¡GLUP!', CX + 230, 1050 - 40 * a, { size: 120, fam: 'Inter', weight: 900, color: '#FFD23F', stroke: '#111', strokeW: 16, align: 'center', alpha: 1 - a * a, boil: 0 }); }
    if (asking) {
      const p = ease.outBack(clamp((t - wordT('ask', 3)) / 0.3), 3);
      ctx.save(); ctx.translate(CX, 1640); ctx.scale(p, p);
      G.rrect(ctx, -250, -55, 500, 110, 30, { fill: '#FFD23F', lw: 6, seed: 980 });
      G.text(ctx, 'HASTA LA CINTURA', 0, 22, { size: 56, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 });
      ctx.restore();
    }
    headline(ctx, t, L.hook.at, '¿QUÉ HARÍAS SI', { size: 84, t1: L.ask.at - 0.01, sub: 'CAES EN ARENAS MOVEDIZAS?', subColor: '#FFD23F' });
    headline(ctx, t, L.ask.at, '¿PATALEAS\nPARA SALIR?', { size: 100 });
    if (t < ev.bite) headline(ctx, t, 0, '¿QUÉ HARÍAS SI', { size: 84, sub: 'CAES EN ARENAS MOVEDIZAS?', subColor: '#FFD23F' });
  }
  function sceneMovie(ctx, t) {
    const myth = t < L.error.at + 1.2;
    if (myth) {
      swamp(ctx, t, { dim: 0.1 });
      const w = Math.sin(t * 14) * 0.08;
      ctx.save(); ctx.translate(CX, PIT); ctx.rotate(w); ctx.translate(-CX, -PIT);
      sunk(ctx, { s: 1.5, pose: 'stand', style: HERO, eyes: 'closed', brows: 'worried', mouth: 'wavy', sweat: 1, gesture: Math.sin(t * 7) > 0 ? 'cheer' : 'shrug' }, 1.05, t);
      ctx.restore();
      G.text(ctx, 'LO QUE TODOS HARÍAN', CX, 470, { size: 66, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 11, align: 'center', boil: 0 });
      [['¡MOVERSE', 6], ['CON FUERZA!', 8]].forEach(([wd, wi], i) => {
        const tw = wordT('movie', wi);
        if (t >= tw) { const p = ease.outBack(clamp((t - tw) / 0.25), 3); ctx.save(); ctx.translate(CX, 600 + i * 90); ctx.scale(p, p); G.text(ctx, wd, 0, 0, { size: 62, fam: 'Inter', weight: 900, color: '#FFD23F', stroke: '#111', strokeW: 11, align: 'center', boil: 0 }); ctx.restore(); }
      });
      stamp(ctx, t, ev.stamp1, 'ERROR');
    } else {
      // cross-section: legs in the sand, the sand squeezing in
      ctx.fillStyle = '#8A6A3C'; ctx.fillRect(0, 0, W, H);
      ctx.fillStyle = '#D9EFC0'; ctx.fillRect(0, 0, W, 760);
      for (let i = 0; i < 160; i++) { const x = U.hash(i, 1) * W, y = 780 + U.hash(i, 2) * 1100; G.ellipse(ctx, x, y, 6, 6, { fill: 'rgba(60,40,20,0.35)', lw: 0, seed: i }); }
      P3(ctx, { x: CX, y: 1500, s: 1.5, pose: 'stand', style: HERO, eyes: 'wide', brows: 'worried', mouth: 'o' });
      const k = 0.5 + 0.5 * Math.sin(t * 6);
      for (const s of [-1, 1]) for (let j = 0; j < 3; j++) { const y = 1000 + j * 150; const x0 = CX + s * (340 - k * 40); G.line(ctx, [[x0, y], [x0 - s * 120, y]], { color: '#FFD23F', lw: 14, seed: 600 + j }); G.poly(ctx, [[x0 - s * 150, y], [x0 - s * 110, y - 26], [x0 - s * 110, y + 26]], { fill: '#FFD23F', lw: 0, seed: 610 + j }); }
      headline(ctx, t, L.error.at + 1.2, 'MÁS TE MUEVES', { size: 92, y: SAFE.y + 60, sub: 'MÁS TE ATRAPA', subColor: '#FFB07A' });
    }
  }
  function sceneRope(ctx, t) {
    const no = t >= L.nope.at;
    swamp(ctx, t, { dim: 0.05 });
    const pull = Math.max(0, Math.sin(t * 5));
    P3(ctx, { x: SAFE.x + SAFE.w - 90, y: 1180, s: 1.25, pose: 'stand', style: FRIEND, eyes: 'closed', mouth: 'wavy', brows: 'worried', handL: [-260, -330 + pull * 10], handR: [-230, -310], sweat: 1 });
    sunk(ctx, { s: 1.5, pose: 'stand', style: HERO, eyes: no ? 'wide' : 'closed', mouth: no ? 'o' : 'wavy', brows: 'worried', handR: [230, -420], handL: [200, -400] }, 1.05, t);
    headline(ctx, t, L.rope.at, '¿QUE TE JALEN\nCON FUERZA?', { size: 92 });
    if (t >= ev.stamp2) stamp(ctx, t, ev.stamp2, 'TAMPOCO');
  }
  const STEPS = [
    { k: 's1', n: '1', title: 'QUÉDATE QUIETO', sub: 'y respira tranquilo' },
    { k: 's2', n: '2', title: 'ÉCHATE ATRÁS', sub: 'como si flotaras' },
    { k: 's3', n: '3', title: 'PIERNAS DESPACIO', sub: 'en pequeños círculos' },
    { k: 's4', n: '4', title: 'RUEDA A TIERRA', sub: 'hacia lo firme' },
  ];
  function icon(ctx, i, x, y, t) {
    if (i === 0) { G.ellipse(ctx, x, y, 40, 40, { fill: '#FFD23F', lw: 5, seed: 540 }); G.line(ctx, [[x - 18, y - 6], [x - 6, y - 6]], { color: '#111', lw: 5, seed: 541 }); G.line(ctx, [[x + 6, y - 6], [x + 18, y - 6]], { color: '#111', lw: 5, seed: 542 }); G.line(ctx, [[x - 12, y + 14], [x + 12, y + 14]], { color: '#111', lw: 5, seed: 543 }); }
    if (i === 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(-0.9); G.rrect(ctx, -14, -50, 28, 90, 12, { fill: '#F07A2A', lw: 4, seed: 544 }); G.ellipse(ctx, 0, -66, 18, 18, { fill: '#E9B48A', lw: 4, seed: 545 }); ctx.restore(); G.line(ctx, [[x - 60, y + 30], [x + 60, y + 30]], { color: '#8A6A3C', lw: 8, seed: 546 }); }
    if (i === 2) { ctx.save(); ctx.strokeStyle = '#1E7A3C'; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(x, y, 34, 0.3, Math.PI * 1.8); ctx.stroke(); ctx.restore(); G.poly(ctx, [[x + 34, y - 18], [x + 52, y + 6], [x + 18, y + 6]], { fill: '#1E7A3C', lw: 0, seed: 547 }); }
    if (i === 3) { G.line(ctx, [[x - 50, y], [x + 40, y]], { color: '#1E9A4C', lw: 12, seed: 548 }); G.poly(ctx, [[x + 62, y], [x + 32, y - 24], [x + 32, y + 24]], { fill: '#1E9A4C', lw: 0, seed: 549 }); }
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
      swamp(ctx, t);
      // floating on his back on the surface
      const p = ease.outCubic(clamp((t - L.dry.at) / 1.2));
      ctx.save(); ctx.translate(CX + 300, PIT + 40); ctx.rotate(-Math.PI / 2 + 0.1); ctx.translate(-(CX + 300), -(PIT + 40));
      P3(ctx, { x: CX + 300, y: PIT + 40 + (1 - p) * 120, s: 1.2, pose: 'stand', style: HERO, eyes: 'happy', mouth: 'smile' });
      ctx.restore();
      headline(ctx, t, wordT('dry', 5), 'NO TE TRAGA', { size: 96, y: SAFE.y + 60, sub: 'TU CUERPO FLOTA', subColor: '#FFFFFF' });
    } else {
      ctx.fillStyle = '#F2A33A'; ctx.fillRect(0, 0, W, H);
      G.rays(ctx, CX, 900, { n: 16, r0: 0, r1: 1400, color: 'rgba(255,240,150,0.2)', lw: 80, spin: t * 0.15 });
      const p = ease.outBack(clamp((t - L.never.at) / 0.35), 2.5);
      ctx.save(); ctx.translate(CX, 1000); ctx.scale(p, p);
      G.ellipse(ctx, -150, -80, 120, 120, { fill: '#FFE14D', lw: 6, seed: 990 });
      for (let k = 0; k < 3; k++) G.line(ctx, [[-60 - 40, 120 + k * 60], [40, 100 + k * 60], [160, 120 + k * 60], [280, 100 + k * 60]], { color: '#3E8FB8', lw: 18, seed: 991 + k });
      ctx.restore();
      headline(ctx, t, L.never.at, 'EL PELIGRO REAL', { size: 90, y: SAFE.y + 60, sub: 'EL SOL Y LA MAREA', subColor: '#FFFFFF' });
    }
  }
  function sceneCta(ctx, t) {
    ctx.fillStyle = '#F07A2A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 20, r0: 0, r1: 1500, color: 'rgba(255,210,63,0.25)', lw: 70, spin: t * 0.2 });
    P3(ctx, { x: CX, y: 1520, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: VO ? Subs.mouth(VO, t, 'narrador') : 'grin', gesture: 'point', blush: 0.5 });
    headline(ctx, t, L.cta.at, '¿TÚ HABRÍAS\nPATALEADO?', { size: 92, color: '#FFFFFF' });
    const p = ease.outBack(clamp((t - wordT('cta', 3)) / 0.35), 2.5);
    if (p > 0) { ctx.save(); ctx.translate(CX + 200, 760); ctx.scale(p, p); G.rrect(ctx, -190, -70, 380, 140, 40, { fill: '#FFFFFF', lw: 6, seed: 800 }); G.poly(ctx, [[-60, 66], [-110, 130], [-10, 66]], { fill: '#FFFFFF', lw: 6, seed: 801 }); G.text(ctx, 'COMENTA', 0, 22, { size: 62, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 }); ctx.restore(); }
  }


  function sceneHookLoop(ctx, t) {
    swamp(ctx, t);
    P3(ctx, { x: CX, y: PIT + 40, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: 'smile' }); pitFront(ctx, t);
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'CAES EN ARENAS MOVEDIZAS?', subColor: '#FFD23F' });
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
