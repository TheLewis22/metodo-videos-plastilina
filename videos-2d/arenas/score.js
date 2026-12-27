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
    { k: 'hook', text: "Pisas mal y caes en arenas movedizas." },
    { k: 'ask', text: "Te hundes hasta la cintura. ¿Pataleas para salir?" },
    { k: 'movie', text: "Es lo que casi todos harían: moverse con fuerza para sacar las piernas." },
    { k: 'error', text: "Error. Cuanto más te mueves, más se aprieta la arena alrededor de tus piernas." },
    { k: 'rope', text: "¿Y que alguien te jale de los brazos con todas sus fuerzas?" },
    { k: 'nope', text: "Tampoco. Para sacar una pierna así hace falta una fuerza enorme, y te puede lastimar." },
    { k: 'right', text: "Lo correcto es esto." },
    { k: 's1', text: "Uno: quédate quieto y respira tranquilo." },
    { k: 's2', text: "Dos: échate hacia atrás, como si flotaras en una piscina." },
    { k: 's3', text: "Tres: mueve las piernas muy despacio, en pequeños círculos, para que entre agua." },
    { k: 's4', text: "Cuatro: rueda o arrástrate hacia la tierra firme." },
    { k: 'dry', text: "Y lo más curioso: las arenas movedizas no te tragan como en las películas. Tu cuerpo flota en ellas." },
    { k: 'never', text: "El peligro real es quedarte atrapado mucho tiempo, por la marea o el sol." },
    { k: 'cta', text: "¿Tú habrías pataleado? Escríbelo en los comentarios." },
    { k: 'loop', text: "Y recuerda: la próxima vez que caigas en arenas movedizas..." },
  ];
  // measured line lengths in seconds (null = estimate like the silent engine does)
  const LINE_DUR = [3.000000,4.224000,4.632000,5.808000,3.576000,6.144000,2.256000,3.216000,4.272000,5.472000,3.696000,6.912000,4.608000,4.416000,4.152000]; // es-ES-AlvaroNeural +8%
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
