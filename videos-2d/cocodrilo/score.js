// THE SCORE: ¿Qué harías si te persigue un cocodrilo?  (9:16, ~70 s, voz en off en español)
// Every scene starts on a voice line. Line lengths live in LINE_DUR (measured from the real
// voiceover once it exists; estimated from syllables until then), so music, picture and captions
// all follow the same timeline.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock } = MU;

  const FPS = 30;
  const FORMAT = U.pickFormat('9:16');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const WIDE = W / H > 1.2;
  const clock = makeClock({ bpm: 86, offset: 0 });
  const { T, BEAT } = clock;

  // ---------- the voiceover ----------
  const LINES = [
    { k: 'hook', text: "Un cocodrilo sale del agua hacia ti." },
    { k: 'ask', text: "Estás a pocos metros. ¿Corres en zigzag?" },
    { k: 'movie', text: "Es lo que casi todos creen: que el cocodrilo no sabe girar y se confunde." },
    { k: 'error', text: "Error. Es un mito. Zigzaguear solo te hace más lento, y el cocodrilo gira sin problema." },
    { k: 'rope', text: "¿Y quedarte quieto, haciéndote el muerto?" },
    { k: 'nope', text: "Tampoco. Para un cocodrilo, eso es una presa fácil." },
    { k: 'right', text: "Lo correcto es esto." },
    { k: 's1', text: "Uno: corre en línea recta, lo más rápido que puedas." },
    { k: 's2', text: "Dos: aléjate del agua. Ahí es donde es más fuerte." },
    { k: 's3', text: "Tres: si te atrapa, pelea. Golpea sus ojos y su hocico." },
    { k: 's4', text: "Cuatro: no te acerques a la orilla en zonas con cocodrilos." },
    { k: 'dry', text: "Y lo más curioso: en tierra casi nunca persiguen mucho rato. Se cansan rápido y vuelven al agua." },
    { k: 'never', text: "Su verdadero peligro es el ataque sorpresa desde el agua." },
    { k: 'cta', text: "¿Tú habrías corrido en zigzag? Escríbelo en los comentarios." },
    { k: 'loop', text: "Y recuerda: la próxima vez que un cocodrilo salga hacia ti..." },
  ];
  // measured line lengths in seconds (null = estimate like the silent engine does)
  const LINE_DUR = [2.736000,3.984000,4.632000,7.488000,3.048000,4.752000,2.256000,3.936000,4.800000,5.592000,4.008000,7.008000,3.840000,4.728000,3.864000]; // es-ES-AlvaroNeural +8%
  const syl = (w) => Math.max(1, (String(w).toLowerCase().match(/[aeiouyáéíóú]+/g) || []).length);
  const words = (s) => s.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w));
  const est = (s) => words(s).reduce((a, w) => a + syl(w), 0) * 0.2 + 0.2;
  const GAP = { hook: 0.35, ask: 0.45, movie: 0.25, error: 0.45, rope: 0.25, nope: 0.45, right: 0.35, s1: 0.35, s2: 0.35, s3: 0.35, s4: 0.45, dry: 0.3, never: 0.6, cta: 0.4, loop: 0 };
  let at = 0.45; // the bite lands first, the voice right after it
  const vo = LINES.map((l, i) => {
    const dur = LINE_DUR ? LINE_DUR[i] : est(l.text);
    const o = { ...l, at: +at.toFixed(3), dur, end: +(at + dur).toFixed(3) };
    at += dur + GAP[l.k];
    return o;
  });
  const L = Object.fromEntries(vo.map((l) => [l.k, l]));
  const DURATION = +(Math.max(62.5, L.loop.end + 0.25)).toFixed(2);

  // ---------- events (each one is both a sound and a picture) ----------
  const ev = {
    bite: 0.3,
    movieIn: L.movie.at - 0.15,
    stamp1: L.error.at, // "Error." red X stamp + buzzer
    ropeIn: L.rope.at - 0.15,
    stamp2: L.nope.at, // "Tampoco." red X
    rightIn: L.right.at - 0.15, // checklist board slides in
    checks: [L.s1.at, L.s2.at, L.s3.at, L.s4.at],
    dryIn: L.dry.at - 0.15,
    ctaIn: L.cta.at - 0.15,
    loopCut: DURATION, // the last frame cuts straight back to the first: the video loops
  };

  // ---------- harmony: a curious minor loop (Am F C E) ----------
  const NB = Math.ceil(DURATION / clock.BAR) + 1;
  const rows = []; const prog = ['Am', 'F', 'C', 'E'];
  for (let b = 0; b < NB; b++) rows.push([b, 0, 4, prog[b % 4]]);
  const { chords, chordAt } = MU.makeChords(clock, {
    Am: { notes: ['A3', 'C4', 'E4', 'G4'], bass: 'A1' },
    F: { notes: ['A3', 'C4', 'E4', 'F4'], bass: 'F1' },
    C: { notes: ['G3', 'C4', 'E4', 'B4'], bass: 'C2' },
    E: { notes: ['G#3', 'B3', 'D4', 'E4'], bass: 'E1' },
  }, rows);

  const S = {
    hook: [0, ev.movieIn],
    myths: [ev.movieIn, ev.rightIn],
    steps: [ev.rightIn, ev.dryIn],
    dry: [ev.dryIn, ev.ctaIn],
    outro: [ev.ctaIn, DURATION],
  };

  const markers = {
    bite: { t: ev.bite, sync: 'av' },
    error: { t: ev.stamp1, sync: 'av' },
    nope: { t: ev.stamp2, sync: 'av' },
    check1: ev.checks[0],
    check4: ev.checks[3],
    dry: ev.dryIn + 0.5,
    cta: ev.ctaIn + 0.5,
  };

  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, S, m, vo, L, ev, chords, chordAt, NB, markers, STYLE: 'flat' };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
