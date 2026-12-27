// THE SONG: lofi bed + tight voiceover + one sound per event in the score -> out/music.wav
const path = require('path'); const fs = require('fs');
const { SR, Bus, reverb } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const Genre = require('./engine/audio/genres');
const Voice = require('./engine/audio/voice');
const sc = require('./score');
const { DURATION, ev, clock, chordAt, NB, vo } = sc;
const out = path.join(__dirname, 'out'); fs.mkdirSync(out, { recursive: true });
const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const drums = bus(), bass = bus(), pad = bus(), keys = bus(), fx = bus(), verb = bus();

const firstDrumBar = Math.floor(ev.movieIn / clock.BAR);
Genre.play('lofi', { clock, from: 0, to: firstDrumBar, chordAt, buses: { drums, bass, pad, keys }, drums: false, gain: 0.8 });
const { kicks } = Genre.play('lofi', { clock, from: firstDrumBar, to: NB, chordAt, buses: { drums, bass, pad, keys }, gain: 0.8 });

// engine hum + tyres into the crash, then the splash
fx.addMono(I.noiseSweep(1.4, 300, 900, { q: 0.8, pink: true }), Math.max(0, ev.crash - 1.4), 0.18);
fx.addMono(I.thwack(), ev.crash, 0.7); fx.addMono(I.glass(3, { size: 0.6 }), ev.crash + 0.02, 0.35);
fx.addMono(I.noiseSweep(0.5, 600, 3000, { q: 0.8 }), ev.splash - 0.5, 0.18);
fx.addMono(I.subBoom(1.0, 80, 35), ev.splash, 0.8); fx.addMono(I.thud(70, 0.14), ev.splash, 0.8);
const splashN = I.noiseSweep(1.2, 4000, 400, { q: 0.6, pink: true, shape: (x) => Math.pow(1 - x, 2) });
fx.addMono(splashN, ev.splash, 0.55); verb.addMono(splashN, ev.splash, 0.25);
// bubbles: little pops with rising pitch, inside the car
for (let i = 0; i < 26; i++) { const t = ev.inside + 0.3 + i * 0.47 + (i * 0.618 % 1) * 0.2; if (t > ev.rightIn - 0.3) break; fx.addMono(I.pop(600 + (i * 137) % 900), t, 0.12); }
for (const t of [ev.movieIn, ev.ropeIn, ev.rightIn, ev.dryIn, ev.ctaIn]) fx.addMono(I.noiseSweep(0.3, 800, 5000, { q: 0.8, pink: true }), t - 0.12, 0.25);
const buzz = (len) => { const x = new Float32Array(Math.round(len * SR)); for (let i = 0; i < x.length; i++) { const t = i / SR; const env = Math.min(1, t / 0.01) * Math.max(0, 1 - t / len); x[i] = env * 0.5 * (Math.sign(Math.sin(2 * Math.PI * 110 * t)) * 0.6 + Math.sign(Math.sin(2 * Math.PI * 116 * t)) * 0.4); } return x; };
for (const t of [ev.stamp1, ev.stamp2]) { fx.addMono(I.thwack(), t, 0.8); fx.addMono(I.thud(70, 0.1), t, 0.8); fx.addMono(buzz(0.45), t + 0.02, 0.22); }
ev.checks.forEach((t, i) => { const b = I.bell(880 * Math.pow(2, i / 12 * 2), 0.6, 1.5, 3.5); fx.addMono(I.pop(1.2 + i * 0.1), t, 0.5); keys.addMono(b, t, 0.18); verb.addMono(b, t, 0.15); });
// the glass shatters on "esquina"
fx.addMono(I.thwack(), ev.crack, 0.7); fx.addMono(I.glass(7, { size: 1.2 }), ev.crack, 0.6); verb.addMono(I.glass(8, { size: 1 }), ev.crack + 0.03, 0.2);
fx.addMono(I.bell(1320, 0.9, 1.2, 2), ev.ctaIn + 0.2, 0.25);

// voiceover: tightened edge-tts lines (es-ES-AlvaroNeural +15%), word times from TTS boundaries
const WORDS = JSON.parse(fs.readFileSync(path.join(__dirname, 'assets/vo/words_tight.json'), 'utf8'));
const voice = { engine: 'edge-tts es-ES-AlvaroNeural +15% (tight)', bus: new Bus(N) };
const voLines = vo.map((l, i) => {
  const x = Voice.decode(path.join(__dirname, `assets/vo/line_${String(i).padStart(2, '0')}.wav`));
  voice.bus.addMono(x, l.at, 1.0);
  return { t: l.at, end: +(l.at + x.length / SR).toFixed(3), text: l.text, who: 'narrador', words: WORDS[i].map((w) => ({ w: w.w, t: +(l.at + w.t).toFixed(3), end: +(l.at + w.end).toFixed(3) })) };
});
fs.writeFileSync(path.join(out, 'voice.json'), JSON.stringify({ engine: voice.engine, lines: voLines, mouth: Voice.mouthTrack(voice.bus, 30) }));

MIX.sidechain([pad, bass], kicks);
const music = [drums, bass, pad, keys];
MIX.duck(music, voice.bus, { depth: 0.55 });
const stems = { drums, bass, pad, keys, fx, verb: reverb(verb, { room: 0.8, damp: 0.4 }), voice: voice.bus };
const GAIN = { drums: 0.32, bass: 0.55, pad: 1.4, keys: 0.6, fx: 0.9, verb: 1, voice: 1.6 };
const mix = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mix, 25);
const M = MIX.master(mix, 0.8, undefined, { lufs: parseFloat(process.env.LUFS || '-14') });
MIX.writeWav(path.join(out, 'music.wav'), mix);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s, ${M.lufs !== undefined ? M.lufs.toFixed(1) + ' LUFS' : ''})`);
