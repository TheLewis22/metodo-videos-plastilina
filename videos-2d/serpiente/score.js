// THE SCORE: ¿Qué harías si te muerde una serpiente?  (9:16, ~65 s, voz en off en español)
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
    { k: 'hook', text: 'Te muerde una serpiente.' },
    { k: 'ask', text: '¿Le chupas el veneno?' },
    { k: 'movie', text: 'Es lo que hacen en las películas: cortas, chupas y escupes.' },
    { k: 'error', text: 'Error. Así solo dañas más la herida, y el veneno ya viaja por tu sangre.' },
    { k: 'rope', text: '¿Y amarrar el brazo bien fuerte?' },
    { k: 'nope', text: 'Tampoco. Un torniquete corta la circulación y podrías perder el brazo.' },
    { k: 'right', text: 'Lo correcto es esto.' },
    { k: 's1', text: 'Uno: aléjate de la serpiente.' },
    { k: 's2', text: 'Dos: quédate quieto y tranquilo. Si te agitas, el veneno se mueve más rápido.' },
    { k: 's3', text: 'Tres: quítate anillos y relojes, porque la zona se va a hinchar.' },
    { k: 's4', text: 'Cuatro: llega a un hospital lo antes posible.' },
    { k: 'dry', text: 'Y lo más curioso: muchas mordeduras no llevan veneno. La serpiente muerde en seco para asustarte.' },
    { k: 'never', text: 'Pero tú nunca sabes cuál te tocó.' },
    { k: 'cta', text: '¿Tú qué habrías hecho? Escríbelo en los comentarios.' },
    { k: 'loop', text: 'Y recuerda: la próxima vez que te muerda una serpiente...' },
  ];
  // measured line lengths in seconds (null = estimate like the silent engine does)
  const LINE_DUR = [2.136, 2.016, 4.296, 5.736, 2.472, 5.304, 2.256, 2.808, 6.168, 4.512, 3.408, 6.864, 2.616, 4.296, 3.792]; // es-ES-AlvaroNeural +8%
  const syl = (w) => Math.max(1, (String(w).toLowerCase().match(/[aeiouyáéíóú]+/g) || []).length);
  const words = (s) => s.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w));
  const est = (s) => words(s).reduce((a, w) => a + syl(w), 0) * 0.2 + 0.2;
  const GAP = { hook: 0.35, ask: 0.6, movie: 0.25, error: 0.6, rope: 0.25, nope: 0.6, right: 0.35, s1: 0.35, s2: 0.35, s3: 0.35, s4: 0.7, dry: 0.3, never: 0.6, cta: 0.4, loop: 0 };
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
