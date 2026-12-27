  // ---------------- the set: a dining room ----------------
  const FLOOR = 1340;
  const FRIEND = { skin: '#C98E66', hair: '#222222', hairStyle: 'short', outfit: 'tee', shirt: '#3A7BD5', trim: '#2A5BA5', bottoms: 'pants', shorts: '#55606E', shoes: '#333', build: 'regular' };
  function chair(c, x, y, s = 1) {
    G.rrect(c, x - 70 * s, y - 330 * s, 22 * s, 330 * s, 8, { fill: '#8A5A3A', lw: 5, seed: 420 });
    G.rrect(c, x - 70 * s, y - 170 * s, 150 * s, 24 * s, 8, { fill: '#A06A44', lw: 5, seed: 421 });
    G.rrect(c, x + 58 * s, y - 150 * s, 20 * s, 150 * s, 6, { fill: '#8A5A3A', lw: 5, seed: 422 });
  }
  function dining(ctx, t, { dim = 0, chairX = null } = {}) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#F3E2C4'); g.addColorStop(1, '#E8D2AC');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.save(); ctx.globalAlpha = 0.08; ctx.fillStyle = '#A0683A'; for (let x = 0; x < W; x += 80) ctx.fillRect(x, 0, 30, FLOOR); ctx.restore();
    blurred(ctx, (c) => { G.rrect(c, SAFE.x + 40, 560, 240, 260, 12, { fill: '#BFE6F5', lw: 8, stroke: '#FFFFFF', seed: 400 }); G.ellipse(c, SAFE.x + SAFE.w - 120, 640, 70, 70, { fill: '#FFFFFF', lw: 6, seed: 401 }); }, 4);
    G.poly(ctx, [[-40, FLOOR - 20], [W + 40, FLOOR - 20], [W + 40, H + 40], [-40, H + 40]], { fill: '#9C6B44', lw: 4, seed: 410 });
    // the table with a plate
    vol(ctx, (c) => {
      G.rrect(c, SAFE.x + SAFE.w - 420, FLOOR - 400, 440, 36, 10, { fill: '#B5774A', lw: 6, seed: 430 });
      G.rrect(c, SAFE.x + SAFE.w - 400, FLOOR - 370, 26, 360, 8, { fill: '#8A5A3A', lw: 5, seed: 431 });
      G.rrect(c, SAFE.x + SAFE.w - 30, FLOOR - 370, 26, 360, 8, { fill: '#8A5A3A', lw: 5, seed: 432 });
      G.ellipse(c, SAFE.x + SAFE.w - 220, FLOOR - 410, 110, 22, { fill: '#FFFFFF', lw: 5, seed: 433 });
      G.rrect(c, SAFE.x + SAFE.w - 280, FLOOR - 450, 120, 40, 14, { fill: '#E8B85A', lw: 4, seed: 434 });
      if (chairX !== null) chair(c, chairX, FLOOR);
    }, { d: 10, drop: 0.25 });
    if (dim) { ctx.fillStyle = `rgba(20,10,0,${dim})`; ctx.fillRect(0, 0, W, H); }
  }
  const NECK = [[-18, -300], [18, -300]];
/*HS*/
  // ---------------- scenes ----------------
  const HX = 430;
  function sceneHook(ctx, t) {
    const hit = t >= ev.bite;
    ctx.save(); if (hit) { const sh = 10 * Math.exp(-(t - ev.bite) * 6); ctx.translate(U.noise1(t * 40, 1) * sh, U.noise1(t * 40, 2) * sh); }
    dining(ctx, t);
    const asking = t >= L.ask.at;
    P3(ctx, { x: HX, y: FLOOR, s: 1.55, pose: 'stand', style: HERO, eyes: hit ? 'wide' : 'happy', brows: hit ? 'worried' : 'neutral', mouth: hit ? 'o' : 'grin', sweat: hit ? 1 : 0, blush: hit ? 1 : 0, handL: hit ? NECK[0] : undefined, handR: hit ? NECK[1] : [140, -380] });
    ctx.restore();
    if (hit && t < ev.bite + 1.0) { const a = (t - ev.bite) / 1.0; G.text(ctx, '¡ACK!', CX + 200, 950 - 40 * a, { size: 130, fam: 'Inter', weight: 900, color: '#FF5A1F', stroke: '#111', strokeW: 16, align: 'center', alpha: 1 - a * a, boil: 0 }); }
    if (asking) {
      const p = ease.outBack(clamp((t - wordT('ask', 3)) / 0.3), 3);
      ctx.save(); ctx.translate(CX + 160, 820); ctx.rotate(0.05); ctx.scale(p, p);
      G.rrect(ctx, -200, -55, 400, 110, 30, { fill: '#FFD23F', lw: 6, seed: 980 });
      G.text(ctx, 'NI AIRE NI VOZ', 0, 22, { size: 56, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 });
      ctx.restore();
    }
    headline(ctx, t, L.hook.at, '¿QUÉ HARÍAS SI', { size: 84, t1: L.ask.at - 0.01, sub: 'TE ATRAGANTAS ESTANDO SOLO?', subColor: '#FFD23F' });
    headline(ctx, t, L.ask.at, '¿TOMAS AGUA?', { size: 110 });
    if (t < ev.bite) headline(ctx, t, 0, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE ATRAGANTAS ESTANDO SOLO?', subColor: '#FFD23F' });
  }
  function glass(ctx, x, y, s) { G.poly(ctx, [[x - 34 * s, y - 60 * s], [x + 34 * s, y - 60 * s], [x + 26 * s, y + 60 * s], [x - 26 * s, y + 60 * s]], { fill: 'rgba(200,235,255,0.85)', lw: 5, seed: 440 }); G.poly(ctx, [[x - 30 * s, y - 20 * s], [x + 30 * s, y - 20 * s], [x + 26 * s, y + 56 * s], [x - 26 * s, y + 56 * s]], { fill: '#4FB6FF', lw: 0, seed: 441 }); }
  function sceneMovie(ctx, t) {
    const myth = t < L.error.at + 1.2;
    if (myth) {
      dining(ctx, t, { dim: 0.08 });
      P3(ctx, { x: HX, y: FLOOR, s: 1.55, pose: 'stand', style: HERO, eyes: 'closed', brows: 'worried', mouth: 'o', handR: [70, -500], handL: NECK[0], blush: 1, sweat: 1, headRot: -0.15 });
      ctx.save(); ctx.translate(HX + 1.55 * 75, FLOOR - 1.55 * 520); ctx.rotate(-2.2); glass(ctx, 0, 0, 1.2); ctx.restore();
      G.text(ctx, 'LO QUE TODOS HARÍAN', CX, 470, { size: 66, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 11, align: 'center', boil: 0 });
      [['¡UN VASO', 7], ['DE AGUA!', 9]].forEach(([wd, wi], i) => {
        const tw = wordT('movie', wi);
        if (t >= tw) { const p = ease.outBack(clamp((t - tw) / 0.25), 3); ctx.save(); ctx.translate(CX + 170, 640 + i * 90); ctx.scale(p, p); G.text(ctx, wd, 0, 0, { size: 64, fam: 'Inter', weight: 900, color: '#FFD23F', stroke: '#111', strokeW: 11, align: 'center', boil: 0 }); ctx.restore(); }
      });
      stamp(ctx, t, ev.stamp1, 'ERROR');
    } else {
      // the airway diagram: food blocks the tube, the water can't pass either
      ctx.fillStyle = '#5A1E2A'; ctx.fillRect(0, 0, W, H);
      G.rays(ctx, CX, 1000, { n: 16, r0: 0, r1: 1400, color: 'rgba(255,150,150,0.08)', lw: 80, spin: t * 0.1 });
      G.rrect(ctx, CX - 110, 560, 220, 1000, 100, { fill: '#F2A6A6', lw: 8, seed: 450 });
      G.rrect(ctx, CX - 70, 600, 140, 920, 70, { fill: '#C9606A', lw: 0, seed: 451 });
      G.ellipse(ctx, CX, 1060, 80, 66, { fill: '#E8B85A', lw: 7, seed: 452 });
      const d = ((t * 0.8) % 1); const wy = lerp(640, 960, Math.min(1, d * 1.6));
      G.shape(ctx, [[CX, wy - 50], [CX + 30, wy], [CX, wy + 30], [CX - 30, wy]], { fill: '#4FB6FF', lw: 5, seed: 453 });
      if (d > 0.6) G.text(ctx, '✕', CX + 150, 1000, { size: 120, weight: 900, color: '#FF3B30', stroke: '#FFF', strokeW: 10, align: 'center', boil: 0 });
      headline(ctx, t, L.error.at + 1.2, 'SI NO PASA EL AIRE', { size: 84, y: SAFE.y + 60, sub: 'TAMPOCO EL AGUA', subColor: '#8FD3FF' });
    }
  }
  function sceneRope(ctx, t) {
    const no = t >= L.nope.at;
    dining(ctx, t, { dim: 0.05 });
    const pat = Math.max(0, Math.sin(t * 8));
    P3(ctx, { x: HX + 330, y: FLOOR, s: 1.45, pose: 'stand', style: FRIEND, eyes: 'normal', mouth: 'flat', brows: 'worried', handL: [-250, -330 - pat * 60], look: -0.5 });
    P3(ctx, { x: HX, y: FLOOR, s: 1.5, pose: 'stand', style: HERO, eyes: no ? 'closed' : 'wide', brows: 'worried', mouth: 'o', handL: NECK[0], handR: NECK[1], blush: 1 });
    if (Math.sin(t * 8) > 0.9) G.text(ctx, '¡PAF!', HX + 200, 860, { size: 70, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 10, align: 'center', boil: 0 });
    headline(ctx, t, L.rope.at, '¿PALMADAS\nESTANDO DERECHO?', { size: 86 });
    if (t >= ev.stamp2) stamp(ctx, t, ev.stamp2, 'TAMPOCO');
  }
  const STEPS = [
    { k: 's1', n: '1', title: 'TOSE FUERTE', sub: 'si puedes toser' },
    { k: 's2', n: '2', title: 'PUÑO EN LA PANZA', sub: 'arriba del ombligo' },
    { k: 's3', n: '3', title: 'USA UNA SILLA', sub: 'empuja adentro y arriba' },
    { k: 's4', n: '4', title: 'LLAMA A EMERGENCIAS', sub: 'aunque ya estés bien' },
  ];
  function icon(ctx, i, x, y, t) {
    if (i === 0) { G.ellipse(ctx, x - 16, y, 30, 30, { fill: '#E9B48A', lw: 4, seed: 540 }); for (let k = 0; k < 3; k++) G.line(ctx, [[x + 20, y - 16 + k * 16], [x + 54, y - 24 + k * 24]], { color: '#555', lw: 5, seed: 541 + k }); }
    if (i === 1) { G.rrect(ctx, x - 34, y - 30, 68, 60, 18, { fill: '#E9B48A', lw: 5, seed: 545 }); for (let k = 0; k < 3; k++) G.line(ctx, [[x - 20 + k * 18, y - 30], [x - 20 + k * 18, y - 10]], { color: '#B8805A', lw: 4, seed: 546 + k }); }
    if (i === 2) { ctx.save(); ctx.translate(x, y + 50); chair(ctx, 0, 0, 0.45); ctx.restore(); }
    if (i === 3) { G.rrect(ctx, x - 22, y - 40, 44, 80, 10, { fill: '#333', lw: 4, seed: 547 }); G.rrect(ctx, x - 16, y - 32, 32, 52, 4, { fill: '#8FD3FF', lw: 0, seed: 548 }); }
  }
/*STEPS*/
  function sceneDry(ctx, t) {
    const n = t >= L.never.at;
    ctx.fillStyle = n ? '#1E7A3C' : '#1D3A5A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 16, r0: 0, r1: 1400, color: 'rgba(255,255,255,0.07)', lw: 80, spin: t * 0.15 });
    if (!n) {
      P3(ctx, { x: CX, y: 1480, s: 1.6, pose: 'stand', style: HERO, eyes: 'wide', brows: 'worried', mouth: 'o', handL: NECK[0], handR: NECK[1], blush: 1 });
      if (t >= wordT('dry', 8)) { ctx.save(); ctx.strokeStyle = '#FFD23F'; ctx.lineWidth = 14; ctx.beginPath(); ctx.ellipse(CX, 1480 - 1.6 * 310, 150, 90, 0, 0, Math.PI * 2); ctx.stroke(); ctx.restore(); }
      headline(ctx, t, wordT('dry', 4), 'SEÑAL UNIVERSAL', { size: 90, y: SAFE.y + 60, sub: 'MANOS EN EL CUELLO', subColor: '#FFD23F' });
    } else {
      // the friend comes in to help from behind
      P3(ctx, { x: CX + 90, y: 1480, s: 1.55, pose: 'stand', style: FRIEND, eyes: 'normal', brows: 'worried', mouth: 'flat', handL: [-200, -250], handR: [-140, -250] });
      P3(ctx, { x: CX - 60, y: 1480, s: 1.5, pose: 'stand', style: HERO, eyes: 'closed', brows: 'worried', mouth: 'o', handL: NECK[0], handR: NECK[1], blush: 0.8 });
      headline(ctx, t, L.never.at, '¡AYÚDALO', { size: 100, y: SAFE.y + 60, sub: 'ENSEGUIDA!', subColor: '#FFD23F' });
    }
  }
/*CTA*/
  function sceneHookLoop(ctx, t) {
    dining(ctx, t);
    P3(ctx, { x: HX, y: FLOOR, s: 1.55, pose: 'stand', style: HERO, eyes: 'happy', brows: 'neutral', mouth: 'grin', handR: [140, -380] });
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE ATRAGANTAS ESTANDO SOLO?', subColor: '#FFD23F' });
  }

