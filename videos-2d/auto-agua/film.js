// THE FILM: ¿Qué harías si tu auto cae al agua?  Every visual is a pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, Ch = globalThis.Ch, S = globalThis.SCORE, Studio = globalThis.Studio, Subs = globalThis.Subs;
  const { ev, L, DURATION } = S;
  const { clamp, lerp, ease } = U;
  const W = G.W, H = G.H, SAFE = G.SAFE;
  const CX = SAFE.x + SAFE.w / 2;
  const hsh = (i, k = 0) => { const x = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };

  // ---------------- "3D" look helpers ----------------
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
  function vol(ctx, fn, { d = 16, light = 'rgba(255,246,225,0.55)', dark = 'rgba(25,20,60,0.5)', drop = 0.32 } = {}) {
    const A = layer(ctx); A.setTransform(ctx.getTransform()); A.globalAlpha = ctx.globalAlpha; fn(A); A.setTransform(1, 0, 0, 1, 0, 0); A.globalAlpha = 1;
    const w = A.canvas.width, h = A.canvas.height, px = d * G.scale;
    for (const [col, dx, dy, b] of [[dark, -px, -px * 1.2, 1], [light, px * 0.6, px * 0.6, 0.6]]) {
      const Sx = layer(ctx);
      Sx.drawImage(A.canvas, 0, 0); Sx.globalCompositeOperation = 'source-in'; Sx.fillStyle = col; Sx.fillRect(0, 0, w, h);
      Sx.globalCompositeOperation = 'destination-out'; Sx.filter = `blur(${px * b}px)`; Sx.drawImage(A.canvas, dx, dy); Sx.filter = 'none';
      A.globalCompositeOperation = 'source-atop'; A.drawImage(Sx.canvas, 0, 0); A.globalCompositeOperation = 'source-over';
      release();
    }
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
    ctx.shadowColor = `rgba(10,10,30,${drop})`; ctx.shadowBlur = 34 * G.scale; ctx.shadowOffsetX = 10 * G.scale; ctx.shadowOffsetY = 22 * G.scale;
    ctx.drawImage(A.canvas, 0, 0); ctx.restore(); release();
  }
  function blurred(ctx, fn, r = 6) {
    const B = layer(ctx); B.setTransform(ctx.getTransform()); fn(B); B.setTransform(1, 0, 0, 1, 0, 0);
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = `blur(${r * G.scale}px)`; ctx.drawImage(B.canvas, 0, 0); ctx.restore(); release();
  }
  const P3 = (ctx, o) => vol(ctx, (c) => Ch.person(c, o));
  const lin = (ctx, x0, y0, x1, y1, stops) => { const g = ctx.createLinearGradient(x0, y0, x1, y1); stops.forEach(([p, c]) => g.addColorStop(p, c)); return g; };
  const rad = (ctx, x, y, r, stops) => { const g = ctx.createRadialGradient(x, y, 0, x, y, r); stops.forEach(([p, c]) => g.addColorStop(p, c)); return g; };

  const HERO = { skin: '#E9B48A', hair: '#5A3A22', hairStyle: 'short', outfit: 'tee', shirt: '#F07A2A', trim: '#C85A14', bottoms: 'pants', shorts: '#C9B48A', shoes: '#3B3B3B', build: 'regular' };
  globalThis.CAST = { heroe: HERO };

  let VO = null, SUBS = [];
  const wordT = (k, i) => {
    const l = L[k];
    const line = VO && VO.lines && VO.lines.find((x) => Math.abs(x.t - l.at) < 0.05);
    if (line && line.words[i]) return line.words[i].t;
    const n = l.text.split(/\s+/).length; return l.at + (l.dur * i) / n;
  };

  // ---------------- text helpers ----------------
  function headline(ctx, t, t0, text, { color = '#FFD23F', size = 92, y = SAFE.y + 90, sub, subColor = '#FFFFFF', t1 = 1e9 } = {}) {
    if (t < t0 || t > t1) return;
    const p = ease.outBack(clamp((t - t0) / 0.3), 2.5);
    const lines = text.split('\n');
    ctx.save(); ctx.translate(CX, y); ctx.scale(p, p);
    lines.forEach((ln, i) => G.text(ctx, ln, 0, i * size * 1.05, { size, fam: 'Inter', weight: 900, color, stroke: '#111', strokeW: size * 0.16, align: 'center', boil: 0 }));
    if (sub) G.text(ctx, sub, 0, lines.length * size * 1.05 + 10, { size: size * 0.62, fam: 'Inter', weight: 900, color: subColor, stroke: '#111', strokeW: size * 0.09, align: 'center', boil: 0 });
    ctx.restore();
  }
  function pill(ctx, t, t0, text, x, y, { bg = '#FFD23F', fg = '#111', size = 56, rot = 0 } = {}) {
    if (t < t0) return;
    const p = ease.outBack(clamp((t - t0) / 0.28), 3);
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(p, p);
    const w = G.measure(ctx, text, size, 'Inter', 900) + 70;
    G.rrect(ctx, -w / 2, -size * 0.95, w, size * 1.9, size * 0.6, { fill: bg, lw: 6, seed: 990 });
    G.text(ctx, text, 0, size * 0.36, { size, fam: 'Inter', weight: 900, color: fg, align: 'center', boil: 0 });
    ctx.restore();
  }
  function stamp(ctx, t, t0, word, y = 860) {
    if (t < t0) return;
    const a = t - t0;
    const k = a < 0.12 ? lerp(2.2, 1, ease.outQuad(a / 0.12)) : 1;
    ctx.save(); ctx.translate(CX, y); ctx.scale(k, k); ctx.rotate(-0.12); ctx.globalAlpha = clamp(a / 0.05);
    G.line(ctx, [[-230, -230], [230, 230]], { color: '#E02A2A', lw: 60, seed: 901 });
    G.line(ctx, [[230, -230], [-230, 230]], { color: '#E02A2A', lw: 60, seed: 902 });
    G.text(ctx, word, 0, 330, { size: 130, fam: 'Inter', weight: 900, color: '#E02A2A', stroke: '#FFFFFF', strokeW: 18, align: 'center', boil: 0 });
    ctx.restore();
  }

  // ---------------- environments ----------------
  // night sky over a river, city on the far bank
  function nightRiver(ctx, t, { horizon = 1010 } = {}) {
    ctx.fillStyle = lin(ctx, 0, 0, 0, horizon, [[0, '#070B22'], [0.55, '#1B2459'], [1, '#5A3F7E']]); ctx.fillRect(0, 0, W, horizon + 2);
    for (let i = 0; i < 70; i++) { const x = hsh(i, 1) * W, y = hsh(i, 2) * horizon * 0.7; const tw = 0.5 + 0.5 * Math.sin(t * (1.5 + hsh(i, 3) * 3) + i); ctx.fillStyle = `rgba(255,255,240,${0.25 + 0.6 * tw * hsh(i, 4)})`; ctx.beginPath(); ctx.arc(x, y, 1.2 + hsh(i, 5) * 2.4, 0, 7); ctx.fill(); }
    // moon + glow
    ctx.fillStyle = rad(ctx, 820, 330, 260, [[0, 'rgba(255,245,210,0.45)'], [1, 'rgba(255,245,210,0)']]); ctx.fillRect(0, 0, W, horizon);
    ctx.fillStyle = rad(ctx, 800, 315, 70, [[0, '#FFFBEA'], [0.8, '#F4E7C2'], [1, '#E6D3A0']]); ctx.beginPath(); ctx.arc(820, 330, 62, 0, 7); ctx.fill();
    // far city (out of focus)
    blurred(ctx, (c) => {
      for (let i = 0; i < 22; i++) {
        const bw = 50 + hsh(i, 6) * 70, bx = i * 52 - 40, bh = 90 + hsh(i, 7) * 260, by = horizon - bh;
        c.fillStyle = i % 2 ? '#1C1F4A' : '#24285A'; c.fillRect(bx, by, bw, bh + 4);
        for (let r = 0; r < bh / 26 - 1; r++) for (let q = 0; q < bw / 18 - 1; q++) if (hsh(i * 97 + r * 13 + q, 8) > 0.55) { c.fillStyle = hsh(i + r, q) > 0.5 ? 'rgba(255,214,120,0.9)' : 'rgba(255,240,200,0.7)'; c.fillRect(bx + 8 + q * 18, by + 12 + r * 26, 8, 12); }
      }
    }, 2.5);
    // the river
    ctx.fillStyle = lin(ctx, 0, horizon, 0, H, [[0, '#1B2A5E'], [0.4, '#0E1C44'], [1, '#050B1F']]); ctx.fillRect(0, horizon, W, H - horizon);
    ctx.save(); ctx.globalCompositeOperation = 'screen';
    for (let i = 0; i < 46; i++) { // moon + city reflections: broken horizontal strokes
      const y = horizon + 14 + (i * 23) % (H - horizon); const k = (y - horizon) / (H - horizon);
      const x = i % 3 === 0 ? 820 + Math.sin(t * 1.3 + i) * 30 : hsh(i, 9) * W; const w = (i % 3 === 0 ? 120 : 50) * (1 + k * 1.5);
      ctx.fillStyle = i % 3 === 0 ? `rgba(255,240,200,${0.35 * (1 - k * 0.6)})` : `rgba(255,200,110,${0.22 * (1 - k)})`;
      ctx.fillRect(x - w / 2 + Math.sin(t * 2 + i) * 12, y, w, 4 + k * 6);
    }
    ctx.restore();
  }
  // under water: teal light from above, rays, drifting bubbles
  function underwater(ctx, t, { surface = -100, deep = 0 } = {}) {
    ctx.fillStyle = lin(ctx, 0, surface, 0, H, [[0, deep ? '#11586A' : '#1D8A94'], [0.45, '#0C4560'], [1, '#04162A']]); ctx.fillRect(0, Math.max(0, surface), W, H);
    ctx.save(); ctx.globalCompositeOperation = 'screen';
    for (let i = 0; i < 7; i++) { // god rays swaying
      const x0 = W * (i / 6) + Math.sin(t * 0.6 + i) * 60, sp = 140 + hsh(i, 2) * 120;
      ctx.fillStyle = lin(ctx, 0, surface, 0, surface + 1500, [[0, 'rgba(180,255,240,0.22)'], [1, 'rgba(180,255,240,0)']]);
      ctx.beginPath(); ctx.moveTo(x0 - 40, surface); ctx.lineTo(x0 + 40, surface); ctx.lineTo(x0 + sp + 160, surface + 1500); ctx.lineTo(x0 + sp - 60, surface + 1500); ctx.fill();
    }
    ctx.restore();
    bubbles(ctx, t, 0, W, Math.max(surface, 0), H, 40, 1);
    if (surface > -50) { // the surface seen from below
      ctx.fillStyle = 'rgba(200,255,250,0.5)';
      ctx.beginPath(); ctx.moveTo(0, surface); for (let x = 0; x <= W; x += 20) ctx.lineTo(x, surface + Math.sin(x * 0.02 + t * 3) * 8); ctx.lineTo(W, surface + 10); ctx.lineTo(0, surface + 10); ctx.fill();
    }
  }
  function bubbles(ctx, t, x0, x1, y0, y1, n, seed) {
    for (let i = 0; i < n; i++) {
      const sp = 120 + hsh(i, seed) * 200, r = 4 + hsh(i, seed + 1) * 12;
      const y = y1 - ((t * sp + hsh(i, seed + 2) * 2000) % (y1 - y0 + 40)); const x = lerp(x0, x1, hsh(i, seed + 3)) + Math.sin(t * 3 + i) * 10;
      ctx.strokeStyle = 'rgba(220,255,255,0.65)'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.beginPath(); ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.25, 0, 7); ctx.fill();
    }
  }
  // wavy water surface from y down, tinted
  function waterBody(ctx, t, y, { top = 'rgba(60,170,190,0.55)', bot = 'rgba(10,60,90,0.75)', foam = true } = {}) {
    ctx.save(); ctx.fillStyle = lin(ctx, 0, y, 0, H, [[0, top], [1, bot]]);
    ctx.beginPath(); ctx.moveTo(-20, H + 20); ctx.lineTo(-20, y);
    for (let x = -20; x <= W + 20; x += 18) ctx.lineTo(x, y + Math.sin(x * 0.018 + t * 3.4) * 10 + Math.sin(x * 0.041 - t * 2.1) * 5);
    ctx.lineTo(W + 20, H + 20); ctx.fill();
    if (foam) { ctx.strokeStyle = 'rgba(230,255,255,0.8)'; ctx.lineWidth = 6; ctx.beginPath(); for (let x = -20; x <= W + 20; x += 18) { const yy = y + Math.sin(x * 0.018 + t * 3.4) * 10 + Math.sin(x * 0.041 - t * 2.1) * 5; x === -20 ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy); } ctx.stroke(); }
    ctx.restore();
  }

  // ---------------- the car (side view, facing right) ----------------
  function car(ctx, x, y, s, rot, t, { lights = 1, tilt = 0 } = {}) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    if (lights) { // headlight beam
      ctx.save(); ctx.globalCompositeOperation = 'screen';
      ctx.fillStyle = lin(ctx, 200, -85, 700, -40, [[0, `rgba(255,240,180,${0.55 * lights})`], [1, 'rgba(255,240,180,0)']]);
      ctx.beginPath(); ctx.moveTo(200, -92); ctx.lineTo(720, -170); ctx.lineTo(720, 30); ctx.lineTo(200, -74); ctx.fill(); ctx.restore();
    }
    vol(ctx, (c) => {
      const body = [[-215, -28], [-220, -96], [-175, -112], [-110, -114], [-66, -178], [62, -180], [112, -116], [198, -104], [218, -70], [214, -28]];
      G.poly(c, body, { fill: lin(c, 0, -180, 0, -20, [[0, '#FF5A4E'], [0.5, '#D8342B'], [1, '#8E1E19']]), lw: 6, seed: 300 });
      G.poly(c, [[-58, -166], [-6, -166], [-6, -118], [-96, -118]], { fill: lin(c, 0, -166, 0, -118, [[0, '#BFE8FF'], [1, '#5E9CC8']]), lw: 4, seed: 301 });
      G.poly(c, [[8, -166], [54, -166], [96, -118], [8, -118]], { fill: lin(c, 0, -166, 0, -118, [[0, '#BFE8FF'], [1, '#5E9CC8']]), lw: 4, seed: 302 });
      G.line(c, [[-150, -62], [190, -62]], { color: 'rgba(80,10,10,0.5)', lw: 4, seed: 303 });
      for (const wx of [-128, 132]) { G.ellipse(c, wx, -26, 44, 44, { fill: '#1C1C22', lw: 5, seed: 304 + wx }); G.ellipse(c, wx, -26, 20, 20, { fill: '#B8C0CC', lw: 4, seed: 306 + wx }); }
      G.ellipse(c, 206, -86, 12, 10, { fill: '#FFF4C0', lw: 3, seed: 308 });
      G.rrect(c, -222, -92, 14, 22, 5, { fill: '#FF2A2A', lw: 3, seed: 309 });
    }, { d: 12, drop: 0.3 });
    ctx.restore();
  }

  // ---------------- scene 1: off the bridge ----------------
  const DECK = 800;
  function bridge(ctx, t, broken) {
    // pillars into the river
    for (const px of [120, 860]) { ctx.fillStyle = lin(ctx, px - 50, 0, px + 50, 0, [[0, '#2A2D45'], [0.5, '#4A4E70'], [1, '#22253A']]); ctx.fillRect(px - 50, DECK + 40, 100, H); }
    // deck
    ctx.fillStyle = lin(ctx, 0, DECK, 0, DECK + 70, [[0, '#5B5F7E'], [1, '#2B2E45']]); ctx.fillRect(-20, DECK, W + 40, 70);
    ctx.fillStyle = '#3C3F58'; ctx.fillRect(-20, DECK - 8, W + 40, 10);
    // lamps
    for (const lx of [80, 560, 1040]) {
      G.line(ctx, [[lx, DECK - 4], [lx, DECK - 300], [lx + 40, DECK - 310]], { color: '#2D3047', lw: 10, seed: 320 + lx });
      ctx.fillStyle = rad(ctx, lx + 44, DECK - 300, 180, [[0, 'rgba(255,220,140,0.55)'], [1, 'rgba(255,220,140,0)']]); ctx.fillRect(lx - 160, DECK - 500, 420, 420);
      G.ellipse(ctx, lx + 44, DECK - 300, 16, 10, { fill: '#FFE9A8', lw: 3, seed: 322 + lx });
    }
    // railing (front), the middle section breaks away
    const rail = (x0, x1, dx = 0, dy = 0, r = 0) => {
      ctx.save(); ctx.translate((x0 + x1) / 2 + dx, DECK + 40 + dy); ctx.rotate(r);
      G.rrect(ctx, -(x1 - x0) / 2, -12, x1 - x0, 16, 6, { fill: '#C9CED9', lw: 4, seed: 330 + x0 });
      for (let x = -(x1 - x0) / 2 + 20; x < (x1 - x0) / 2; x += 70) G.line(ctx, [[x, -6], [x, 40]], { color: '#9CA2B2', lw: 8, seed: 331 + x });
      ctx.restore();
    };
    rail(-20, 380); rail(760, W + 20);
    if (!broken) rail(380, 760);
    else { const a = t - ev.crash; for (let i = 0; i < 3; i++) { const x0 = 380 + i * 127; rail(x0, x0 + 127, (i - 1) * 160 * a + 120 * a, 900 * a * a + 200 * a, (i - 1) * 2.5 * a); } }
  }
  function splash(ctx, t, x, y) {
    const a = t - ev.splash; if (a < 0 || a > 2.2) return;
    const k = clamp(a / 2.2);
    for (let r = 0; r < 3; r++) { const rr = (120 + 520 * ease.outCubic(clamp((a - r * 0.25) / 1.6))); ctx.strokeStyle = `rgba(220,250,255,${0.6 * (1 - k)})`; ctx.lineWidth = 8; ctx.beginPath(); ctx.ellipse(x, y + 10, rr, rr * 0.18, 0, 0, 7); ctx.stroke(); }
    for (let i = 0; i < 60; i++) { // droplets on ballistic arcs
      const ang = -Math.PI / 2 + (hsh(i, 11) - 0.5) * 2.2, v = 700 + hsh(i, 12) * 900;
      const px = x + Math.cos(ang) * v * a, py = y + Math.sin(ang) * v * a + 1400 * a * a;
      if (py > y + 30) continue;
      ctx.fillStyle = `rgba(230,250,255,${0.9 * (1 - k)})`; ctx.beginPath(); ctx.arc(px, py, 5 + hsh(i, 13) * 9, 0, 7); ctx.fill();
    }
    const cr = ease.outCubic(clamp(a / 0.35)) * (1 - clamp((a - 0.5) / 1.2)); // crown
    if (cr > 0) { ctx.fillStyle = `rgba(235,252,255,${0.85 * cr})`; ctx.beginPath(); ctx.moveTo(x - 260, y + 20); for (let i = 0; i <= 12; i++) { const px = x - 260 + i * 43; ctx.lineTo(px, y + 20 - cr * (i % 2 ? 260 : 120) * Math.sin((i / 12) * Math.PI)); } ctx.lineTo(x + 260, y + 20); ctx.fill(); }
  }
  function carPath(t) { // where the car is during the hook
    if (t < ev.crash) { const p = clamp(t / ev.crash); return { x: lerp(-260, 600, ease.inQuad(p) * 0.4 + p * 0.6), y: DECK, r: 0, s: 1.05 }; }
    const a = clamp((t - ev.crash) / (ev.splash - ev.crash));
    if (t < ev.splash) return { x: 600 + 260 * a, y: DECK + 440 * a * a + 40 * a, r: 0.95 * ease.inQuad(a), s: 1.05 + 0.15 * a };
    const b = t - ev.splash; return { x: 860, y: DECK + 480 + 60 * ease.outCubic(clamp(b / 0.6)) + Math.sin(b * 4) * 8, r: 0.95 - 0.5 * ease.outCubic(clamp(b / 0.8)), s: 1.2 };
  }
  function sceneBridge(ctx, t, { loop = false } = {}) {
    const tt = loop ? 0 : t;
    const falling = !loop && t >= ev.crash;
    ctx.save();
    if (falling) { const sh = 16 * Math.exp(-(t - ev.crash) * 4) + (t >= ev.splash ? 22 * Math.exp(-(t - ev.splash) * 5) : 0); ctx.translate(U.noise1(t * 40, 1) * sh, U.noise1(t * 40, 2) * sh); }
    // the camera follows the car down a little
    const dy = loop ? 0 : -260 * ease.inOutCubic(clamp((t - ev.crash) / (ev.splash - ev.crash + 0.3)));
    ctx.translate(0, dy);
    nightRiver(ctx, loop ? 0 : t, { horizon: 1010 });
    bridge(ctx, t, falling);
    const cp = loop ? { x: 250, y: DECK, r: 0, s: 1.05 } : carPath(t);
    if (!loop && t >= ev.splash) { // the car half under water: draw it, then the water over its lower part
      car(ctx, cp.x, cp.y, cp.s, cp.r, t, { lights: 0.6 });
      ctx.save(); ctx.beginPath(); ctx.rect(0, DECK + 470, W, H); ctx.clip();
      ctx.fillStyle = 'rgba(14,30,70,0.72)'; ctx.fillRect(0, DECK + 470, W, H); ctx.restore();
      splash(ctx, t, 860, DECK + 470);
    } else car(ctx, cp.x, cp.y, cp.s, cp.r, tt, { lights: 1 });
    if (!loop && t >= ev.crash && t < ev.crash + 0.6) { const a = (t - ev.crash) / 0.6; G.rays(ctx, 640, DECK + 30, { n: 12, r0: 40, r1: 40 + 200 * ease.outQuad(a), color: '#FFF2A8', lw: 12, alpha: 1 - a }); }
    ctx.restore();
    if (!loop && t >= ev.splash && t < ev.splash + 1.2) { const a = (t - ev.splash) / 1.2; G.text(ctx, '¡SPLASH!', CX, 1240 - 40 * a, { size: 130, fam: 'Inter', weight: 900, color: '#7FE3FF', stroke: '#0B1433', strokeW: 18, align: 'center', alpha: 1 - a * a, boil: 0 }); }
    headline(ctx, t, 0, '¿QUÉ HARÍAS SI', { size: 84, sub: 'TU AUTO CAE AL AGUA?', subColor: '#7FE3FF' });
  }

  // ---------------- scenes 2-3: inside the car (looking in through the windshield) ----------------
  const WS = [[175, 590], [905, 590], [1040, 1560], [40, 1560]]; // windshield corners
  function cabin(ctx, t, { outside = 1200, inside = 1500, hero, extra } = {}) {
    // exterior: night river above the waterline, under water below it
    ctx.save();
    if (outside > 0) { nightRiver(ctx, t, { horizon: Math.min(outside, 1010) }); }
    ctx.save(); ctx.beginPath(); ctx.rect(0, outside, W, H); ctx.clip(); underwater(ctx, t, { surface: outside }); ctx.restore();
    // car body around the windshield: roof, pillars, hood
    vol(ctx, (c) => {
      G.poly(c, [[60, 470], [1020, 470], [1120, 1700], [1120, 2000], [-40, 2000], [-40, 1700]], { fill: lin(c, 0, 470, 0, 1900, [[0, '#FF5A4E'], [0.5, '#C42D25'], [1, '#7A1813']]), lw: 6, seed: 350 });
    }, { d: 14, drop: 0.35 });
    // the glass: interior inside it
    ctx.save(); ctx.beginPath(); ctx.moveTo(...WS[0]); WS.slice(1).forEach((p) => ctx.lineTo(...p)); ctx.closePath(); ctx.clip();
    // dark cabin + rear window showing the outside
    ctx.fillStyle = lin(ctx, 0, 590, 0, 1560, [[0, '#2A2F3E'], [1, '#12141C']]); ctx.fillRect(0, 590, W, 1000);
    ctx.save(); ctx.beginPath(); ctx.roundRect(230, 640, 620, 300, 40); ctx.clip();
    ctx.fillStyle = outside < 700 ? lin(ctx, 0, 640, 0, 940, [[0, '#1C7F8C'], [1, '#0B3A52']]) : lin(ctx, 0, 640, 0, 940, [[0, '#1B2459'], [1, '#33306A']]); ctx.fillRect(230, 640, 620, 300);
    if (outside < 940 && outside > 640) { ctx.fillStyle = 'rgba(30,140,160,0.85)'; ctx.fillRect(230, outside - 0, 620, 940 - outside); }
    bubbles(ctx, t, 240, 840, 640, 940, outside < 940 ? 12 : 0, 7);
    ctx.restore();
    G.rrect(ctx, 230, 640, 620, 300, 40, { lw: 8, stroke: '#0C0E14', fill: null, seed: 360 });
    // seat back + headrest behind the hero
    vol(ctx, (c) => { G.rrect(c, CX - 210, 900, 420, 620, 70, { fill: '#3A3F52', lw: 5, seed: 361 }); G.rrect(c, CX - 120, 800, 240, 150, 50, { fill: '#454B60', lw: 5, seed: 362 }); }, { d: 10, drop: 0.2 });
    // the hero (sitting, seen from the front)
    if (hero) P3(ctx, { x: CX, y: 1480, s: 1.5, pose: 'sit', style: HERO, ...hero });
    // seatbelt across the chest
    if (!hero || hero.belt !== false) G.line(ctx, [[CX + 150, 1010], [CX - 90, 1440]], { color: '#1D1F26', lw: 26, seed: 363 });
    // steering wheel + dashboard
    vol(ctx, (c) => {
      c.save(); c.strokeStyle = '#1B1D24'; c.lineWidth = 30; c.beginPath(); c.ellipse(CX, 1330, 190, 70, 0, 0, 7); c.stroke(); c.restore();
      G.rrect(c, -40, 1400, W + 80, 220, 30, { fill: lin(c, 0, 1400, 0, 1620, [[0, '#2E3240'], [1, '#14161D']]), lw: 5, seed: 364 });
    }, { d: 8, drop: 0.3 });
    for (const [gx, col] of [[CX - 300, '#6FE3FF'], [CX + 300, '#FFB020']]) { ctx.fillStyle = rad(ctx, gx, 1470, 50, [[0, col], [1, 'rgba(0,0,0,0)']]); ctx.fillRect(gx - 50, 1420, 100, 100); }
    // water inside the cabin, rising
    if (inside < 1560) waterBody(ctx, t, inside, { top: 'rgba(70,180,200,0.5)', bot: 'rgba(10,70,100,0.8)' });
    if (inside < 1500) bubbles(ctx, t, 100, 980, inside, 1560, 14, 21);
    // glass: reflections + water on the outside of the windshield
    ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.fillStyle = lin(ctx, 175, 590, 600, 1200, [[0, 'rgba(255,255,255,0.18)'], [0.4, 'rgba(255,255,255,0.04)'], [0.42, 'rgba(255,255,255,0.12)'], [0.5, 'rgba(255,255,255,0)']]); ctx.fillRect(0, 590, W, 1000); ctx.restore();
    if (outside < 1560) { ctx.fillStyle = 'rgba(20,120,140,0.28)'; ctx.fillRect(0, outside, W, H); }
    if (extra) extra(ctx);
    ctx.restore();
    // windshield rubber
    ctx.save(); ctx.strokeStyle = '#0C0E14'; ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(...WS[0]); WS.slice(1).forEach((p) => ctx.lineTo(...p)); ctx.closePath(); ctx.stroke(); ctx.restore();
    ctx.restore();
  }
  function sway(ctx, t, a = 6) { ctx.translate(Math.sin(t * 1.7) * a, Math.sin(t * 1.3 + 1) * a * 0.6); }

  function sceneInside(ctx, t) {
    const a = clamp((t - ev.inside) / (ev.movieIn - ev.inside));
    ctx.save(); sway(ctx, t, 8);
    const asking = t >= wordT('ask', 5);
    cabin(ctx, t, { outside: lerp(1100, 900, a), inside: lerp(1560, 1480, a), hero: { eyes: 'wide', brows: 'worried', mouth: asking ? 'o' : 'open', sweat: 1, handL: [-150, -110], handR: [150, -110], look: asking ? 0.4 : 0 } });
    ctx.restore();
    pill(ctx, t, wordT('ask', 4), 'ENTRA AGUA', SAFE.x + 200, 1230, { bg: '#7FE3FF', rot: -0.06 });
    headline(ctx, t, ev.inside, '¿LLAMAS A', { size: 92, sub: 'EMERGENCIAS?', subColor: '#7FE3FF' });
  }

  function phoneCall(ctx, t, x, y) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.06);
    vol(ctx, (c) => { G.rrect(c, -150, -230, 300, 460, 44, { fill: '#15171E', lw: 6, seed: 370 }); G.rrect(c, -130, -205, 260, 410, 30, { fill: lin(c, 0, -205, 0, 205, [[0, '#2C3E7A'], [1, '#121A38']]), lw: 0, seed: 371 }); }, { d: 8 });
    G.text(ctx, 'LLAMANDO', 0, -110, { size: 40, fam: 'Inter', weight: 900, color: '#FFFFFF', align: 'center', boil: 0 });
    G.text(ctx, '.'.repeat(1 + Math.floor(t * 3) % 3), 0, -60, { size: 60, fam: 'Inter', weight: 900, color: '#FFFFFF', align: 'center', boil: 0 });
    const r = 46 + 8 * Math.sin(t * 8);
    ctx.fillStyle = 'rgba(60,220,120,0.35)'; ctx.beginPath(); ctx.arc(0, 110, r + 20, 0, 7); ctx.fill();
    G.ellipse(ctx, 0, 110, 46, 46, { fill: '#2BD46B', lw: 4, seed: 372 });
    G.text(ctx, '☎', 0, 128, { size: 52, color: '#FFFFFF', align: 'center', boil: 0 });
    ctx.restore();
  }
  function sceneMovie(ctx, t) {
    const myth = t < ev.stamp1 + 1.0;
    if (myth) {
      ctx.save(); sway(ctx, t, 8);
      cabin(ctx, t, { outside: 860, inside: 1450, hero: { eyes: 'wide', brows: 'worried', mouth: 'open', gesture: 'phone', sweat: 1, handL: [-150, -110] } });
      ctx.restore();
      phoneCall(ctx, t, SAFE.x + SAFE.w - 190, 1080);
      G.text(ctx, 'LO QUE TODOS HACEN', CX, SAFE.y + 120, { size: 66, fam: 'Inter', weight: 900, color: '#FFFFFF', stroke: '#111', strokeW: 11, align: 'center', boil: 0 });
      pill(ctx, t, wordT('movie', 9), 'PEDIR AYUDA', CX, SAFE.y + 240, { bg: '#FFD23F' });
      stamp(ctx, t, ev.stamp1, 'ERROR');
    } else {
      // the truth: the car sinks fast
      const a = t - (ev.stamp1 + 1.0);
      underwater(ctx, t, { surface: 380 - a * 60 });
      car(ctx, CX + 20, 1000 + a * 70, 1.25, 0.55 + Math.sin(t) * 0.03, t, { lights: 0.8 });
      bubbles(ctx, t, CX - 100, CX + 200, 500, 1000 + a * 70, 18, 31);
      // a countdown ring
      const cx = CX, cy = 1330, rr = 110, p = clamp(a / 3.5);
      ctx.save(); ctx.lineWidth = 22; ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.beginPath(); ctx.arc(cx, cy, rr, 0, 7); ctx.stroke();
      ctx.strokeStyle = '#FF3B30'; ctx.beginPath(); ctx.arc(cx, cy, rr, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (1 - p)); ctx.stroke(); ctx.restore();
      G.text(ctx, '1-2', cx, cy + 4, { size: 76, fam: 'Inter', weight: 900, color: '#FFFFFF', align: 'center', boil: 0 });
      G.text(ctx, 'MIN', cx, cy + 58, { size: 40, fam: 'Inter', weight: 900, color: '#FFD23F', align: 'center', boil: 0 });
      headline(ctx, t, ev.stamp1 + 1.0, 'SE HUNDE', { size: 100, y: SAFE.y + 80, sub: 'EN 1 A 2 MINUTOS', subColor: '#7FE3FF' });
      pill(ctx, t, wordT('error', 10), 'NO HAY TIEMPO', CX, SAFE.y + 330, { bg: '#FF3B30', fg: '#FFFFFF' });
    }
  }

  function sceneRope(ctx, t) {
    const no = t >= ev.stamp2;
    const a = clamp((t - ev.ropeIn) / (ev.rightIn - ev.ropeIn));
    ctx.save(); sway(ctx, t, 5);
    cabin(ctx, t, {
      outside: -50, inside: lerp(1300, 1130, a),
      hero: { eyes: no ? 'closed' : 'determined' === 'x' ? 'wide' : 'wide', brows: 'worried', mouth: no ? 'wavy' : 'flat', handL: [-150, -110], handR: [250, -170], sweat: 0.8, headRot: 0.12 },
      extra: (c) => {
        if (t < wordT('nope', 6)) return; // the water pushes on the door from outside
        const p = ease.outBack(clamp((t - wordT('nope', 6)) / 0.3), 2);
        for (let i = 0; i < 3; i++) { const y = 1000 + i * 120, x = 1000 - 120 * p - Math.sin(t * 6 + i) * 14; c.save(); c.globalAlpha = p; G.line(c, [[x + 170, y], [x, y]], { color: '#7FE3FF', lw: 30, seed: 380 + i }); G.poly(c, [[x - 40, y], [x + 20, y - 40], [x + 20, y + 40]], { fill: '#7FE3FF', lw: 4, seed: 383 + i }); c.restore(); }
      },
    });
    ctx.restore();
    if (t >= wordT('nope', 6)) pill(ctx, t, wordT('nope', 6), 'PRESIÓN', SAFE.x + SAFE.w - 170, 860, { bg: '#7FE3FF', rot: 0.06 });
    if (t >= wordT('nope', 14)) pill(ctx, t, wordT('nope', 14), 'SIN AIRE', SAFE.x + 170, 860, { bg: '#FF3B30', fg: '#FFFFFF', rot: -0.06 });
    headline(ctx, t, L.rope.at, '¿ESPERAR Y ABRIR', { size: 80, sub: 'LA PUERTA?', subColor: '#7FE3FF', t1: ev.stamp2 - 0.01 });
    if (no && t < ev.stamp2 + 1.3) stamp(ctx, t, ev.stamp2, 'TAMPOCO');
    if (t >= ev.stamp2 + 1.3) headline(ctx, t, ev.stamp2 + 1.3, 'LA PUERTA', { size: 92, sub: 'NO SE ABRE', subColor: '#FF6A5E' });
  }

  // ---------------- scene 4: the right way ----------------
  const STEPS = [
    { n: '1', title: 'SUELTA EL CINTURÓN', sub: 'apenas caigas' },
    { n: '2', title: 'ABRE LA VENTANA', sub: 'bájala o rómpela' },
    { n: '3', title: 'NIÑOS PRIMERO', sub: 'el más pequeño antes' },
    { n: '4', title: 'SAL Y NADA ARRIBA', sub: 'sin tus cosas' },
  ];
  function icon(ctx, i, x, y, t) {
    if (i === 0) { G.rrect(ctx, x - 50, y - 24, 46, 48, 8, { fill: '#B8C0CC', lw: 4, seed: 540 }); G.rrect(ctx, x + 4, y - 18, 50, 36, 6, { fill: '#555', lw: 4, seed: 541 }); G.line(ctx, [[x - 70, y], [x - 50, y]], { color: '#333', lw: 14, seed: 542 }); G.line(ctx, [[x + 54, y], [x + 74 + 10 * Math.sin(t * 6), y]], { color: '#333', lw: 14, seed: 543 }); }
    if (i === 1) { G.rrect(ctx, x - 50, y - 44, 100, 88, 14, { fill: '#BFE8FF', lw: 5, seed: 544 }); G.line(ctx, [[x, y - 20], [x, y + 26]], { color: '#1E7A3C', lw: 10, seed: 545 }); G.poly(ctx, [[x - 20, y + 10], [x + 20, y + 10], [x, y + 36]], { fill: '#1E7A3C', lw: 0, seed: 546 }); }
    if (i === 2) { G.ellipse(ctx, x - 22, y - 10, 26, 26, { fill: '#E9B48A', lw: 4, seed: 547 }); G.ellipse(ctx, x + 30, y + 6, 18, 18, { fill: '#E9B48A', lw: 4, seed: 548 }); G.text(ctx, '♥', x + 4, y + 50, { size: 34, color: '#E02A2A', align: 'center', boil: 0 }); }
    if (i === 3) { const b = Math.sin(t * 5) * 6; G.line(ctx, [[x, y + 40 + b], [x, y - 20 + b]], { color: '#1E7A3C', lw: 14, seed: 549 }); G.poly(ctx, [[x - 30, y - 10 + b], [x + 30, y - 10 + b], [x, y - 50 + b]], { fill: '#1E7A3C', lw: 0, seed: 550 }); }
  }
  function sceneSteps(ctx, t) {
    underwater(ctx, t, { surface: 120 });
    const slide = ease.outCubic(clamp((t - ev.rightIn) / 0.4));
    ctx.save(); ctx.translate(0, (1 - slide) * H);
    vol(ctx, (c) => G.rrect(c, SAFE.x + 10, 370, SAFE.w - 20, 1040, 50, { fill: 'rgba(255,250,238,0.96)', lw: 6, seed: 600 }), { d: 10, drop: 0.4 });
    G.text(ctx, 'LO CORRECTO', CX, 490, { size: 92, fam: 'Inter', weight: 900, color: '#1E7A3C', align: 'center', boil: 0 });
    G.text(ctx, 'en este orden', CX, 550, { size: 42, fam: 'Inter', weight: 700, color: '#666', align: 'center', boil: 0 });
    STEPS.forEach((st, i) => {
      const t0 = ev.checks[i]; if (t < t0) return;
      const p = ease.outBack(clamp((t - t0) / 0.3), 2.5);
      const y = 660 + i * 195;
      const active = t < (i < 3 ? ev.checks[i + 1] : ev.dryIn);
      ctx.save(); ctx.translate(SAFE.x + 90, y); ctx.scale(p, p);
      G.ellipse(ctx, 0, 0, 54, 54, { fill: active ? '#FFD23F' : '#1E7A3C', lw: 5, seed: 610 + i });
      G.text(ctx, st.n, 0, 22, { size: 62, weight: 900, color: active ? '#111' : '#FFF', align: 'center', boil: 0 });
      ctx.restore();
      ctx.save(); ctx.globalAlpha = clamp((t - t0) / 0.2);
      G.text(ctx, st.title, SAFE.x + 165, y + 4, { size: st.title.length > 15 ? 48 : 56, fam: 'Inter', weight: 900, color: '#111', boil: 0 });
      G.text(ctx, st.sub, SAFE.x + 167, y + 58, { size: 38, fam: 'Inter', weight: 600, color: '#555', boil: 0 });
      ctx.restore();
      ctx.save(); ctx.translate(SAFE.x + SAFE.w - 95, y + 6); icon(ctx, i, 0, 0, t); ctx.restore();
    });
    ctx.restore();
  }

  // ---------------- scene 5: break the glass at the corner ----------------
  function glassScene(ctx, t) {
    underwater(ctx, t, { surface: 700 });
    // the door + window seen from inside
    vol(ctx, (c) => {
      G.rrect(c, -40, 520, W + 80, 1100, 40, { fill: lin(c, 0, 520, 0, 1600, [[0, '#4A4F63'], [1, '#22252F']]), lw: 6, seed: 700 });
    }, { d: 10 });
    const gx = SAFE.x + 40, gy = 600, gw = SAFE.w - 80, gh = 560;
    const broke = t >= ev.crack;
    ctx.save(); ctx.beginPath(); ctx.roundRect(gx, gy, gw, gh, 36); ctx.clip();
    underwater(ctx, t, { surface: 760 });
    if (!broke) { ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.fillStyle = lin(ctx, gx, gy, gx + gw, gy + gh, [[0, 'rgba(255,255,255,0.25)'], [0.35, 'rgba(255,255,255,0.05)'], [0.38, 'rgba(255,255,255,0.18)'], [0.45, 'rgba(255,255,255,0)']]); ctx.fillRect(gx, gy, gw, gh); ctx.restore(); }
    ctx.restore();
    G.rrect(ctx, gx, gy, gw, gh, 36, { lw: 16, stroke: '#111318', fill: null, seed: 701 });
    const cornerX = gx + gw - 70, cornerY = gy + gh - 70, midX = gx + gw / 2, midY = gy + gh / 2;
    // center target (wrong)
    const cT = wordT('dry', 9);
    if (t >= cT && t < ev.crack) {
      ctx.save(); ctx.strokeStyle = '#FF3B30'; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(midX, midY, 70, 0, 7); ctx.stroke(); ctx.restore();
      if (t >= wordT('dry', 11)) { G.line(ctx, [[midX - 60, midY - 60], [midX + 60, midY + 60]], { color: '#FF3B30', lw: 22, seed: 702 }); G.line(ctx, [[midX + 60, midY - 60], [midX - 60, midY + 60]], { color: '#FF3B30', lw: 22, seed: 703 }); }
    }
    // the corner target (right)
    if (t >= wordT('dry', 12) - 0.3 && !broke) { const k = 0.5 + 0.5 * Math.sin(t * 12); ctx.save(); ctx.strokeStyle = `rgba(60,230,120,${0.6 + 0.4 * k})`; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(cornerX, cornerY, 50 + 10 * k, 0, 7); ctx.stroke(); ctx.restore(); }
    // the hammer: hovers at the centre, then swings into the corner
    const tgt = t < wordT('dry', 12) ? [midX + 40, midY + 40] : [cornerX, cornerY];
    let sw = 0; if (t >= ev.crack - 0.35 && t < ev.crack) sw = -0.9 + 0.9 * ease.inQuad((t - (ev.crack - 0.35)) / 0.35); else if (t < ev.crack) sw = -0.25 + 0.1 * Math.sin(t * 4);
    if (t < L.never.at - 0.05) hammer(ctx, tgt[0] + 60, tgt[1] + 110, 1.0, sw - 0.5);
    if (broke) { // spider-web cracks from the corner, shards falling out
      const a = t - ev.crack;
      ctx.save(); ctx.beginPath(); ctx.roundRect(gx, gy, gw, gh, 36); ctx.clip();
      ctx.strokeStyle = 'rgba(240,255,255,0.9)'; ctx.lineWidth = 4;
      for (let i = 0; i < 16; i++) { const an = Math.PI + (i / 15) * (Math.PI / 2) + (hsh(i, 40) - 0.5) * 0.15; const len = 900 * ease.outCubic(clamp(a / 0.12)); ctx.beginPath(); ctx.moveTo(cornerX, cornerY); let px = cornerX, py = cornerY; for (let k = 1; k <= 6; k++) { px = cornerX + Math.cos(an) * len * k / 6 + (hsh(i, k) - 0.5) * 30; py = cornerY + Math.sin(an) * len * k / 6 + (hsh(i, k + 9) - 0.5) * 30; ctx.lineTo(px, py); } ctx.stroke(); }
      for (let r = 1; r < 6; r++) { ctx.beginPath(); ctx.arc(cornerX, cornerY, r * 120 * ease.outCubic(clamp(a / 0.15)), Math.PI, Math.PI * 1.5); ctx.stroke(); }
      ctx.restore();
      for (let i = 0; i < 26; i++) { const px = cornerX - hsh(i, 50) * gw * 0.9, py = cornerY - hsh(i, 51) * gh * 0.9 + 900 * a * a + hsh(i, 52) * 200 * a; if (a < 0.08 || py > H) continue; ctx.save(); ctx.translate(px, py); ctx.rotate(a * (hsh(i, 53) - 0.5) * 10); ctx.fillStyle = 'rgba(200,240,255,0.7)'; ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-20, -10); ctx.lineTo(24, -16); ctx.lineTo(8, 22); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore(); }
      if (a < 0.4) { G.rays(ctx, cornerX, cornerY, { n: 14, r0: 30, r1: 30 + 240 * ease.outQuad(a / 0.4), color: '#FFFFFF', lw: 10, alpha: 1 - a / 0.4 }); }
    }
  }
  function hammer(ctx, x, y, s, rot) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    vol(ctx, (c) => {
      G.rrect(c, -22, -20, 44, 280, 18, { fill: lin(c, -22, 0, 22, 0, [[0, '#E0352B'], [0.5, '#FF6A5E'], [1, '#A8231C']]), lw: 5, seed: 720 });
      G.poly(c, [[-80, -70], [70, -70], [96, -46], [70, -20], [-80, -20]], { fill: lin(c, 0, -70, 0, -20, [[0, '#E6EBF2'], [1, '#7D8696']]), lw: 5, seed: 721 });
      G.poly(c, [[96, -46], [118, -46], [96, -40]], { fill: '#C9D1DC', lw: 3, seed: 722 });
    }, { d: 8 });
    ctx.restore();
  }
  function sceneDry(ctx, t) {
    if (t < L.never.at - 0.05) {
      glassScene(ctx, t);
      headline(ctx, t, ev.dryIn, 'DATO CURIOSO', { size: 86, y: SAFE.y + 80, color: '#FFD23F' });
      if (t >= wordT('dry', 11)) pill(ctx, t, wordT('dry', 11), 'CENTRO: NO', SAFE.x + 230, 1290, { bg: '#FF3B30', fg: '#FFFFFF', rot: -0.05 });
      if (t >= ev.crack) pill(ctx, t, ev.crack, 'ESQUINA: SÍ', SAFE.x + SAFE.w - 230, 1290, { bg: '#2BD46B', rot: 0.05 });
    } else {
      underwater(ctx, t, { surface: 200, deep: 1 });
      G.rays(ctx, CX, 950, { n: 18, r0: 0, r1: 1400, color: 'rgba(255,210,63,0.12)', lw: 80, spin: t * 0.2 });
      const p = ease.outBack(clamp((t - L.never.at) / 0.4), 2.2);
      ctx.save(); ctx.translate(CX, 1000); ctx.scale(p, p); hammer(ctx, 0, -40, 2.0, -0.35 + Math.sin(t * 2) * 0.05); ctx.restore();
      headline(ctx, t, L.never.at, 'MARTILLO DE', { size: 92, y: SAFE.y + 80, sub: 'EMERGENCIA', subColor: '#FF6A5E' });
      pill(ctx, t, wordT('never', 6), 'ROMPE EL VIDRIO', CX, 1290, { bg: '#FFD23F' });
      pill(ctx, t, wordT('never', 14), 'CORTA EL CINTURÓN', CX, 1420, { bg: '#7FE3FF' });
    }
  }

  // ---------------- scene 6: safe on the bank ----------------
  function sceneCta(ctx, t) {
    ctx.fillStyle = lin(ctx, 0, 0, 0, 1100, [[0, '#3B4BA0'], [0.5, '#F2846B'], [1, '#FFD08A']]); ctx.fillRect(0, 0, W, 1100);
    ctx.fillStyle = rad(ctx, CX + 200, 1050, 420, [[0, 'rgba(255,240,180,0.9)'], [0.3, 'rgba(255,200,120,0.5)'], [1, 'rgba(255,200,120,0)']]); ctx.fillRect(0, 500, W, 700);
    ctx.fillStyle = lin(ctx, 0, 1050, 0, 1300, [[0, '#E9A27A'], [1, '#5C6FA8']]); ctx.fillRect(0, 1050, W, 250);
    for (let i = 0; i < 14; i++) { ctx.fillStyle = 'rgba(255,240,200,0.5)'; ctx.fillRect(CX + 200 - 80 + Math.sin(t * 2 + i) * 20 - i * 6, 1070 + i * 16, 160 + i * 12, 4); }
    vol(ctx, (c) => G.poly(c, [[-40, 1260], [W + 40, 1220], [W + 40, H + 40], [-40, H + 40]], { fill: lin(c, 0, 1220, 0, H, [[0, '#6FBF5A'], [1, '#2E6E37']]), lw: 5, seed: 800 }), { d: 10 });
    P3(ctx, { x: CX - 40, y: 1560, s: 1.45, pose: 'stand', style: HERO, eyes: 'happy', mouth: VO ? Subs.mouth(VO, t, 'narrador') : 'grin', gesture: 'point', blush: 0.5, sweat: 0.6 });
    headline(ctx, t, L.cta.at, '¿TÚ HABRÍAS\nLLAMADO?', { size: 96, color: '#FFFFFF' });
    const p = ease.outBack(clamp((t - wordT('cta', 5)) / 0.35), 2.5);
    if (p > 0) { ctx.save(); ctx.translate(CX + 200, 760); ctx.scale(p, p); G.rrect(ctx, -190, -70, 380, 140, 40, { fill: '#FFFFFF', lw: 6, seed: 801 }); G.poly(ctx, [[-60, 66], [-110, 130], [-10, 66]], { fill: '#FFFFFF', lw: 6, seed: 802 }); G.text(ctx, 'COMENTA', 0, 22, { size: 62, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 }); ctx.restore(); }
  }

  // ---------------- the cut list ----------------
  function draw(ctx, t) {
    const loopBack = t >= L.loop.at + 1.0;
    const ph = (2 * Math.PI * t) / DURATION;
    const zc = 1.035 + 0.03 * (1 - Math.cos(ph * 6)) / 2;
    ctx.save(); ctx.translate(W / 2 + 14 * Math.sin(ph * 5), H / 2 + 10 * Math.sin(ph * 7)); ctx.scale(zc, zc); ctx.translate(-W / 2, -H / 2);
    if (t < ev.inside) sceneBridge(ctx, t);
    else if (t < ev.movieIn) sceneInside(ctx, t);
    else if (t < ev.ropeIn) sceneMovie(ctx, t);
    else if (t < ev.rightIn) sceneRope(ctx, t);
    else if (t < ev.dryIn) sceneSteps(ctx, t);
    else if (t < ev.ctaIn) sceneDry(ctx, t);
    else if (!loopBack) sceneCta(ctx, t);
    else sceneBridge(ctx, t, { loop: true });
    ctx.restore();
    const kl = ctx.createRadialGradient(W * 0.2, H * 0.12, 0, W * 0.2, H * 0.12, H * 0.9);
    kl.addColorStop(0, 'rgba(255,236,200,0.3)'); kl.addColorStop(1, 'rgba(255,236,200,0)');
    const fl = ctx.createRadialGradient(W * 0.9, H * 0.95, 0, W * 0.9, H * 0.95, H * 0.7);
    fl.addColorStop(0, 'rgba(40,90,170,0.25)'); fl.addColorStop(1, 'rgba(40,90,170,0)');
    ctx.save(); ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = kl; ctx.fillRect(0, 0, W, H); ctx.fillStyle = fl; ctx.fillRect(0, 0, W, H); ctx.restore();
    for (const c of [ev.splash, ev.inside, ev.movieIn, ev.stamp1 + 1.0, ev.ropeIn, ev.rightIn, ev.dryIn, ev.crack, L.never.at - 0.05, ev.ctaIn, L.loop.at + 1.0]) { const a = t - c; if (a >= 0 && a < 0.15) { ctx.fillStyle = `rgba(255,255,255,${0.6 * (1 - a / 0.15)})`; ctx.fillRect(0, 0, W, H); } }
    Subs.draw(ctx, t, SUBS, { style: 'pop', size: 62, y: SAFE.y + SAFE.h - 30 });
  }

  Studio.film({
    async init() { VO = await Studio.loadJSON('out/voice.json'); SUBS = VO ? Subs.fromVoice(VO, { maxWords: 5, hold: 0.15 }) : []; },
    draw,
    fadeOut: 0,
    post: { paper: 0, vignette: 0.38, grain: 0.015 },
  });
  Studio.afterFrame = (ctx) => {
    const c = ctx.canvas, L1 = layer(ctx); L1.drawImage(c, 0, 0);
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.filter = 'saturate(1.2) contrast(1.07)'; ctx.drawImage(L1.canvas, 0, 0);
    ctx.filter = `blur(${24 * G.scale}px) brightness(1.1)`; ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = 0.16; ctx.drawImage(L1.canvas, 0, 0);
    ctx.restore(); release();
  };
})();
