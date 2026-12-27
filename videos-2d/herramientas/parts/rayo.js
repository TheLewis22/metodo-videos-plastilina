  // ---------------- the set: an open field in a storm ----------------
  const TREEX = SAFE.x + SAFE.w - 170, FIELD = 1330;
  function bolt(ctx, x0, y0, x1, y1, seed, { w = 14, alpha = 1 } = {}) {
    const pts = [[x0, y0]]; const n = 9;
    for (let i = 1; i < n; i++) { const u = i / n; pts.push([lerp(x0, x1, u) + (U.hash(seed, i) - 0.5) * 120 * Math.abs(y1 - y0) / (Math.abs(y1 - y0) + Math.abs(x1 - x0)), lerp(y0, y1, u) + (U.hash(seed, i + 50) - 0.5) * 120 * Math.abs(x1 - x0) / (Math.abs(y1 - y0) + Math.abs(x1 - x0))]); }
    pts.push([x1, y1]);
    ctx.save(); ctx.globalAlpha = alpha; ctx.shadowColor = '#BFE6FF'; ctx.shadowBlur = 40;
    G.line(ctx, pts, { color: '#FFFFFF', lw: w, seed }); ctx.restore();
  }
  function field(ctx, t, { flash = 0, tree = true, dim = 0 } = {}) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#2B3245'); g.addColorStop(0.6, '#56617A'); g.addColorStop(1, '#56617A');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // clouds
    for (let i = 0; i < 8; i++) { ctx.fillStyle = 'rgba(30,34,48,0.8)'; ctx.beginPath(); ctx.ellipse((i * 170 + t * 20) % (W + 300) - 150, 260 + (i % 3) * 60, 220, 110, 0, 0, Math.PI * 2); ctx.fill(); }
    blurred(ctx, (c) => { G.poly(c, [[-40, 1100], [300, 1000], [700, 1060], [W + 40, 980], [W + 40, 1200], [-40, 1200]], { fill: '#3E5A3A', lw: 0, seed: 370 }); }, 6);
    G.poly(ctx, [[-40, 1150], [W + 40, 1120], [W + 40, H + 40], [-40, H + 40]], { fill: '#5E8A45', lw: 4, seed: 380 });
    if (tree) vol(ctx, (c) => {
      G.rrect(c, TREEX - 34, 760, 68, FIELD - 760 + 20, 20, { fill: '#5A3E26', lw: 6, seed: 390 });
      for (const [dx, dy, r] of [[0, 700, 190], [-130, 800, 140], [130, 800, 140], [0, 560, 140]]) G.ellipse(c, TREEX + dx, dy, r, r * 0.85, { fill: '#2F6B30', lw: 6, seed: 391 + dx });
    }, { d: 12 });
    // rain
    ctx.save(); ctx.strokeStyle = 'rgba(200,220,255,0.35)'; ctx.lineWidth = 3;
    for (let i = 0; i < 90; i++) { const x = (U.hash(i, 3) * W + t * 200) % W, y = (U.hash(i, 4) * H + t * 1800) % H; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 14, y + 50); ctx.stroke(); }
    ctx.restore();
    if (flash > 0) { ctx.fillStyle = `rgba(230,240,255,${0.55 * flash})`; ctx.fillRect(0, 0, W, H); }
    if (dim) { ctx.fillStyle = `rgba(10,10,20,${dim})`; ctx.fillRect(0, 0, W, H); }
  }
/*HS*/
  // ---------------- scenes ----------------
  const HX = 470;
  function sceneHook(ctx, t) {
    const hit = t >= ev.bite;
    const fl = hit ? Math.exp(-(t - ev.bite) * 5) : 0;
    ctx.save(); if (hit) { const sh = 12 * fl; ctx.translate(U.noise1(t * 40, 1) * sh, U.noise1(t * 40, 2) * sh); }
    field(ctx, t, { flash: fl });
    if (hit && t < ev.bite + 0.35) bolt(ctx, 300, 200, 180, 1150, 7);
    const asking = t >= L.ask.at;
    P3(ctx, { x: HX, y: FIELD, s: 1.5, pose: 'stand', style: HERO, eyes: hit ? 'wide' : 'normal', brows: hit ? 'worried' : 'neutral', mouth: hit ? 'o' : 'flat', look: hit ? -0.4 : 0, sweat: 0.6, gesture: hit && !asking ? 'cheer' : null });
    ctx.restore();
    if (hit && t < ev.bite + 1.0) { const a = (t - ev.bite) / 1.0; G.text(ctx, '¡BRRUM!', CX + 80, 1000 - 40 * a, { size: 120, fam: 'Inter', weight: 900, color: '#FFE14D', stroke: '#111', strokeW: 16, align: 'center', alpha: 1 - a * a, boil: 0 }); }
    if (asking) {
      const p = ease.outBack(clamp((t - wordT('ask', 7)) / 0.3), 3);
      ctx.save(); ctx.translate(TREEX - 60, 470 + 120); ctx.rotate(0.06); ctx.scale(p, p);
      G.rrect(ctx, -170, -55, 340, 110, 30, { fill: '#FFD23F', lw: 6, seed: 980 });
      G.text(ctx, '¿EL ÁRBOL?', 0, 22, { size: 60, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 });
      ctx.restore();
    }
    headline(ctx, t, L.hook.at, '¿QUÉ HARÍAS SI', { size: 84, t1: L.ask.at - 0.01, sub: 'TE AGARRA UNA TORMENTA?', subColor: '#FFD23F' });
    headline(ctx, t, L.ask.at, '¿TE CUBRES\nBAJO UN ÁRBOL?', { size: 92 });
    if (t < ev.bite) headline(ctx, t, 0, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE AGARRA UNA TORMENTA?', subColor: '#FFD23F' });
  }
  function sceneMovie(ctx, t) {
    const myth = t < L.error.at + 1.2;
    const strike = L.error.at + 1.2;
    const fl = t >= strike ? Math.exp(-(t - strike) * 5) : 0;
    field(ctx, t, { dim: myth ? 0.1 : 0, flash: fl });
    const run = ease.inOutCubic(clamp((t - ev.movieIn) / 3));
    const hx = lerp(HX - 150, TREEX - 330, run);
    if (!myth && t < strike + 0.6) bolt(ctx, TREEX + 40, 0, TREEX, 600, 11);
    if (!myth && Math.sin(t * 30) > -0.3) bolt(ctx, TREEX - 40, 900, hx + 110, FIELD - 430, 12 + Math.floor(t * 8), { w: 9 });
    P3(ctx, { x: hx, y: FIELD, s: 1.4, pose: run < 1 ? 'walk' : 'stand', walk: t * 2.4, style: HERO, eyes: myth ? 'happy' : 'wide', brows: 'worried', mouth: myth ? 'smile' : 'o', sweat: 0.6 });
    if (myth) {
      G.text(ctx, 'LO QUE TODOS HARÍAN', CX, 470, { size: 66, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 11, align: 'center', boil: 0 });
      [['¡AL ÁRBOL', 7], ['MÁS GRANDE!', 9]].forEach(([wd, wi], i) => {
        const tw = wordT('movie', wi);
        if (t >= tw) { const p = ease.outBack(clamp((t - tw) / 0.25), 3); ctx.save(); ctx.translate(CX - 120, 600 + i * 90); ctx.scale(p, p); G.text(ctx, wd, 0, 0, { size: 62, fam: 'Inter', weight: 900, color: '#FFD23F', stroke: '#111', strokeW: 11, align: 'center', boil: 0 }); ctx.restore(); }
      });
      stamp(ctx, t, ev.stamp1, 'ERROR');
    } else {
      headline(ctx, t, strike, 'EL RAYO SALTA', { size: 96, y: SAFE.y + 60, sub: 'DEL ÁRBOL A TI', subColor: '#BFE6FF' });
    }
  }
  function sceneRope(ctx, t) {
    const no = t >= L.nope.at;
    field(ctx, t, { tree: false, flash: no ? Math.exp(-(t - L.nope.at) * 5) : 0 });
    if (no) { const k = (t * 1.5) % 1; for (let i = 0; i < 3; i++) { const r = ((k + i / 3) % 1) * 500; ctx.save(); ctx.strokeStyle = `rgba(190,230,255,${1 - r / 500})`; ctx.lineWidth = 8; ctx.beginPath(); ctx.ellipse(200, FIELD + 60, r, r * 0.25, 0, 0, Math.PI * 2); ctx.stroke(); ctx.restore(); } if (t < L.nope.at + 0.35) bolt(ctx, 260, 0, 200, FIELD + 40, 21); }
    ctx.save(); ctx.translate(SAFE.x + SAFE.w - 60, FIELD + 40); ctx.rotate(-Math.PI / 2 + 0.05); ctx.translate(-(SAFE.x + SAFE.w - 60), -(FIELD + 40));
    P3(ctx, { x: SAFE.x + SAFE.w - 60, y: FIELD + 40, s: 1.2, pose: 'stand', style: HERO, eyes: no ? 'wide' : 'closed', mouth: no ? 'o' : 'flat', brows: 'worried' });
    ctx.restore();
    headline(ctx, t, L.rope.at, '¿ECHARTE\nEN EL SUELO?', { size: 96 });
    if (t >= ev.stamp2) stamp(ctx, t, ev.stamp2, 'TAMPOCO');
  }
  const STEPS = [
    { k: 's1', n: '1', title: 'AUTO O EDIFICIO', sub: 'entra si hay uno cerca' },
    { k: 's2', n: '2', title: 'LEJOS DE ÁRBOLES', sub: 'postes, metal y agua' },
    { k: 's3', n: '3', title: 'AGÁCHATE', sub: 'pies juntos, cabeza abajo' },
    { k: 's4', n: '4', title: 'ESPERA 30 MIN', sub: 'tras el último trueno' },
  ];
  function icon(ctx, i, x, y, t) {
    if (i === 0) { G.rrect(ctx, x - 56, y - 10, 112, 40, 14, { fill: '#3A7BD5', lw: 4, seed: 540 }); G.rrect(ctx, x - 32, y - 36, 64, 30, 10, { fill: '#5B9BE5', lw: 4, seed: 541 }); G.ellipse(ctx, x - 30, y + 32, 14, 14, { fill: '#222', lw: 0, seed: 542 }); G.ellipse(ctx, x + 30, y + 32, 14, 14, { fill: '#222', lw: 0, seed: 543 }); }
    if (i === 1) { G.rrect(ctx, x - 8, y - 10, 16, 50, 4, { fill: '#5A3E26', lw: 3, seed: 544 }); G.ellipse(ctx, x, y - 20, 36, 32, { fill: '#2F6B30', lw: 4, seed: 545 }); G.line(ctx, [[x - 50, y - 50], [x + 50, y + 45]], { color: '#E02A2A', lw: 9, seed: 546 }); }
    if (i === 2) { G.ellipse(ctx, x, y - 26, 18, 18, { fill: '#E9B48A', lw: 4, seed: 547 }); G.rrect(ctx, x - 30, y - 10, 60, 44, 18, { fill: '#F07A2A', lw: 4, seed: 548 }); }
    if (i === 3) { G.ellipse(ctx, x, y, 40, 40, { fill: '#FFFFFF', lw: 5, seed: 549 }); G.line(ctx, [[x, y], [x, y - 26]], { color: '#111', lw: 5, seed: 550 }); G.line(ctx, [[x, y], [x + 18, y]], { color: '#111', lw: 5, seed: 551 }); }
  }
/*STEPS*/
  function sceneDry(ctx, t) {
    const n = t >= L.never.at;
    ctx.fillStyle = '#1E2438'; ctx.fillRect(0, 0, W, H);
    // a tall skyscraper with its antenna
    vol(ctx, (c) => { G.rrect(c, CX - 120, 700, 240, H, 8, { fill: '#8A93A8', lw: 6, seed: 700 }); G.rrect(c, CX - 70, 560, 140, 160, 6, { fill: '#9AA3B8', lw: 5, seed: 701 }); G.rrect(c, CX - 10, 380, 20, 190, 4, { fill: '#C9D1DC', lw: 4, seed: 702 }); for (let r = 0; r < 12; r++) for (let k = 0; k < 4; k++) G.rrect(c, CX - 95 + k * 50, 740 + r * 90, 30, 50, 4, { fill: '#F4E37A', lw: 0, seed: 710 + r * 4 + k }); });
    const ph = (t * 1.3) % 1;
    if (ph < 0.12) { bolt(ctx, CX - 200, 0, CX, 380, 30 + Math.floor(t * 1.3)); ctx.fillStyle = 'rgba(230,240,255,0.25)'; ctx.fillRect(0, 0, W, H); }
    if (!n) {
      headline(ctx, t, wordT('dry', 3), 'SÍ CAE DOS VECES', { size: 86, y: SAFE.y + 60, sub: 'EN EL MISMO LUGAR', subColor: '#BFE6FF' });
      if (t >= wordT('dry', 13)) { const p = ease.outBack(clamp((t - wordT('dry', 13)) / 0.3), 3); ctx.save(); ctx.translate(CX, 1250); ctx.scale(p, p); G.rrect(ctx, -230, -60, 460, 120, 30, { fill: '#FFD23F', lw: 6, seed: 980 }); G.text(ctx, '~20 AL AÑO', 0, 24, { size: 66, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 }); ctx.restore(); }
    } else headline(ctx, t, L.never.at, 'LO MÁS ALTO', { size: 96, y: SAFE.y + 60, sub: 'ES LO MÁS PELIGROSO', subColor: '#FFB07A' });
  }
/*CTA*/
  function sceneHookLoop(ctx, t) {
    field(ctx, t);
    P3(ctx, { x: HX, y: FIELD, s: 1.5, pose: 'stand', style: HERO, eyes: 'normal', brows: 'neutral', mouth: 'flat', sweat: 0.6 });
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE AGARRA UNA TORMENTA?', subColor: '#FFD23F' });
  }

