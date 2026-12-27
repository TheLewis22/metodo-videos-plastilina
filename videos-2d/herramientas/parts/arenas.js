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
/*HS*/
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
/*STEPS*/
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
/*CTA*/
  function sceneHookLoop(ctx, t) {
    swamp(ctx, t);
    P3(ctx, { x: CX, y: PIT + 40, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: 'smile' }); pitFront(ctx, t);
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'CAES EN ARENAS MOVEDIZAS?', subColor: '#FFD23F' });
  }

