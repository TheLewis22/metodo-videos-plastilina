// THE FILM: ¿Qué harías si te agarra una tormenta eléctrica?  Every visual is a pure function of t.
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
  function sceneCta(ctx, t) {
    ctx.fillStyle = '#F07A2A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 20, r0: 0, r1: 1500, color: 'rgba(255,210,63,0.25)', lw: 70, spin: t * 0.2 });
    P3(ctx, { x: CX, y: 1520, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: VO ? Subs.mouth(VO, t, 'narrador') : 'grin', gesture: 'point', blush: 0.5 });
    headline(ctx, t, L.cta.at, '¿TÚ HABRÍAS\nIDO AL ÁRBOL?', { size: 92, color: '#FFFFFF' });
    const p = ease.outBack(clamp((t - wordT('cta', 4)) / 0.35), 2.5);
    if (p > 0) { ctx.save(); ctx.translate(CX + 200, 760); ctx.scale(p, p); G.rrect(ctx, -190, -70, 380, 140, 40, { fill: '#FFFFFF', lw: 6, seed: 800 }); G.poly(ctx, [[-60, 66], [-110, 130], [-10, 66]], { fill: '#FFFFFF', lw: 6, seed: 801 }); G.text(ctx, 'COMENTA', 0, 22, { size: 62, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 }); ctx.restore(); }
  }


  function sceneHookLoop(ctx, t) {
    field(ctx, t);
    P3(ctx, { x: HX, y: FIELD, s: 1.5, pose: 'stand', style: HERO, eyes: 'normal', brows: 'neutral', mouth: 'flat', sweat: 0.6 });
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE AGARRA UNA TORMENTA?', subColor: '#FFD23F' });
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
