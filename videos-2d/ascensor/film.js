// THE FILM: ¿Qué harías si el ascensor se cae?  Every visual is a pure function of t.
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

  // ---------------- the set: inside an elevator ----------------
  const RAIL = GROUND - 470;
  const floorAt = (t) => { // the floor number on the display
    if (t < ev.bite) return 10;
    return Math.max(1, 10 - Math.floor((t - ev.bite) * 1.1));
  };
  function elevator(ctx, t, { fall = 0, floor = 10, dim = 0, flicker = 0, panel = true } = {}) {
    // back wall: brushed steel
    const g = ctx.createLinearGradient(0, 0, W, 0);
    g.addColorStop(0, '#5F6A78'); g.addColorStop(0.5, '#A9B3BF'); g.addColorStop(1, '#5A6472');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // panels
    for (let i = 0; i < 4; i++) { const x = 40 + i * 260; G.rrect(ctx, x, 150, 240, GROUND - 190, 10, { fill: 'rgba(255,255,255,0.06)', lw: 3, stroke: 'rgba(30,35,45,0.5)', seed: 400 + i }); }
    // brushed streaks
    ctx.save(); ctx.globalAlpha = 0.08; ctx.fillStyle = '#FFFFFF'; for (let i = 0; i < 40; i++) { const x = (i * 97) % W; ctx.fillRect(x, 140, 2, GROUND - 160); } ctx.restore();
    // falling: light from the shaft sweeps up the wall
    if (fall > 0) {
      ctx.save(); ctx.globalCompositeOperation = 'screen';
      for (let i = 0; i < 5; i++) { const y = H - ((t * 1500 + i * 420) % (H + 300)); ctx.fillStyle = `rgba(255,240,200,${0.16 * fall})`; ctx.fillRect(0, y, W, 60); }
      ctx.restore();
    }
    // handrail
    G.rrect(ctx, 30, RAIL - 14, W - 60, 28, 14, { fill: '#D9DEE5', lw: 5, seed: 420 });
    // the floor-number display and button panel (left wall side, inside the safe area)
    const dx = SAFE.x + 40, dy = 640;
    if (panel) {
    G.rrect(ctx, dx, dy, 190, 120, 16, { fill: '#111418', lw: 5, seed: 430 });
    const blink = fall > 0 && Math.sin(t * 18) > 0;
    G.text(ctx, String(floor), dx + 95, dy + 92, { size: 92, fam: 'Inter', weight: 900, color: fall > 0 ? (blink ? '#FF3B30' : '#FF8A80') : '#FFB020', align: 'center', boil: 0 });
    if (fall > 0) G.text(ctx, '▼', dx + 160, dy + 40, { size: 34, weight: 900, color: '#FF3B30', align: 'center', boil: 0 });
    G.rrect(ctx, dx + 40, dy + 150, 110, 300, 14, { fill: '#C4CBD4', lw: 4, seed: 431 });
    for (let i = 0; i < 4; i++) G.ellipse(ctx, dx + 95, dy + 195 + i * 64, 22, 22, { fill: i === 3 ? '#E02A2A' : '#EEF1F5', lw: 4, seed: 432 + i });
    }
    // floor
    G.poly(ctx, [[-40, GROUND - 30], [W + 40, GROUND - 30], [W + 40, H + 40], [-40, H + 40]], { fill: '#3A3F47', lw: 4, seed: 440 });
    for (let i = 0; i < 7; i++) G.line(ctx, [[i * 180 - 60, GROUND - 30], [i * 260 - 340, H]], { color: 'rgba(0,0,0,0.25)', lw: 4, seed: 441 + i });
    // ceiling light
    const on = flicker > 0 ? (U.noise1(t * 25, 3) > -0.3 ? 1 : 0.35) : 1;
    G.rrect(ctx, W / 2 - 260, 120, 520, 40, 20, { fill: on > 0.5 ? '#FFFBEA' : '#8A8F98', lw: 4, seed: 450 });
    if (on < 1) { ctx.fillStyle = 'rgba(10,15,30,0.35)'; ctx.fillRect(0, 0, W, H); }
    if (dim) { ctx.fillStyle = `rgba(10,15,30,${dim})`; ctx.fillRect(0, 0, W, H); }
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
  function shake(ctx, t, t0, amt = 14, decay = 5) {
    if (t < t0) return;
    const sh = amt * Math.exp(-(t - t0) * decay);
    ctx.translate(U.noise1(t * 40, 1) * sh, U.noise1(t * 40, 2) * sh);
  }

  // ---------------- scenes ----------------
  const HX = 600; // hero x inside the car
  function sceneHook(ctx, t) {
    const hit = t >= ev.bite;
    ctx.save(); if (hit) { const fallShake = 5 + 9 * Math.exp(-(t - ev.bite) * 3); ctx.translate(U.noise1(t * 30, 1) * fallShake, U.noise1(t * 30, 2) * fallShake); }
    elevator(ctx, t, { fall: hit ? 1 : 0, floor: floorAt(t), flicker: hit ? 1 : 0 });
    const asking = t >= L.ask.at;
    const lift = hit ? 40 * Math.min(1, (t - ev.bite) / 0.4) + 8 * Math.sin(t * 7) : 0; // weightless: he floats a little
    P3(ctx, {
      x: HX, y: GROUND + 20 - lift, s: 1.62, pose: 'stand', style: HERO,
      eyes: hit ? 'wide' : 'normal', brows: hit ? 'worried' : 'neutral', mouth: hit ? (asking ? 'wavy' : 'o') : 'smile',
      look: hit ? -0.3 : 0.2, sweat: hit ? 1 : 0, gesture: hit ? 'cheer' : null, blush: hit ? 0.4 : 0,
    });
    ctx.restore();
    if (hit && t < ev.bite + 1.0) {
      const a = (t - ev.bite) / 1.0;
      G.rays(ctx, CX, 560, { n: 14, r0: 60, r1: 60 + 180 * ease.outQuad(a), color: '#FFF2A8', lw: 12, alpha: 1 - a });
      G.text(ctx, '¡CRAC!', CX + 120, 1080 - 40 * a, { size: 130, fam: 'Inter', weight: 900, color: '#FF3B30', stroke: '#111', strokeW: 18, align: 'center', alpha: 1 - a * a, boil: 0 });
    }
    if (asking) { // "10 PISOS" badge
      const p = ease.outBack(clamp((t - wordT('ask', 2)) / 0.3), 3);
      ctx.save(); ctx.translate(SAFE.x + SAFE.w - 150, 760); ctx.rotate(0.08); ctx.scale(p, p);
      G.rrect(ctx, -140, -60, 280, 120, 30, { fill: '#FFD23F', lw: 6, seed: 980 });
      G.text(ctx, '10 PISOS', 0, 22, { size: 60, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 });
      ctx.restore();
    }
    headline(ctx, t, L.hook.at, '¿QUÉ HARÍAS SI', { size: 84, t1: L.ask.at - 0.01, sub: 'EL ASCENSOR SE CAE?', subColor: '#FFD23F' });
    headline(ctx, t, L.ask.at, '¿SALTAS ANTES\nDEL GOLPE?', { size: 96 });
    if (t < ev.bite) headline(ctx, t, 0, '¿QUÉ HARÍAS SI', { size: 84, sub: 'EL ASCENSOR SE CAE?', subColor: '#FFD23F' });
  }

  function shaftCar(ctx, x, y, s, t, { jump = 0, cables = 0, brake = 0 } = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    vol(ctx, (c) => {
      G.rrect(c, -170, -260, 340, 380, 18, { fill: '#9AA4B1', lw: 6, seed: 700 });
      G.rrect(c, -140, -230, 280, 320, 10, { fill: '#D8DEE6', lw: 4, seed: 701 });
    }, { d: 10, drop: 0.25 });
    // a tiny hero inside
    P3(ctx, { x: 0, y: 80 - jump * 60, s: 0.55, pose: 'stand', style: HERO, eyes: 'wide', mouth: 'o', gesture: 'cheer' });
    ctx.restore();
  }
  function speedLines(ctx, t, x0, x1, alpha = 0.4) {
    for (let i = 0; i < 14; i++) { const x = lerp(x0, x1, (i * 0.618) % 1); const y = ((t * 2200 + i * 260) % (H + 400)) - 200; G.line(ctx, [[x, y], [x, y - 160]], { color: `rgba(255,255,255,${alpha})`, lw: 6, seed: 720 + i }); }
  }
  function sceneMovie(ctx, t) {
    const myth = t < L.error.at + 1.2;
    if (myth) {
      ctx.save(); ctx.translate(U.noise1(t * 30, 1) * 5, U.noise1(t * 30, 2) * 5);
      elevator(ctx, t, { fall: 1, floor: 3, dim: 0.15, panel: false });
      const jp = Math.max(0, Math.sin(t * 4.2));
      P3(ctx, { x: 780, y: 1450 - jp * 130, s: 1.55, pose: 'stand', style: HERO, eyes: 'closed', mouth: 'grin', gesture: 'cheer', sweat: 0.6 });
      ctx.restore();
      G.text(ctx, 'LO QUE TODOS PIENSAN', CX, 470, { size: 66, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 11, align: 'center', boil: 0 });
      [['¡SALTAR', 6], ['EN EL ÚLTIMO', 8], ['SEGUNDO!', 10]].forEach(([w, wi], i) => {
        const tw = wordT('movie', wi);
        if (t >= tw) { const p = ease.outBack(clamp((t - tw) / 0.25), 3); ctx.save(); ctx.translate(SAFE.x + 230, 820 + i * 100); ctx.rotate((i - 1) * 0.05); ctx.scale(p, p); G.text(ctx, w, 0, 0, { size: 58, fam: 'Inter', weight: 900, color: '#FFD23F', stroke: '#111', strokeW: 11, align: 'center', boil: 0 }); ctx.restore(); }
      });
      stamp(ctx, t, ev.stamp1, 'ERROR');
    } else {
      // the truth: jumping inside a falling car, you keep falling
      ctx.fillStyle = '#1D2A44'; ctx.fillRect(0, 0, W, H);
      G.rrect(ctx, CX - 260, -40, 520, H + 80, 0, { fill: '#2A3A5C', lw: 0, seed: 710 });
      G.line(ctx, [[CX - 230, -20], [CX - 230, H]], { color: '#56657F', lw: 14, seed: 711 });
      G.line(ctx, [[CX + 230, -20], [CX + 230, H]], { color: '#56657F', lw: 14, seed: 712 });
      speedLines(ctx, t, CX - 200, CX + 200, 0.35);
      const jp = Math.max(0, Math.sin(t * 4.2));
      shaftCar(ctx, CX, 950, 1.25, t, { jump: jp });
      // two speed tags, almost the same
      const tag = (y, label, v, col, t0) => {
        if (t < t0) return; const p = ease.outBack(clamp((t - t0) / 0.3), 2.5);
        ctx.save(); ctx.translate(CX, y); ctx.scale(p, p);
        G.rrect(ctx, -330, -58, 660, 116, 28, { fill: '#FFFFFF', lw: 6, seed: 730 + y });
        G.text(ctx, label, -300, 18, { size: 46, fam: 'Inter', weight: 900, color: '#111', boil: 0 });
        G.text(ctx, v, 300, 20, { size: 58, fam: 'Inter', weight: 900, color: col, align: 'right', boil: 0 });
        ctx.restore();
      };
      tag(1180, 'ASCENSOR ↓', '85 km/h', '#E02A2A', wordT('error', 7));
      tag(1310, 'TÚ SALTANDO ↓', '75 km/h', '#E02A2A', wordT('error', 11));
      headline(ctx, t, L.error.at + 1.2, 'SIGUES CAYENDO', { size: 90, y: SAFE.y + 60, sub: 'IGUAL DE RÁPIDO', subColor: '#8FD3FF' });
    }
  }

  function sceneRope(ctx, t) {
    ctx.save(); ctx.translate(U.noise1(t * 30, 1) * 5, U.noise1(t * 30, 2) * 5);
    elevator(ctx, t, { fall: 1, floor: 2, dim: 0.1 });
    const no = t >= L.nope.at;
    P3(ctx, { x: HX, y: 1450, s: 1.55, pose: 'stand', style: HERO, eyes: no ? 'closed' : 'wide', brows: 'worried', mouth: no ? 'wavy' : 'flat', handR: [210, -375], handL: [-210, -375], sweat: 0.8 });
    ctx.restore();
    if (no) { // knees light up red
      const k = 0.55 + 0.45 * Math.sin(t * 10);
      for (const dx of [-38, 38]) { const g = ctx.createRadialGradient(HX + dx * 1.55, 1450 - 150, 0, HX + dx * 1.55, 1450 - 150, 110); g.addColorStop(0, `rgba(255,40,40,${0.8 * k})`); g.addColorStop(1, 'rgba(255,40,40,0)'); ctx.fillStyle = g; ctx.fillRect(HX - 300, 1100, 600, 400); }
    }
    headline(ctx, t, L.rope.at, '¿DE PIE Y\nAGARRADO?', { size: 96 });
    if (t >= ev.stamp2) stamp(ctx, t, ev.stamp2, 'TAMPOCO');
  }

  const STEPS = [
    { k: 's1', n: '1', title: 'BOCA ARRIBA', sub: 'acostado en el piso' },
    { k: 's2', n: '2', title: 'ESTIRA EL CUERPO', sub: 'reparte el golpe' },
    { k: 's3', n: '3', title: 'CUBRE TU CABEZA', sub: 'con los brazos' },
    { k: 's4', n: '4', title: 'TOCA LA ALARMA', sub: 'y espera ayuda' },
  ];
  function icon(ctx, i, x, y, t) {
    if (i === 0) { G.rrect(ctx, x - 50, y - 6, 84, 26, 12, { fill: '#F07A2A', lw: 4, seed: 540 }); G.ellipse(ctx, x + 48, y + 6, 18, 18, { fill: '#E9B48A', lw: 4, seed: 541 }); G.line(ctx, [[x - 62, y + 34], [x + 66, y + 34]], { color: '#555', lw: 6, seed: 542 }); }
    if (i === 1) { G.line(ctx, [[x - 56, y], [x + 56, y]], { color: '#1E7A3C', lw: 10, seed: 543 }); G.poly(ctx, [[x - 66, y], [x - 40, y - 20], [x - 40, y + 20]], { fill: '#1E7A3C', lw: 0, seed: 544 }); G.poly(ctx, [[x + 66, y], [x + 40, y - 20], [x + 40, y + 20]], { fill: '#1E7A3C', lw: 0, seed: 545 }); }
    if (i === 2) { G.ellipse(ctx, x, y + 6, 30, 30, { fill: '#E9B48A', lw: 4, seed: 546 }); G.line(ctx, [[x - 44, y + 30], [x - 40, y - 20], [x, y - 38], [x + 40, y - 20], [x + 44, y + 30]], { color: '#F07A2A', lw: 14, seed: 547 }); }
    if (i === 3) { G.poly(ctx, [[x - 34, y + 24], [x - 26, y - 20], [x, y - 36], [x + 26, y - 20], [x + 34, y + 24]], { fill: '#FFD23F', lw: 5, seed: 548 }); G.ellipse(ctx, x, y + 34, 9, 9, { fill: '#FFD23F', lw: 4, seed: 549 }); }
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
    ctx.fillStyle = '#1D2A44'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 16, r0: 0, r1: 1400, color: n ? 'rgba(255,200,80,0.10)' : 'rgba(120,200,255,0.10)', lw: 80, spin: t * 0.15 });
    // the shaft: guide rails each side
    G.line(ctx, [[CX - 250, 0], [CX - 250, H]], { color: '#56657F', lw: 18, seed: 760 });
    G.line(ctx, [[CX + 250, 0], [CX + 250, H]], { color: '#56657F', lw: 18, seed: 761 });
    const carY = 980;
    // cables pop in one by one
    const NC = 6;
    for (let i = 0; i < NC; i++) {
      const t0 = L.dry.at + 3.2 + i * 0.35; if (t < t0) continue;
      const x = CX - 100 + i * 40; const len = ease.outCubic(clamp((t - t0) / 0.3)) * (carY - 260 * 1.25);
      G.line(ctx, [[x, 0], [x, len]], { color: '#C9D1DC', lw: 9, seed: 770 + i });
    }
    let stopY = 0;
    if (n) stopY = 0;
    shaftCar(ctx, CX, carY + stopY, 1.25, t);
    if (n) { // the safety brakes clamp onto the rails, with sparks
      const p = ease.outBack(clamp((t - wordT('never', 7)) / 0.25), 3);
      for (const s of [-1, 1]) {
        const x = CX + s * 250, y = carY - 120;
        G.rrect(ctx, x - 40 - s * (1 - p) * 60, y - 50, 80, 100, 14, { fill: '#FFB020', lw: 6, seed: 780 + s });
        if (p > 0.6) for (let i = 0; i < 6; i++) { const a = ((t * 3 + i / 6) % 1); const ang = -Math.PI / 2 + s * (0.4 + i * 0.25); G.line(ctx, [[x + Math.cos(ang) * 40 * a, y + 50 + Math.sin(ang) * -60 * a], [x + Math.cos(ang) * 90 * a, y + 50 + Math.sin(ang) * -120 * a]], { color: `rgba(255,220,90,${1 - a})`, lw: 6, seed: 790 + i }); }
      }
      if (t >= wordT('never', 7)) { const q = ease.outBack(clamp((t - wordT('never', 7)) / 0.3), 3); ctx.save(); ctx.translate(CX, 1340); ctx.scale(q, q); G.text(ctx, '¡FRENA SOLO!', 0, 0, { size: 84, fam: 'Inter', weight: 900, color: '#FFD23F', stroke: '#111', strokeW: 13, align: 'center', boil: 0 }); ctx.restore(); }
      headline(ctx, t, L.never.at, 'FRENOS DE', { size: 92, y: SAFE.y + 60, sub: 'EMERGENCIA', subColor: '#FFB020' });
    } else {
      speedLines(ctx, t, CX - 200, CX + 200, 0.15);
      headline(ctx, t, wordT('dry', 4), 'CAÍDA LIBRE', { size: 96, y: SAFE.y + 60, sub: 'CASI IMPOSIBLE', subColor: '#8FD3FF' });
      if (t >= L.dry.at + 3.2) { const q = ease.outBack(clamp((t - L.dry.at - 3.4) / 0.3), 3); ctx.save(); ctx.translate(CX, 1340); ctx.scale(q, q); G.text(ctx, 'VARIOS CABLES', 0, 0, { size: 80, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 12, align: 'center', boil: 0 }); ctx.restore(); }
    }
  }

  function sceneCta(ctx, t) {
    ctx.fillStyle = '#F07A2A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 20, r0: 0, r1: 1500, color: 'rgba(255,210,63,0.25)', lw: 70, spin: t * 0.2 });
    P3(ctx, { x: CX, y: 1520, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: VO ? Subs.mouth(VO, t, 'narrador') : 'grin', gesture: 'point', blush: 0.5 });
    headline(ctx, t, L.cta.at, '¿TÚ HABRÍAS\nSALTADO?', { size: 96, color: '#FFFFFF' });
    const p = ease.outBack(clamp((t - wordT('cta', 3)) / 0.35), 2.5);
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
    elevator(ctx, t, { floor: 10 });
    P3(ctx, { x: HX, y: GROUND + 20, s: 1.62, pose: 'stand', style: HERO, eyes: 'normal', brows: 'neutral', mouth: 'smile', look: 0.2 });
    headline(ctx, t, L.loop.at + 1.2, '¿QUÉ HARÍAS SI', { size: 84, sub: 'EL ASCENSOR SE CAE?', subColor: '#FFD23F' });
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
