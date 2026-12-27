// THE FILM: ¿Qué harías si te atragantas estando solo?  Every visual is a pure function of t.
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
  function sceneCta(ctx, t) {
    ctx.fillStyle = '#F07A2A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 20, r0: 0, r1: 1500, color: 'rgba(255,210,63,0.25)', lw: 70, spin: t * 0.2 });
    P3(ctx, { x: CX, y: 1520, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: VO ? Subs.mouth(VO, t, 'narrador') : 'grin', gesture: 'point', blush: 0.5 });
    headline(ctx, t, L.cta.at, '¿TÚ SABÍAS\nLO DE LA SILLA?', { size: 92, color: '#FFFFFF' });
    const p = ease.outBack(clamp((t - wordT('cta', 4)) / 0.35), 2.5);
    if (p > 0) { ctx.save(); ctx.translate(CX + 200, 760); ctx.scale(p, p); G.rrect(ctx, -190, -70, 380, 140, 40, { fill: '#FFFFFF', lw: 6, seed: 800 }); G.poly(ctx, [[-60, 66], [-110, 130], [-10, 66]], { fill: '#FFFFFF', lw: 6, seed: 801 }); G.text(ctx, 'COMENTA', 0, 22, { size: 62, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 }); ctx.restore(); }
  }


  function sceneHookLoop(ctx, t) {
    dining(ctx, t);
    P3(ctx, { x: HX, y: FLOOR, s: 1.55, pose: 'stand', style: HERO, eyes: 'happy', brows: 'neutral', mouth: 'grin', handR: [140, -380] });
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TE ATRAGANTAS ESTANDO SOLO?', subColor: '#FFD23F' });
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
