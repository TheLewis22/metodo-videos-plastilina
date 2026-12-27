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

