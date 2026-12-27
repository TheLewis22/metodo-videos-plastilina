// THE SCORE: ¿Qué harías si tu auto cae al agua?  (9:16, ~62 s, voz en off rápida y continua)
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
  const clock = makeClock({ bpm: 96, offset: 0 });
  const { T, BEAT } = clock;

  const LINES = [
    { k: 'hook', text: "Vas manejando de noche, tu auto se sale del puente y cae al río." },
    { k: 'ask', text: "El agua empieza a entrar. ¿Llamas a emergencias?" },
    { k: 'movie', text: "Es lo primero que casi todos harían: sacar el celular y pedir ayuda." },
    { k: 'error', text: "Error. Un auto se hunde en uno o dos minutos. No hay tiempo para esperar a nadie." },
    { k: 'rope', text: "¿Y esperar a que el auto se llene de agua para abrir la puerta, como en las películas?" },
    { k: 'nope', text: "Tampoco. Con el agua afuera, la presión no te deja abrir la puerta, y ya casi no tienes aire." },
    { k: 'right', text: "Lo correcto es esto, y en este orden." },
    { k: 's1', text: "Uno: suéltate el cinturón apenas caigas al agua." },
    { k: 's2', text: "Dos: baja o rompe la ventana, mientras todavía esté fuera del agua." },
    { k: 's3', text: "Tres: si hay niños, sácalos primero, al más pequeño antes." },
    { k: 's4', text: "Cuatro: sal por la ventana y nada hacia arriba. No vuelvas por tus cosas." },
    { k: 'dry', text: "Y lo más curioso: para romper el vidrio no golpees el centro. Golpea una esquina, ahí se rompe mucho más fácil." },
    { k: 'never', text: "Por eso mucha gente lleva un martillito de emergencia junto al asiento, que además corta el cinturón." },
    { k: 'cta', text: "¿Tú habrías llamado a emergencias? Escríbelo en los comentarios." },
    { k: 'loop', text: "Y recuerda: la próxima vez que tu auto caiga al agua..." },
  ];
  // measured lengths of the tightened voice files (pauses inside a line cut to 0.28 s)
  const LINE_DUR = [3.402, 2.791, 3.326, 4.69, 3.956, 4.964, 2.25, 2.684, 3.565, 3.684, 4.16, 6.16, 4.663, 3.432, 2.793];
  // short gaps between lines: the voice flows, a touch more air only on scene changes
  const GAP = { hook: 0.3, ask: 0.38, movie: 0.25, error: 0.38, rope: 0.25, nope: 0.38, right: 0.3, s1: 0.3, s2: 0.3, s3: 0.3, s4: 0.38, dry: 0.3, never: 0.38, cta: 0.3, loop: 0 };
  let at = 0.35;
  const vo = LINES.map((l, i) => { const dur = LINE_DUR[i]; const o = { ...l, at: +at.toFixed(3), dur, end: +(at + dur).toFixed(3) }; at += dur + GAP[l.k]; return o; });
  const L = Object.fromEntries(vo.map((l) => [l.k, l]));
  const DURATION = +(Math.max(61.4, L.loop.end + 0.35)).toFixed(2);

  const ev = {
    crash: L.hook.at + 1.86,     // "sale": the car breaks the railing
    splash: L.hook.at + 2.9,     // "río": the car hits the water
    inside: L.ask.at - 0.1,      // cut to inside the car
    movieIn: L.movie.at - 0.12,
    stamp1: L.error.at,
    ropeIn: L.rope.at - 0.12,
    stamp2: L.nope.at,
    rightIn: L.right.at - 0.12,
    checks: [L.s1.at, L.s2.at, L.s3.at, L.s4.at],
    dryIn: L.dry.at - 0.12,
    crack: L.dry.at + 3.98,      // "esquina": the glass shatters
    ctaIn: L.cta.at - 0.12,
    loopCut: DURATION,
  };

  const NB = Math.ceil(DURATION / clock.BAR) + 1;
  const rows = []; const prog = ['Dm', 'Bb', 'F', 'A'];
  for (let b = 0; b < NB; b++) rows.push([b, 0, 4, prog[b % 4]]);
  const { chords, chordAt } = MU.makeChords(clock, {
    Dm: { notes: ['A3', 'D4', 'F4', 'C5'], bass: 'D2' },
    Bb: { notes: ['A3', 'D4', 'F4', 'Bb4'], bass: 'Bb1' },
    F: { notes: ['A3', 'C4', 'F4', 'G4'], bass: 'F1' },
    A: { notes: ['A3', 'C#4', 'E4', 'G4'], bass: 'A1' },
  }, rows);

  const S = { hook: [0, ev.movieIn], myths: [ev.movieIn, ev.rightIn], steps: [ev.rightIn, ev.dryIn], dry: [ev.dryIn, ev.ctaIn], outro: [ev.ctaIn, DURATION] };
  const markers = {
    splash: { t: ev.splash, sync: 'av' },
    error: { t: ev.stamp1, sync: 'av' },
    nope: { t: ev.stamp2, sync: 'av' },
    crack: { t: ev.crack, sync: 'av' },
    inside: ev.inside + 0.6, movie: ev.movieIn + 1.2, rope: ev.ropeIn + 1.5, check1: ev.checks[0] + 0.5, check4: ev.checks[3] + 1, dry: ev.dryIn + 1.5, never: L.never.at + 1.5, cta: ev.ctaIn + 1,
  };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, BEAT, S, m, vo, L, ev, chords, chordAt, NB, markers, STYLE: 'flat' };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
