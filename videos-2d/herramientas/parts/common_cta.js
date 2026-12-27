  function sceneCta(ctx, t) {
    ctx.fillStyle = '#F07A2A'; ctx.fillRect(0, 0, W, H);
    G.rays(ctx, CX, 1000, { n: 20, r0: 0, r1: 1500, color: 'rgba(255,210,63,0.25)', lw: 70, spin: t * 0.2 });
    P3(ctx, { x: CX, y: 1520, s: 1.5, pose: 'stand', style: HERO, eyes: 'happy', mouth: VO ? Subs.mouth(VO, t, 'narrador') : 'grin', gesture: 'point', blush: 0.5 });
    headline(ctx, t, L.cta.at, '¿TÚ HABRÍAS\nHECHO ZIGZAG?', { size: 92, color: '#FFFFFF' });
    const p = ease.outBack(clamp((t - wordT('cta', 5)) / 0.35), 2.5);
    if (p > 0) { ctx.save(); ctx.translate(CX + 200, 760); ctx.scale(p, p); G.rrect(ctx, -190, -70, 380, 140, 40, { fill: '#FFFFFF', lw: 6, seed: 800 }); G.poly(ctx, [[-60, 66], [-110, 130], [-10, 66]], { fill: '#FFFFFF', lw: 6, seed: 801 }); G.text(ctx, 'COMENTA', 0, 22, { size: 62, fam: 'Inter', weight: 900, color: '#111', align: 'center', boil: 0 }); ctx.restore(); }
  }

